from rest_framework import serializers
from .models import Business, Order

class BusinessSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    business_name = serializers.ReadOnlyField(source='business.name')

    class Meta:
        model = Order
        fields = '__all__'
