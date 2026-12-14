from django.db.models import Q
from rest_framework import viewsets
from .models import Business, Order
from .serializers import BusinessSerializer, OrderSerializer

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

    orders = Order.objects.all().order_by('-created_at')
    today_sales = orders.aggregate(total=Sum('amount_ugx'))['total'] or 0

    context = {
        'businesses': businesses,
        'orders': orders,
        'today_sales': today_sales,
        'selected_area': area,
        'selected_category': category,
        'search_query': search,
        'areas': [a[0] for a in Business.AREA_CHOICES],
        'categories': [c[0] for c in Business.CATEGORY_CHOICES],
    }
    return render(request, 'core/index.html', context)
