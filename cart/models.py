from django.core.validators import MinValueValidator
from django.conf import settings
from django.db import models
from django.db.models import Q

from shop.models import ProductVariantModel


class CartModel(models.Model):
    """
    Represents a shopping cart belonging to a user or a guest.

    Stores the owner of the cart and a unique token for identifying
    guest carts.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='cart',
        verbose_name='کاربر'
    )

    guest_token = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        unique=True,
        verbose_name='شناسه مهمان'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='تاریخ تغییر'
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(user__isnull=False, guest_token__isnull=True) |
                    Q(user__isnull=True, guest_token__isnull=False)
                ),
                name='cart_user_or_guest'
            )
        ]

        verbose_name = 'سبد خرید'
        verbose_name_plural = 'سبدهای خرید'

    def __str__(self):
        """
        Returns the cart owner's email or guest identifier.
        """

        if self.user:
            return f'سبد خرید {self.user.email}'

        return f'سبد خرید مهمان {self.guest_token}'


class CartItemModel(models.Model):
    """
    Represents a product variant added to a shopping cart.

    Stores the selected product variant and its quantity.
    """

    cart = models.ForeignKey(
        CartModel,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='سبد خرید'
    )

    variant = models.ForeignKey(
        ProductVariantModel,
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name='تنوع محصول'
    )

    quantity = models.PositiveIntegerField(
        default=1,
        validators=[
            MinValueValidator(1)
        ],
        verbose_name='تعداد'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='تاریخ تغییر'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('cart', 'variant'),
                name='unique_cart_variant'
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name='cart_item_quantity_positive'
            )
        ]

        verbose_name = 'آیتم سبد خرید'
        verbose_name_plural = 'آیتم‌های سبد خرید'

    def __str__(self):
        """
        Returns the product title and its quantity in the cart.
        """

        return (
            f'{self.variant.product_color.product.title} - '
            f'{self.quantity}'
        )