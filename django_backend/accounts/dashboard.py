from accounts.models import User, CustomerProfile, DriverProfile
from orders.models import Order
from payments.models import Invoice
from django.db.models import Sum

def dashboard_callback(request, context):
    total_rev = Invoice.objects.filter(payment_status='SUCCESS').aggregate(Sum('amount'))['amount__sum']

    context.update(
        {
            "total_customers": CustomerProfile.objects.count(),
            "total_drivers": DriverProfile.objects.count(),
            "available_drivers": DriverProfile.objects.filter(availability='AVAILABLE').count(),
            "total_orders": Order.objects.count(),
            "pending_orders": Order.objects.filter(status='PENDING').count(),
            "delivered_orders": Order.objects.filter(status='DELIVERED').count(),
            "total_revenue": total_rev if total_rev else 0.00,
            "recent_orders": Order.objects.order_by('-order_date')[:6],
        }
    )
    return context
