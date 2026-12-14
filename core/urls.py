from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BusinessViewSet, OrderViewSet

router = DefaultRouter()
router.register(r'businesses', BusinessViewSet, basename='business')
router.register(r'orders', OrderViewSet, basename='order')

urlpatterns = [
    path('', include(router.urls)),
]
