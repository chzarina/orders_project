from rest_framework import serializers
from django.db import transaction
from .models import Order, OrderItem
from products.models import Product
from .tasks import send_order_created_email


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source="product.name")

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_name", "quantity"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, write_only=True)
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Order
        fields = ["id", "user", "created_at", "status", "items"]
        read_only_fields = ["id", "created_at", "status"]

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        user = validated_data["user"]

        with transaction.atomic():
            order = Order.objects.create(**validated_data)

            for item_data in items_data:
                product = item_data["product"]
                quantity = item_data["quantity"]

                if quantity <= 0:
                    raise serializers.ValidationError("Mahsulot miqdori 0 dan katta bo‘lishi kerak!")

                if product.stock < quantity:
                    raise serializers.ValidationError(
                        f"{product.name} mahsulotidan omborda yetarli miqdorda mavjud emas!"
                    )

                # OrderItem yaratish
                OrderItem.objects.create(order=order, product=product, quantity=quantity)

                # Ombordagi miqdorni kamaytirish
                product.stock -= quantity
                product.save()

            # Celery orqali email yuborish
            send_order_created_email.delay(user.email, order.id)

        return order


class OrderListSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.ReadOnlyField(source="user.email")

    class Meta:
        model = Order
        fields = ["id", "user_email", "created_at", "status", "items"]
