from django.urls import path, include
from rest_framework import routers
from .views import CameraViewSet, LocationViewSet, ZoneViewSet, FeedbackViewSet, HealthViewSet, system_stats, ZoneCameraView
from .user_views import register, login, logout

router = routers.DefaultRouter()

router.register('camera', CameraViewSet)
router.register('location', LocationViewSet)
router.register('zone', ZoneViewSet)
router.register('feedback', FeedbackViewSet)
router.register('health', HealthViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('system_status/', system_stats),
    path('register/', register),
    path('login/', login),
    path('logout/', logout),
    path('zone-cameras/', ZoneCameraView.as_view()),
]