from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AIPredictionViewSet, AnalyzeItemAPI

router = DefaultRouter()
router.register(r'predictions', AIPredictionViewSet, basename='aiprediction')

urlpatterns = [
    path('', include(router.urls)),
    path('analyze-item/', AnalyzeItemAPI.as_view(), name='analyze_item'),
]
