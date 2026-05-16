from django.db import models
from django.templatetags.static import static


class Product(models.Model):
    slug = models.SlugField(max_length=120, unique=True)
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    description = models.TextField(blank=True)
    details = models.TextField(blank=True)
    specs = models.JSONField(default=list, blank=True)
    price = models.CharField(max_length=40)
    badge = models.CharField(max_length=60, blank=True)
    icon = models.CharField(max_length=60, blank=True)
    # static_image stores the path inside static files (e.g. 'images/scooter1.webp')
    static_image = models.CharField(max_length=255, blank=True)
    # uploaded image via admin (optional)
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    # optional gallery of static images (list of paths)
    gallery = models.JSONField(default=list, blank=True)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def image_url(self):
        if self.image:
            try:
                return self.image.url
            except Exception:
                pass
        if self.static_image:
            return static(self.static_image)
        return ''

    @property
    def gallery_urls(self):
        urls = []
        for path in (self.gallery or []):
            urls.append(static(path))
        return urls


class Order(models.Model):
    PAYMENT_CHOICES = [
        ('card', 'Credit / Debit Card'),
        ('mpesa', 'M-Pesa'),
        ('cod', 'Cash on Delivery'),
    ]

    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    total_price = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=40, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.id} — {self.full_name}'

    @property
    def total_price_display(self):
        return f'KSH {self.total_price:,}'

    @property
    def payment_method_display(self):
        return dict(self.PAYMENT_CHOICES).get(self.payment_method, self.payment_method)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.PositiveIntegerField(default=0)
    line_total = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'{self.quantity}× {self.product.name}'
