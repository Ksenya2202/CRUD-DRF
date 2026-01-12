from rest_framework import serializers
from .models import Product, Stock, StockProduct

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class ProductPositionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockProduct
        fields = ['product', 'quantity', 'price']

class StockSerializer(serializers.ModelSerializer):
    positions = ProductPositionSerializer(many=True)
    class Meta:
        model = Stock
        fields = '__all__'

    def create(self, validated_data):
        positions_data = validated_data.pop('positions')
        stock = Stock.objects.create(**validated_data)
        for position in positions_data:
            StockProduct.objects.create(stock=stock, **position)
        return stock

    def update(self, instance, validated_data):
        positions_data = validated_data.pop('positions', [])
        instance.address = validated_data.get('address', instance.address)
        instance.save()

        for position in positions_data:
            StockProduct.objects.update_or_create(
                stock=instance,
                product=position['product'],
                defaults={
                    'quantity': position.get('quantity', 1),
                    'price': position.get('price', 0),
                }
            )
        return instance
