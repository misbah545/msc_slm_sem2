from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import User, CustomerProfile, DriverProfile
from .serializers import RegisterSerializer, UserSerializer, CustomerProfileSerializer, DriverProfileSerializer
from rest_framework import status
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.conf import settings

# -------------------------
# User Registration / CRUD
# -------------------------
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]  # For testing, later customize per role

    # Custom action for registration
    @action(detail=False, methods=['post'], url_path='register')
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='forgot-password')
    def forgot_password(self, request):
        from django.utils.crypto import get_random_string
        email = request.data.get('email')
        if not email:
            return Response({'error': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            user = User.objects.get(email=email)
            new_password = get_random_string(length=10)
            user.set_password(new_password)
            user.save()
            
            import threading
            def send_pwd_email():
                try:
                    send_mail(
                        subject="New Password - Smart Laundry App",
                        message=f"Hi {user.username},\n\nYou requested a password reset. Your new generated password is: {new_password}\n\nPlease login and change it from your profile settings as soon as possible.",
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[user.email],
                        fail_silently=False,
                    )
                except Exception as e:
                    print(f"Failed to send email. Check SMTP setup: {str(e)}")
            
            threading.Thread(target=send_pwd_email).start()
            return Response({
                'status': 'success', 
                'message': f'Your new password is: {new_password}'
            }, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            # Always return success to prevent email enumeration
            return Response({'status': 'success', 'message': 'New password sent to email.'}, status=status.HTTP_200_OK)

# -------------------------
# Customer Profile ViewSet
# -------------------------
class CustomerProfileViewSet(viewsets.ModelViewSet):
    queryset = CustomerProfile.objects.all()
    serializer_class = CustomerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get', 'put'], url_path='customer_profile')
    def customer_profile(self, request):
        profile, created = CustomerProfile.objects.get_or_create(user=request.user)
        if request.method == 'GET':
            serializer = CustomerProfileSerializer(profile)
            return Response({
                'user': UserSerializer(request.user).data,
                'profile': serializer.data
            })
        elif request.method == 'PUT':
            serializer = CustomerProfileSerializer(profile, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                # If password in data, update user password
                if 'password' in request.data:
                    request.user.set_password(request.data['password'])
                    request.user.save()
                if 'phone' in request.data:
                    request.user.phone = request.data['phone']
                    request.user.save()
                    
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='upload_profile_image')
    def upload_profile_image(self, request):
        profile, created = CustomerProfile.objects.get_or_create(user=request.user)
        if 'image' not in request.FILES:
            return Response({'error': 'No image provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        profile.profile_image = request.FILES['image']
        profile.save()
        return Response({'status': 'success', 'image_url': profile.profile_image.url})

# -------------------------
# Driver Profile ViewSet
# -------------------------
class DriverProfileViewSet(viewsets.ModelViewSet):
    queryset = DriverProfile.objects.all()
    serializer_class = DriverProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
