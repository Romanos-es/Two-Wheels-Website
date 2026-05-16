from django.test import TestCase
from django.urls import reverse

from .models import Product


class ProductViewsTest(TestCase):
	def setUp(self):
		Product.objects.create(slug='scooter-1', name='Test Scooter', category='Scooters', price=35000, static_image='images/scooter-1.jpg')
		Product.objects.create(slug='ebike-1', name='Test E-Bike', category='E-Bikes', price=120000, static_image='images/ebike-1.jpg')

	def test_products_list(self):
		url = reverse('myapp:products')
		resp = self.client.get(url)
		self.assertEqual(resp.status_code, 200)
		self.assertContains(resp, 'Test Scooter')
		self.assertContains(resp, 'Test E-Bike')

	def test_product_detail(self):
		url = reverse('myapp:product_detail', args=['scooter-1'])
		resp = self.client.get(url)
		self.assertEqual(resp.status_code, 200)
		self.assertContains(resp, 'Test Scooter')
