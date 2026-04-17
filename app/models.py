from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    allowed_camera = models.IntegerField(default=50)

    def __str__(self):
        return self.user.username
    
class Camera(models.Model):
    CAMERA_TYPE = (('ANPR', 'ANPR'),
                   ('Bullet', 'Bullet'),
                   ('Dome', 'Dome'),
                   ('PTZ', 'PTZ'))
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True, blank=True)
    location = models.ForeignKey('Location', on_delete=models.CASCADE)
    name = models.CharField(max_length=100,help_text="Add camera name")
    rtsp_url = models.CharField(max_length=100)
    lat = models.FloatField(blank=True, null=True)
    long = models.FloatField(blank=True, null=True)
    camera_type = models.CharField(choices=CAMERA_TYPE, max_length=20)
    is_active = models.BooleanField(default=False)
    is_streaming = models.BooleanField(default=True)
    is_recording = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

class Health(models.Model):
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='health')
    status = models.BooleanField(default=True)
    last_updated = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
class Zone(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
class Location(models.Model):
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='locations')
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
class Feedback(models.Model):
    PROBLEM_CHOICES = (('Live Stream', 'Live Stream'),
                       ('Recording', 'Recording'),
                       ('Others', 'Others'))
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='feedbacks')
    bug_type = models.CharField(max_length=40, choices=PROBLEM_CHOICES)
    description = models.TextField(help_text="Describe Your Problem")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name