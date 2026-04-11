from decimal import Decimal, ROUND_HALF_UP

from rest_framework import serializers
from .models import Order, Cloth, DriverLocation


class ClothSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cloth
        fields = [
            'id',
            'order',
            'cloth_type',
            'color',
            'quantity',
            'price_per_item',
            'image_url',
            'qr_code',
            'status',
            'special_instruction'
        ]
        extra_kwargs = {
            'order': {'read_only': True},
        }


class DriverLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverLocation
        fields = ['id', 'driver', 'order', 'latitude', 'longitude', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class OrderSerializer(serializers.ModelSerializer):
    customer = serializers.PrimaryKeyRelatedField(read_only=True)
    clothes = ClothSerializer(many=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'customer',
            'customer_name',
            'customer_phone',
            'customer_address',
            'driver',
            'status',
            'total_amount',
            'discount_applied',
            'pickup_proof',
            'delivery_proof',
            'pickup_time',
            'delivery_time',
            'order_date',
            'clothes'
        ]
        read_only_fields = ['id', 'order_date']

    def get_customer_name(self, obj):
        return obj.customer.username

    def get_customer_phone(self, obj):
        return getattr(obj.customer, 'phone', 'N/A')

    def get_customer_address(self, obj):
        try:
            profile = obj.customer.customerprofile
            return f"{profile.house_no}, {profile.street_name}, {profile.area}, {profile.city}, {profile.state} - {profile.pincode}"
        except:
            return "Address not found"

    customer_name = serializers.SerializerMethodField()
    customer_phone = serializers.SerializerMethodField()
    customer_address = serializers.SerializerMethodField()

    def create(self, validated_data):
        clothes_data = validated_data.pop('clothes', [])

        request = self.context.get('request')
        if request is not None and getattr(request, 'user', None) is not None and request.user.is_authenticated:
            validated_data['customer'] = request.user

        customer = validated_data.get('customer')
        total_amount = validated_data.get('total_amount')
        if total_amount is not None and customer is not None:
            if not Order.objects.filter(customer=customer).exists():
                total_decimal = total_amount if isinstance(total_amount, Decimal) else Decimal(str(total_amount))
                discount = (total_decimal * Decimal('0.20')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                validated_data['discount_applied'] = discount
                validated_data['total_amount'] = (total_decimal - discount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

        order = Order.objects.create(**validated_data)
        for cloth_data in clothes_data:
            Cloth.objects.create(order=order, **cloth_data)
        return order
