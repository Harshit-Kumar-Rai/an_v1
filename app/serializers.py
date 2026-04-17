from rest_framework.serializers import ModelSerializer, SerializerMethodField
from .models import Camera, Feedback, Health, Location, Zone
import requests
from requests.exceptions import RequestException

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
        return f"http://localhost:1984/api/stream.m3u8?src={obj.id}&mp4=flac"

    def create(self, validated_data):
        camera = super().create(validated_data)

        try:
            # streaming start
            requests.put(
                "http://localhost:1984/api/streams",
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
        return user