import csv
from pathlib import Path

from django.core.management.base import BaseCommand

from myapp.models import Product


class Command(BaseCommand):
    help = "Import products from products.csv in project root. Columns: name,slug,category,description,price,static_image"

    def handle(self, *args, **options):
        csv_path = Path('products.csv')
        if not csv_path.exists():
            self.stderr.write('products.csv not found in project root; create one with headers.')
            return

        created = 0
        with csv_path.open(newline='', encoding='utf-8') as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                name = row.get('name') or ''
                slug = row.get('slug') or ''
                category = row.get('category') or ''
                description = row.get('description') or ''
                price = row.get('price') or None
                static_image = row.get('static_image') or ''

                obj, created_flag = Product.objects.update_or_create(
                    slug=slug,
                    defaults={
                        'name': name,
                        'category': category,
                        'description': description,
                        'price': int(price) if price else None,
                        'static_image': static_image,
                    }
                )
                if created_flag:
                    created += 1

        self.stdout.write(self.style.SUCCESS(f'Imported/updated products; created {created} new items.'))
