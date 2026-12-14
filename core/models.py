from django.db import models

class Business(models.Model):
    CATEGORY_CHOICES = [
        ('Salon', 'Salon'),
        ('Restaurant', 'Restaurant'),
        ('Boda / Taxi', 'Boda / Taxi'),
        ('Cobbler', 'Cobbler'),
        ('Delivery', 'Delivery'),
        ('Mobile Money', 'Mobile Money'),
        ('Other', 'Other'),
    ]

    AREA_CHOICES = [
        ('Ntinda', 'Ntinda'),
        ('Kawempe', 'Kawempe'),
        ('Rubaga', 'Rubaga'),
        ('Owino', 'Owino'),
        ('Wandegeya', 'Wandegeya'),
        ('Kamwokya', 'Kamwokya'),
        ('Najjera', 'Najjera'),
        ('Other Kampala', 'Other Kampala'),
    ]

    name = models.CharField(max_length=150)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Other')
    area = models.CharField(max_length=50, choices=AREA_CHOICES, default='Other Kampala')
    whatsapp_phone = models.CharField(max_length=20, help_text="Format: 2567XXXXXXXX")
    starting_price_ugx = models.PositiveIntegerField(default=0)
    offer_description = models.TextField(blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_open = models.BooleanField(default=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=5.0)
    review_count = models.PositiveIntegerField(default=0)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.area})"


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('done', 'Done'),
    ]

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='orders')
    customer_name = models.CharField(max_length=100, default='Walk-in / WhatsApp Customer')
    item_requested = models.CharField(max_length=200)
    amount_ugx = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item_requested} - {self.business.name} ({self.status})"

