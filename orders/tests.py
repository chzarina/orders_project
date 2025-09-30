from django.test import TestCase
from django.urls import reverse
from products.models import Product
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()

class OrderTestCase(TestCase):
    def test_create_order_and_decrement(self):
        user = User.objects.create_user(email='u@test.com', password='pass1234')
        p = Product.objects.create(name='T', price='1.00', stock=5)
        client = APIClient()
        client.force_authenticate(user=user)
        url = reverse('order-list')
        resp = client.post(url, {'items':[{'product_id': p.id, 'quantity': 2}]}, format='json')
        self.assertIn(resp.status_code, (200,201))
        p.refresh_from_db()
        self.assertEqual(p.stock, 3)
