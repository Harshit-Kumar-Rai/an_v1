from django.urls import path, include
from rest_framework import routers
from rest_framework_simplejwt.views import TokenRefreshView
from .views import CameraViewSet, LocationViewSet, ZoneViewSet, FeedbackViewSet, HealthViewSet, system_stats, ZoneCameraView
from .user_views import register, login, logout
from .views import UserViewSet, GroupViewSet, PermissionViewSet

router = routers.DefaultRouter()

router.register('camera', CameraViewSet)
router.register('location', LocationViewSet)
router.register('zone', ZoneViewSet)
router.register('feedback', FeedbackViewSet)
router.register('health', HealthViewSet)
router.register("users", UserViewSet)
router.register("groups", GroupViewSet)
router.register("permissions", PermissionViewSet, basename='permission')

urlpatterns = [
    path('', include(router.urls)),
    path('system_status/', system_stats),
    path('register/', register),
    path('login/', login),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', logout),
    path('zone-cameras/', ZoneCameraView.as_view()),
]