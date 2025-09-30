from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Order

@shared_task
def send_order_created_email(order_id):
    try:
        order = Order.objects.select_related('user').prefetch_related('items__product').get(pk=order_id)
    except Order.DoesNotExist:
        return False

    user_email = order.user.email
    subject = f"Order #{order.id} created"
    lines = [f"Hello {order.user.full_name or order.user.email},",
             "",
             f"Your order #{order.id} has been created with status: {order.status}.",
             "",
             "Items:"]
    for item in order.items.all():
        lines.append(f"- {item.product.name} x{item.quantity} (price: {item.product.price})")
    lines.append("")
    lines.append("Thank you for your purchase.")
    message = "\n".join(lines)

    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user_email])
    return True
