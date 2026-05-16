from django.core.management.base import BaseCommand

from myapp.models import Product


class Command(BaseCommand):
    help = "Assign products to Scooters or E-Bikes based on image/name and set suggestive prices"

    def handle(self, *args, **options):
        scooter_price = 35000
        ebike_price = 120000
        updated = 0

        for p in Product.objects.all():
            path = (p.static_image or '') + ' ' + (p.name or '')
            key = path.lower()

            if 'scooter' in key:
                changed = False
                if p.category != 'Electric Scooters':
                    p.category = 'Electric Scooters'
                    changed = True
                if not p.price:
                    p.price = scooter_price
                    changed = True
                if changed:
                    p.save()
                    updated += 1
            elif 'ebike' in key or 'e-bike' in key or 'ebike' in key:
                changed = False
                if p.category != 'E-Bikes':
                    p.category = 'E-Bikes'
                    changed = True
                if not p.price:
                    p.price = ebike_price
                    changed = True
                if changed:
                    p.save()
                    updated += 1

        self.stdout.write(self.style.SUCCESS(f'Updated {updated} products.'))
