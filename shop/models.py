import secrets
from decimal import Decimal

from django.db import models
from django.urls import reverse

SHIPPING_FLAT = Decimal('12.00')
FREE_SHIPPING_FROM = Decimal('250.00')


def money(value):
    """Format a price for display, dropping cents when they are zero."""
    value = Decimal(value)
    if value == value.to_integral_value():
        return f'${value:,.0f}'
    return f'${value:,.2f}'


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True)
    tagline = models.CharField(max_length=200)
    description = models.TextField()
    materials = models.CharField(max_length=200)
    dimensions = models.CharField(max_length=200)
    origin = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.CharField(
        max_length=200,
        help_text='Static path of the main photograph, e.g. shop/img/vessel-no-3.jpg',
    )
    image_alt = models.CharField(
        max_length=200,
        blank=True,
        help_text='Static path of a second photograph, optional',
    )
    featured = models.BooleanField(default=False)
    in_stock = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('shop:product_detail', args=[self.slug])

    @property
    def price_display(self):
        return money(self.price)


class Order(models.Model):
    number = models.CharField(max_length=20, unique=True, blank=True)
    full_name = models.CharField(max_length=160)
    email = models.EmailField()
    address = models.CharField(max_length=240)
    city = models.CharField(max_length=120)
    country = models.CharField(max_length=120)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.number} — {self.full_name}'

    def save(self, *args, **kwargs):
        if not self.number:
            alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
            while True:
                candidate = 'AT-' + ''.join(secrets.choice(alphabet) for _ in range(6))
                if not Order.objects.filter(number=candidate).exists():
                    self.number = candidate
                    break
        super().save(*args, **kwargs)

    @property
    def total_display(self):
        return money(self.total)

    @property
    def subtotal_display(self):
        return money(self.subtotal)

    @property
    def shipping_display(self):
        return 'Complimentary' if self.shipping == 0 else money(self.shipping)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=140)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f'{self.quantity} × {self.name}'

    @property
    def line_total(self):
        return self.price * self.quantity

    @property
    def line_total_display(self):
        return money(self.line_total)
