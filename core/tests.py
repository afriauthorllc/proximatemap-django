from django.test import TestCase

from .models import Business


class NearbyBusinessSearchTests(TestCase):
    def create_business(self, name, latitude=None, longitude=None):
        return Business.objects.create(
            name=name,
            category='Salon',
            area='Ntinda',
            whatsapp_phone='256700000000',
            latitude=latitude,
            longitude=longitude,
        )

    def test_location_search_orders_businesses_by_distance(self):
        self.create_business('Far salon', latitude=1.0, longitude=0.0)
        closest = self.create_business('Closest salon', latitude=0.01, longitude=0.0)
        self.create_business('Location not set')

        response = self.client.get('/', {'lat': '0', 'lng': '0'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sorted by distance from your location')
        businesses = list(response.context['businesses'])
        self.assertEqual([business.name for business in businesses], [
            'Closest salon',
            'Far salon',
            'Location not set',
        ])
        self.assertEqual(businesses[0].pk, closest.pk)
        self.assertEqual(businesses[0].distance_km, 1.1)
        self.assertIsNone(businesses[-1].distance_km)

    def test_invalid_location_is_explained(self):
        response = self.client.get('/', {'lat': 'not-a-coordinate', 'lng': '0'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'We could not read your location')
