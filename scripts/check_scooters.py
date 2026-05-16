import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'TwoWheels.settings')
import django
django.setup()
from myapp.models import Product
qs = Product.objects.filter(category__icontains='scooter')
print('count=', qs.count())
for p in qs:
    print(p.slug, '|', p.category, '|', p.static_image)
