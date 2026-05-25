from rest_framework.serializers import ModelSerializer, SerializerMethodField
from .models import Camera, Feedback, Health, Location, Zone, UserProfile
import requests
from requests.exceptions import RequestException
from django.contrib.auth.models import User, Group, Permission
from rest_framework.exceptions import ValidationError
import os
from rest_framework import serializers

STREAM_URL = os.getenv("STREAM_URL", "http://localhost:1984/api/")

# class CameraSerializer(ModelSerializer):
#     class Meta:
#         model = Camera
#         fields = '__all__'

class CameraSerializer(ModelSerializer):
    playback_url = SerializerMethodField()

    class Meta:
        model = Camera
        fields = '__all__'
        read_only_fields = ['id']

    def get_playback_url(self, obj):
        return f"{STREAM_URL}stream.m3u8?src={obj.id}&mp4=flac"
    
    
    # def validate(self, data):
    #     user = self.context['request'].user

    #     total = Camera.objects.filter(user=user).count()
    #     allowed = user.userprofile.allowed_camera

    #     if total >= allowed:
    #         raise ValidationError(f"Limit reached! Max allowed: {allowed}")

    #     return data
    def validate(self, data):
        user = self.context['request'].user
        
        # Get or create UserProfile if it doesn't exist
        user_profile, created = UserProfile.objects.get_or_create(
            user=user, 
            defaults={'allowed_camera': 200}  # Default value like in RegisterSerializer
        )
        
        total = Camera.objects.filter(user=user).count()
        allowed = user_profile.allowed_camera

        if total >= allowed:
            raise ValidationError(f"Limit reached! Max allowed: {allowed}")

        return data

    def create(self, validated_data):
        camera = super().create(validated_data)

        try:
            # streaming start
            requests.put(
                f"{STREAM_URL}streams",
                params={
                    "name": camera.id,
                    "src": camera.rtsp_url
                },
                timeout=3
            )

            # recording start
            # requests.post(
            #     "http://mediamtx-service/record/start",
            #     json={
            #         "id": camera.id
            #     },
            #     timeout=3
            # )

        except RequestException as e:
            # ❗ important: API fail hone pe crash mat karo
            print(f"Error while starting camera {camera.id}: {e}")

        return camera
    
class FeedbackSerializer(ModelSerializer):
    class Meta:
        model = Feedback
        fields = '__all__'
    
class HealthSerializer(ModelSerializer):
    class Meta:
        model = Health
        fields = '__all__'
    
class LocationSerializer(ModelSerializer):
    class Meta:
        model = Location
        fields = '__all__'
    
class ZoneSerializer(ModelSerializer):
    class Meta:
        model = Zone
        fields = '__all__'
        
        
#user related serializers register , login , logout 

from django.contrib.auth.models import User

class RegisterSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password']
        
    def create(self, validated_data):
        user = User.objects.create_user(username=validated_data['username'], password=validated_data['password'])
        UserProfile.objects.create(user=user, allowed_camera=200)
        return user
    

#zone camera serializer

class CameraMiniSerializer(ModelSerializer):
    class Meta:
        model = Camera
        fields = ['id', 'name', 'camera_type', 'is_active', 'rtsp_url']

class ZoneCameraSerializer(ModelSerializer):
    camera_count = SerializerMethodField()
    cameras = SerializerMethodField()

    class Meta:
        model = Zone
        fields = ['id', 'name', 'camera_count', 'cameras']

    def get_camera_count(self, obj):
        user = self.context['request'].user
        return Camera.objects.filter(location__zone=obj, user=user).count()

    def get_cameras(self, obj):
        user = self.context['request'].user
        cameras = Camera.objects.filter(location__zone=obj, user=user)
        return CameraMiniSerializer(cameras, many=True).data


# user serializers




class UserSerializer(ModelSerializer):
    groups = serializers.PrimaryKeyRelatedField(
        queryset=Group.objects.all(),
        many=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "is_superuser",
            "groups",
            "password",
        ]

        extra_kwargs = {
            "password": {"write_only": True}
        }

    def create(self, validated_data):
        groups = validated_data.pop("groups", [])
        password = validated_data.pop("password")

        user = User(**validated_data)
        user.set_password(password)
        user.save()

        user.groups.set(groups)

        return user

    def update(self, instance, validated_data):
        groups = validated_data.pop("groups", None)
        password = validated_data.pop("password", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()

        if groups is not None:
            instance.groups.set(groups)

        return instance

# user serializer ends here 

# group serializer starts here

class GroupSerializer(ModelSerializer):
    # permissions = serializers.PrimaryKeyRelatedField(
    #     queryset=Permission.objects.all(),
    #     many=True
    # )
    permissions = serializers.PrimaryKeyRelatedField(
    queryset=Permission.objects.filter(
        content_type__model__in=[
            "camera",
            "feedback",
        ]
    ),
    many=True
)

    class Meta:
        model = Group
        fields = [
            "id",
            "name",
            "permissions"
        ]

# group serializer ends here    

#permission serializer start here

class PermissionSerializer(ModelSerializer):
    class Meta:
        model = Permission
        fields = [
            "id",
            "name",
            "codename",
        ]
