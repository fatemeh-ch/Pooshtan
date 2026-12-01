import secrets

from django.db import transaction

from shop.choices import ProductStatusType
from shop.models import ProductVariantModel

from .models import CartModel, CartItemModel


def get_or_create_cart(request):
    """
    Retrieves the existing cart or creates a new one
    for the authenticated user or guest.
    """

    if request.user.is_authenticated:
        cart, _ = CartModel.objects.get_or_create(
            user=request.user
        )

    else:
        guest_token = request.session.get('cart_guest_token')

        if not guest_token:
            guest_token = secrets.token_urlsafe(32)
            request.session['cart_guest_token'] = guest_token

        cart, _ = CartModel.objects.get_or_create(
            guest_token=guest_token
        )

    return cart


@transaction.atomic
def add_to_cart(request, variant_id, quantity=1):
    """
    Adds a product variant to the user's or guest's cart.

    Increases the existing item quantity or creates a new cart item.
    Limits the quantity to the available stock.
    """

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValueError('تعداد واردشده معتبر نیست.')

    if quantity < 1:
        raise ValueError('تعداد باید حداقل یک باشد.')

    try:
        variant = ProductVariantModel.objects.select_for_update().get(
            pk=variant_id
        )
    except ProductVariantModel.DoesNotExist:
        raise ValueError('تنوع محصول موردنظر پیدا نشد.')

    product = variant.product_color.product

    if product.status != ProductStatusType.PUBLISHED:
        raise ValueError('این محصول در حال حاضر قابل خرید نیست.')

    if variant.stock < 1:
        raise ValueError('این تنوع محصول موجود نیست.')

    cart = get_or_create_cart(request)

    cart_item, created = CartItemModel.objects.get_or_create(
        cart=cart,
        variant=variant,
        defaults={
            'quantity': min(quantity, variant.stock)
        }
    )

    if not created:
        cart_item.quantity = min(
            cart_item.quantity + quantity,
            variant.stock
        )

        cart_item.save()

    return cart_item