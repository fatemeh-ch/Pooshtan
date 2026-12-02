import uuid

from decimal import Decimal

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator

from shop.models import ProductVariantModel


class OrderModel(models.Model):
    """
    Stores the main information of a customer's order,
    including recipient details, delivery address,
    payment receipt and order status.
    """

    class OrderStatus(models.TextChoices):
        PENDING = 'pending', 'در انتظار تأیید'
        CONFIRMED = 'confirmed', 'تأیید شده'
        PROCESSING = 'processing', 'در حال آماده‌سازی'
        SHIPPED = 'shipped', 'ارسال شده'
        DELIVERED = 'delivered', 'تحویل داده شده'
        CANCELLED = 'cancelled', 'لغو شده'

    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', 'در انتظار بررسی'
        APPROVED = 'approved', 'تأیید شده'
        REJECTED = 'rejected', 'رد شده'

    # Order Information

    order_number = models.CharField(
        max_length=30,
        unique=True,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='orders'
    )

    # Recipient Information

    recipient_first_name = models.CharField(max_length=150)
    recipient_last_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=20)

    # Delivery Address

    province = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    full_address = models.TextField()
    postal_code = models.CharField(max_length=20)

    # Payment Receipt

    receipt_image = models.ImageField(
        upload_to='orders/payment_receipts/'
    )

    # Price Information

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=0
    )

    shipping_cost = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=Decimal('150000')
    )

    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=0
    )

    # Order Status

    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )

    # Timestamps

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):

        if not self.order_number:
            self.order_number = f'PT-{uuid.uuid4().hex[:12].upper()}'

        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_number

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش ها'
        ordering = ['-created_at']


class OrderItemModel(models.Model):
    """
    Stores individual products belonging to an order,
    including product information and price snapshots.
    """

    order = models.ForeignKey(
        OrderModel,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product_variant = models.ForeignKey(
        ProductVariantModel,
        on_delete=models.PROTECT,
        related_name='order_items'
    )

    # Product Information Snapshot

    product_name = models.CharField(max_length=200)
    color_name = models.CharField(max_length=50)
    size_name = models.CharField(max_length=20)

    # Quantity and Price

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=0
    )

    line_price = models.DecimalField(
        max_digits=12,
        decimal_places=0
    )

    # Timestamps

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.product_name} - {self.order.order_number}'

    class Meta:
        verbose_name = 'محصول سفارش'
        verbose_name_plural = 'محصولات سفارش'
        ordering = ['id']