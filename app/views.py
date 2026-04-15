import psutil
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Camera, Zone, Location, Feedback, Health
from .serializers import CameraSerializer, ZoneSerializer, LocationSerializer, FeedbackSerializer, HealthSerializer

def bytes_to_gb(bytes_value):
    return round(bytes_value / (1024 ** 3), 2)

@api_view(['GET'])
def system_stats(request):
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')

    data = {
        "cpu_usage": cpu,
        "ram_usage": memory.percent,
        "total_ram_gb": bytes_to_gb(memory.total),
        "used_ram_gb": bytes_to_gb(memory.used),
        "disk_usage": disk.percent,
        "total_disk_gb": bytes_to_gb(disk.total),
        "used_disk_gb": bytes_to_gb(disk.used),
    }

    return Response(data)

class CameraViewSet(ModelViewSet):
    queryset = Camera.objects.all()
    serializer_class = CameraSerializer
    
class ZoneViewSet(ModelViewSet):
    queryset = Zone.objects.all()
    serializer_class = ZoneSerializer
    
class LocationViewSet(ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    
class FeedbackViewSet(ModelViewSet):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    
class HealthViewSet(ModelViewSet):
    queryset = Health.objects.all()
    serializer_class = HealthSerializer