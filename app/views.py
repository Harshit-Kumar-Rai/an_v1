import psutil
import requests
from rest_framework.viewsets import ModelViewSet,ReadOnlyModelViewSet
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Camera, Zone, Location, Feedback, Health
from .serializers import CameraSerializer, ZoneSerializer, LocationSerializer, FeedbackSerializer, HealthSerializer, CameraMiniSerializer, ZoneCameraSerializer
from rest_framework.permissions import IsAuthenticated, BasePermission
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from .serializers import UserSerializer
from rest_framework.permissions import IsAdminUser
from django.contrib.auth.models import User,Group,Permission
from .serializers import GroupSerializer
from .serializers import PermissionSerializer


class StrictDjangoModelPermissions(BasePermission):
    """
    Custom permission class that strictly enforces Django model permissions.
    Blocks access if user doesn't have required permission.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Get model from view
        model = view.queryset.model if hasattr(view, 'queryset') else None
        if not model:
            return False
        
        app_label = model._meta.app_label
        model_name = model._meta.model_name
        
        # Map HTTP methods to Django permissions
        permission_map = {
            'GET': f"{app_label}.view_{model_name}",
            'POST': f"{app_label}.add_{model_name}",
            'PUT': f"{app_label}.change_{model_name}",
            'PATCH': f"{app_label}.change_{model_name}",
            'DELETE': f"{app_label}.delete_{model_name}",
        }
        
        required_perm = permission_map.get(request.method)
        if not required_perm:
            return True  # Allow other methods (OPTIONS, HEAD)
        
        # Check if user has the required permission
        return request.user.has_perm(required_perm)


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
    permission_classes = [StrictDjangoModelPermissions] 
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
    permission_classes = [StrictDjangoModelPermissions]
    
class LocationViewSet(ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    permission_classes = [StrictDjangoModelPermissions]
    
class FeedbackViewSet(ModelViewSet):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    permission_classes = [StrictDjangoModelPermissions]
    
class HealthViewSet(ModelViewSet):
    queryset = Health.objects.all()
    serializer_class = HealthSerializer
    permission_classes = [StrictDjangoModelPermissions]


#zone camera view 

class ZoneCameraView(ListAPIView):
    permission_classes = [StrictDjangoModelPermissions]
    serializer_class = ZoneCameraSerializer
    pagination_class = CustomPageNumberPagination

    def get_queryset(self):
        return Zone.objects.filter(
            locations__camera__user=self.request.user
        ).distinct()


class UserViewSet(ModelViewSet):
    queryset = User.objects.all().order_by("-id")
    serializer_class = UserSerializer
    permission_classes = [StrictDjangoModelPermissions]
    # permission_classes = [IsAdminUser,IsAuthenticated] 



class GroupViewSet(ModelViewSet):
    queryset = Group.objects.all().order_by("id")
    serializer_class = GroupSerializer
    permission_classes = [StrictDjangoModelPermissions]

# class PermissionViewSet(ReadOnlyModelViewSet):
#     # queryset = Permission.objects.all()
#     serializer_class = PermissionSerializer

#     def get_queryset(self):
#         return Permission.objects.filter(
#             content_type__app_label="app"
#     )

class PermissionViewSet(ReadOnlyModelViewSet):
    "when you want to only selected field for permissions"
    serializer_class = PermissionSerializer
    permission_classes = [StrictDjangoModelPermissions]

    def get_queryset(self):
        return Permission.objects.filter(
            content_type__model__in=[
                "camera",
                "feedback",
            ]
        )