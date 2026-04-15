from rest_framework.serializers import ModelSerializer
from .models import Camera, Feedback, Health, Location, Zone

class CameraSerializer(ModelSerializer):
    class Meta:
        model = Camera
        fields = '__all__'
    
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