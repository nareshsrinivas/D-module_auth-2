# authe/serializers.py
from rest_framework import serializers
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'mobile_number', 'is_active', 'is_staff', 'date_joined']
        read_only_fields = ['id', 'date_joined', 'is_staff', 'is_active']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'mobile_number', 'password', 'password2']

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('password2'):
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        validate_password(attrs.get('password'))
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2', None)
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    # allow login by username, email, or mobile_number
    username = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False)
    mobile_number = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get('username', None)
        email = attrs.get('email', None)
        mobile = attrs.get('mobile_number', None)
        password = attrs.get('password')

        if not (username or email or mobile):
            raise serializers.ValidationError("Provide username or email or mobile_number to login.")

        user = None
        # try username first
        if username:
            user = authenticate(username=username, password=password)
        # try email
        if not user and email:
            try:
                u = User.objects.get(email=email)
                user = authenticate(username=u.username, password=password)
            except User.DoesNotExist:
                pass
        # try mobile
        if not user and mobile:
            try:
                u = User.objects.get(mobile_number=mobile)
                user = authenticate(username=u.username, password=password)
            except User.DoesNotExist:
                pass

        if not user:
            raise serializers.ValidationError("Unable to log in with provided credentials.")
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")

        attrs['user'] = user
        return attrs
