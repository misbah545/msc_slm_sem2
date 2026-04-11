from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed
from accounts.models import User, CustomerProfile, DriverProfile


# -------------------------
# Custom JWT Token Serializer
# -------------------------

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['user_type'] = getattr(user, 'user_type', None)
        token['username'] = getattr(user, 'username', None)
        token['email'] = getattr(user, 'email', None)
        
        return token

    def validate(self, attrs):
        # Allow login via username, email, or phone
        login_input = attrs.get('username')
        password_input = attrs.get('password', '')
        
        user_obj = None
        if login_input:
            user_obj = User.objects.filter(email=login_input).first() or \
                       User.objects.filter(phone=login_input).first() or \
                       User.objects.filter(username=login_input).first()
                       
            if user_obj:
                attrs['username'] = user_obj.username
                if not user_obj.check_password(str(password_input)):
                    raise AuthenticationFailed("Incorrect password. Please try again or use Forgot Password.")
                if not user_obj.is_active:
                    raise AuthenticationFailed("Account is inactive.")
            else:
                raise AuthenticationFailed("No account found with this username, email, or mobile. Please register.")
                
        data = super().validate(attrs)
        
        # Add extra user info to response
        user = getattr(self, 'user', None)
        if user:
            data['user_type'] = getattr(user, 'user_type', '')  # type: ignore
            data['username'] = getattr(user, 'username', '')  # type: ignore
            data['user_id'] = getattr(user, 'id', '')  # type: ignore
        
        return data


# -------------------------
# Customer Profile Serializer
# -------------------------

class CustomerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerProfile
        fields = [
            'house_no',
            'street_name',
            'area',
            'landmark',
            'city',
            'state',
            'pincode',
            'country',
            'latitude',
            'longitude',
            'loyalty_points',
            'profile_image'
        ]


# -------------------------
# Driver Profile Serializer
# -------------------------

class DriverProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverProfile
        fields = ['vehicle_no', 'availability']


# -------------------------
# Register Serializer (Nested)
# -------------------------

class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True)

    customer_profile = CustomerProfileSerializer(required=False)
    driver_profile = DriverProfileSerializer(required=False)

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'phone',
            'password',
            'user_type',
            'fingerprint_enabled',
            'fingerprint_token',
            'customer_profile',
            'driver_profile'
        ]

    def validate(self, data):
        email = data.get('email')
        if email and User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError({
                'email': 'This email is already registered. Please use a different email. If you deleted your account, contact support to reuse it.'
            })
        return data

    def create(self, validated_data):

        customer_data = validated_data.pop('customer_profile', None)
        driver_data = validated_data.pop('driver_profile', None)

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            phone=validated_data.get('phone', ''),
            password=validated_data['password'],
            user_type=validated_data['user_type'],
            fingerprint_enabled=validated_data.get('fingerprint_enabled', False),
            fingerprint_token=validated_data.get('fingerprint_token')
        )

        # Create Customer Profile
        if user.user_type == "CUSTOMER" and customer_data:
            CustomerProfile.objects.create(user=user, **customer_data)

        # Create Driver Profile
        if user.user_type == "DRIVER" and driver_data:
            DriverProfile.objects.create(user=user, **driver_data)

        return user


# -------------------------
# User Serializer (Safe View)
# -------------------------

class UserSerializer(serializers.ModelSerializer):

    customer_profile = CustomerProfileSerializer(read_only=True)
    driver_profile = DriverProfileSerializer(read_only=True)

    class Meta:
        model = User
        exclude = ['password']
