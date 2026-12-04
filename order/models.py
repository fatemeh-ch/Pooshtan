import uuid
from decimal import Decimal

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator

from shop.models import ProductVariantModel


class OrderModel(models.Model):

    class OrderStatus(models.TextChoices):
        PENDING = 'pending', 'در انتظار تأیید'
        CONFIRMED = 'confirmed', 'تأیید شده'
        PROCESSING = 'processing', 'در حال آماده‌سازی'
        SHIPPED = 'shipped', 'ارسال شده'

    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', 'در انتظار بررسی'
        APPROVED = 'approved', 'تأیید شده'
        REJECTED = 'rejected', 'رد شده'

    order_number = models.CharField(
        max_length=30,
        unique=True,
        editable=False,
        verbose_name='شماره سفارش'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='orders',
        verbose_name='کاربر'
    )

    recipient_first_name = models.CharField(
        max_length=150,
        verbose_name='نام گیرنده'
    )

    recipient_last_name = models.CharField(
        max_length=150,
        verbose_name='نام خانوادگی گیرنده'
    )

    phone_number = models.CharField(
        max_length=20,
        verbose_name='شماره تماس'
    )

    province = models.CharField(
        max_length=100,
        verbose_name='استان'
    )

    city = models.CharField(
        max_length=100,
        verbose_name='شهر'
    )

    full_address = models.TextField(
        verbose_name='آدرس کامل'
    )

    postal_code = models.CharField(
        max_length=20,
        verbose_name='کد پستی'
    )

    receipt_image = models.ImageField(
        upload_to='orders/payment_receipts/',
        verbose_name='تصویر رسید پرداخت'
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        verbose_name='مبلغ محصولات'
    )

    shipping_cost = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=Decimal('150000'),
        verbose_name='هزینه ارسال'
    )

    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        verbose_name='مبلغ قابل پرداخت'
    )

    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        verbose_name='وضعیت سفارش'
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        verbose_name='وضعیت پرداخت'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت سفارش'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='آخرین به‌روزرسانی'
    )


    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f'PT-{uuid.uuid4().hex[:12].upper()}'

        super().save(*args, **kwargs)


    def __str__(self):
        return self.order_number


    def show_total_price(self):
        
        return '{:,}'.format(self.total_price)

    def show_subtotal_price(self):
            
            return '{:,}'.format(self.subtotal)

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']


class OrderItemModel(models.Model):

    order = models.ForeignKey(
        OrderModel,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='سفارش'
    )

    product_variant = models.ForeignKey(
        ProductVariantModel,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='تنوع محصول'
    )

    product_name = models.CharField(
        max_length=200,
        verbose_name='نام محصول'
    )

    color_name = models.CharField(
        max_length=50,
        verbose_name='رنگ محصول'
    )

    size_name = models.CharField(
        max_length=20,
        verbose_name='سایز محصول'
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='تعداد'
    )

    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        verbose_name='قیمت واحد'
    )

    line_price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        verbose_name='قیمت کل'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='آخرین به‌روزرسانی'
    )

    def __str__(self):
        return f'{self.product_name} - {self.order.order_number}'


    def show_price(self):
        """
        Returns the product price formatted with thousand separators.

        Converts the product price into a string with commas separating
        thousands for better readability.
        """

        return '{:,}'.format(self.unit_price)

    

    def show_total_price(self):
        
        return '{:,}'.format(self.line_price)


    class Meta:
        verbose_name = 'آیتم سفارش'
        verbose_name_plural = 'آیتم‌های سفارش'
        ordering = ['id']
