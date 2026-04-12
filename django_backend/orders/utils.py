import os
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from decimal import Decimal

def calculate_order_total(order):
    """Calculate the total amount for an order based on items"""
    total = Decimal('0.00')
    for cloth in order.clothes.all():
        if cloth.price_per_item and cloth.quantity:
            total += cloth.price_per_item * cloth.quantity
    
    # Apply discount if any
    if order.discount_applied:
        total -= order.discount_applied
        
    return max(total, Decimal('0.00'))

def send_invoice_email(order):
    """Send a premium digital invoice to the customer"""
    if not order.customer.email:
        print(f"No email found for customer {order.customer.username}")
        return False

    # Ensure total is calculated if not set
    if not order.total_amount:
        order.total_amount = calculate_order_total(order)
        order.save()

    subject = f"Invoice for your Laundry Order #{order.id} - Smart Laundry"
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [order.customer.email]

    # Context for template
    context = {
        'order': order,
        'customer': order.customer,
        'clothes': order.clothes.all(),
        'total_amount': order.total_amount,
        'discount': order.discount_applied,
        'date': order.order_date.strftime('%d %b, %Y'),
    }

    # Render HTML content
    html_content = render_to_string('emails/invoice_template.html', context)
    text_content = strip_tags(html_content)

    import threading
    def send_email_task():
        try:
            msg = EmailMultiAlternatives(subject, text_content, from_email, to_email)
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            print(f"Invoice email sent to {order.customer.email}")
        except Exception as e:
            print(f"Error sending email: {str(e)}")

    threading.Thread(target=send_email_task).start()
    return True
