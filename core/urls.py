from django.urls import path, include
from rest_framework.routers import DefaultRouter

from core.utils import parse_resume
from .views import JobPostingViewSet, ApplicantViewSet

router = DefaultRouter()
router.register(r'jobs', JobPostingViewSet, basename='jobposting')
# ... and other viewsets

urlpatterns = [
    path('', include(router.urls)),
    path('parse-resume/', parse_resume, name='parse-resume'),
]
