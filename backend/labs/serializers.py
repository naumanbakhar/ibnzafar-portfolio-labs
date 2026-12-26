from rest_framework import serializers
from .models import *
class FindingSerializer(serializers.ModelSerializer):
    class Meta:
        model=Finding
        exclude=['owner']
        read_only_fields=['title','severity','asset','description','recommendation','created']
class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model=Alert
        exclude=['owner']
        read_only_fields=['title','severity','source','created']
class ProductSerializer(serializers.ModelSerializer):
    class Meta: model=Product; fields='__all__'
class ItemSerializer(serializers.ModelSerializer):
    product_name=serializers.CharField(source='product.name')
    class Meta: model=OrderItem; fields=['product_name','quantity','unit_price']
class OrderSerializer(serializers.ModelSerializer):
    items=ItemSerializer(many=True)
    class Meta: model=Order; exclude=['owner']
class TransactionSerializer(serializers.ModelSerializer):
    class Meta: model=Transaction; exclude=['owner']; read_only_fields=['created']
class BookingSerializer(serializers.ModelSerializer):
    class Meta: model=Booking; exclude=['owner']; read_only_fields=['created','end','status']
