from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from rest_framework_simplejwt.views import TokenRefreshView
from accounts.serializers import CustomTokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

def api_root(request):
    return JsonResponse({
        "status": "success",
        "message": "Smart Laundry API is LIVE and running correctly!",
        "version": "1.0",
        "documentation": "/admin/"
    })

urlpatterns = [
    # API Welcome page
    path('', api_root, name='api_root'),
    
    # Django Admin panel
    path('admin/', admin.site.urls),
    
    # Custom Admin Panel API
    path('api/admin/', include('backend.admin_urls')),

    # Accounts / Authentication
    path('api/', include('accounts.urls')),
    path('api/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Other apps APIs
    path('api/', include('orders.urls')),
    path('api/', include('complaints.urls')),
    path('api/', include('feedback.urls')),
    path('api/', include('notifications.urls')),
    path('api/', include('payments.urls')),
    path('api/chatbot/', include('services.urls')),
    path('api/ai/', include('ai_predictions.urls')),
    path('api/', include('messaging.urls')),
    path('api/', include('tracking.urls')),
    path('api/', include('content.urls')),
]
