import psutil
import requests
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Camera, Zone, Location, Feedback, Health
from .serializers import CameraSerializer, ZoneSerializer, LocationSerializer, FeedbackSerializer, HealthSerializer, CameraMiniSerializer, ZoneCameraSerializer
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination


class CustomPageNumberPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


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
    permission_classes = [IsAuthenticated] 
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['is_active', 'camera_type', 'is_streaming']
    search_fields = ['name', 'camera_type', 'location__name']
    pagination_class = CustomPageNumberPagination

    
    def get_queryset(self):
        user = self.request.user
        return Camera.objects.filter(user=user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def perform_destroy(self, instance):
        import requests

        try:
            requests.delete("http://localhost:1984/api/streams",
                        params={"src": instance.id}, timeout=3)

            # requests.post("http://mediamtx-service/record/stop",
            #             json={"id": instance.id}, timeout=3)

        except Exception as e:
            # log but don't block delete
            print(f"[WARNING] Cleanup failed for camera {instance.id}: {e}")

        instance.delete()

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


#zone camera view 

class ZoneCameraView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ZoneCameraSerializer
    pagination_class = CustomPageNumberPagination

    def get_queryset(self):
        return Zone.objects.filter(
            locations__camera__user=self.request.user
        ).distinct()