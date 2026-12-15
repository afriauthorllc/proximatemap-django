from math import asin, cos, radians, sin, sqrt

from django.db.models import Q
from rest_framework import viewsets
from .models import Business, Order
from .serializers import BusinessSerializer, OrderSerializer


def _distance_km(latitude, longitude, business):
    if business.latitude is None or business.longitude is None:
        return float('inf')

    latitude_delta = radians(business.latitude - latitude)
    longitude_delta = radians(business.longitude - longitude)
    start_latitude = radians(latitude)
    end_latitude = radians(business.latitude)
    haversine = (
        sin(latitude_delta / 2) ** 2
        + cos(start_latitude) * cos(end_latitude) * sin(longitude_delta / 2) ** 2
    )
    haversine = min(1.0, max(0.0, haversine))
    return 6371 * 2 * asin(sqrt(haversine))


class BusinessViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessSerializer

    def get_queryset(self):
        queryset = Business.objects.all().order_by('-created_at')
        area = self.request.query_params.get('area')
        category = self.request.query_params.get('category')
        search = self.request.query_params.get('q')

        if area and area != 'All Kampala':
            queryset = queryset.filter(area__iexact=area)
        if category:
            queryset = queryset.filter(category__iexact=category)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(offer_description__icontains=search) |
                Q(category__icontains=search) |
                Q(area__icontains=search)
            )
        return queryset


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer

    def get_queryset(self):
        queryset = Order.objects.all().order_by('-created_at')
        business_id = self.request.query_params.get('business_id')
        if business_id:
            queryset = queryset.filter(business_id=business_id)
        return queryset
    
from django.shortcuts import render
from django.db.models import Q, Sum
from rest_framework import viewsets
from .models import Business, Order
from .serializers import BusinessSerializer, OrderSerializer

def home(request):
    area = request.GET.get('area', 'All Kampala')
    category = request.GET.get('category', '')
    search = request.GET.get('q', '')
    latitude_value = request.GET.get('lat', '')
    longitude_value = request.GET.get('lng', '')
    location_error = ''
    location = None

    if latitude_value or longitude_value:
        try:
            latitude = float(latitude_value)
            longitude = float(longitude_value)
            if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
                raise ValueError
            location = (latitude, longitude)
        except ValueError:
            location_error = 'We could not read your location. Choose a neighborhood or try sharing your location again.'

    businesses = Business.objects.all().order_by('-created_at')
    if area and area != 'All Kampala':
        businesses = businesses.filter(area__iexact=area)
    if category:
        businesses = businesses.filter(category__iexact=category)
    if search:
        businesses = businesses.filter(
            Q(name__icontains=search) |
            Q(offer_description__icontains=search) |
            Q(category__icontains=search) |
            Q(area__icontains=search)
        )
    if location:
        businesses = list(businesses)
        businesses.sort(key=lambda business: _distance_km(*location, business))
        for business in businesses:
            distance = _distance_km(*location, business)
            business.distance_km = round(distance, 1) if distance != float('inf') else None

    orders = Order.objects.all().order_by('-created_at')
    today_sales = orders.aggregate(total=Sum('amount_ugx'))['total'] or 0

    context = {
        'businesses': businesses,
        'orders': orders,
        'today_sales': today_sales,
        'selected_area': area,
        'selected_category': category,
        'search_query': search,
        'search_latitude': latitude_value if location else '',
        'search_longitude': longitude_value if location else '',
        'location_sorted': bool(location),
        'location_error': location_error,
        'areas': [a[0] for a in Business.AREA_CHOICES],
        'categories': [c[0] for c in Business.CATEGORY_CHOICES],
    }
    return render(request, 'core/index.html', context)
