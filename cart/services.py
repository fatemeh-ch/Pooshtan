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
def synchronize_cart_with_stock(request):
    """
    Synchronizes cart item quantities with current product stock.

    Removes unavailable products and limits item quantities
    to the available stock.
    """

    cart = get_or_create_cart(request)

    cart_items = cart.items.select_for_update().select_related(
        'variant__product_color__product'
    )

    for cart_item in cart_items:

        variant = ProductVariantModel.objects.select_for_update().get(
            pk=cart_item.variant_id
        )

        product = variant.product_color.product

        if (
            variant.stock < 1 or
            product.status != ProductStatusType.PUBLISHED
        ):
            cart_item.delete()
            continue

        if cart_item.quantity > variant.stock:
            cart_item.quantity = variant.stock

            cart_item.save(update_fields=[
                'quantity',
                'updated_at'
            ])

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
        variant = ProductVariantModel.objects.select_for_update().select_related(
            'product_color__product'
        ).get(pk=variant_id)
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

        cart_item.save(update_fields=['quantity', 'updated_at'])

    return cart_item


@transaction.atomic
def update_cart_item_quantity(request, item_id, action):
    """
    Updates the quantity of an existing cart item.

    Prevents the quantity from exceeding available stock
    or becoming less than one.
    Removes unavailable items from the cart.
    """

    cart = get_or_create_cart(request)

    try:
        cart_item = CartItemModel.objects.select_for_update().select_related(
            'variant__product_color__product'
        ).get(
            pk=item_id,
            cart=cart
        )
    except CartItemModel.DoesNotExist:
        raise ValueError('محصول موردنظر در سبد خرید شما پیدا نشد.')

    variant = ProductVariantModel.objects.select_for_update().get(
        pk=cart_item.variant_id
    )

    product = variant.product_color.product

    if (
        variant.stock < 1 or
        product.status != ProductStatusType.PUBLISHED
    ):
        cart_item.delete()
        return None

    if action == 'increase':

        if cart_item.quantity >= variant.stock:
            raise ValueError(
                f'حداکثر موجودی این محصول {variant.stock} عدد است.'
            )

        cart_item.quantity += 1

    elif action == 'decrease':

        if cart_item.quantity <= 1:
            raise ValueError('تعداد محصول نمی‌تواند کمتر از یک باشد.')

        cart_item.quantity -= 1

    else:
        raise ValueError('درخواست نامعتبر است.')

    cart_item.save(update_fields=['quantity', 'updated_at'])

    return cart_item


@transaction.atomic
def remove_cart_item(request, item_id):
    """
    Removes a product from the current user's or guest's cart.
    """

    cart = get_or_create_cart(request)

    try:
        cart_item = CartItemModel.objects.select_for_update().get(
            pk=item_id,
            cart=cart
        )
    except CartItemModel.DoesNotExist:
        raise ValueError('محصول موردنظر در سبد خرید شما پیدا نشد.')

    cart_item.delete()


@transaction.atomic
def clear_cart(request):
    """
    Removes all products from the current user's or guest's cart.
    """

    cart = get_or_create_cart(request)

    cart.items.all().delete()


@transaction.atomic
def merge_guest_cart(request, user):
    """
    Merges the guest cart into the authenticated user's cart.

    Removes unavailable items from the user's cart,
    combines duplicate variants, and limits quantities
    to the available stock.
    """

    user_cart, _ = CartModel.objects.get_or_create(
        user=user
    )

    # Remove unavailable items from the user's existing cart.

    user_cart.items.filter(
        variant__stock__lte=0
    ).delete()

    user_cart.items.exclude(
        variant__product_color__product__status=ProductStatusType.PUBLISHED
    ).delete()

    # Limit existing user cart quantities to available stock.

    for user_item in user_cart.items.select_related('variant'):
        if user_item.quantity > user_item.variant.stock:
            user_item.quantity = user_item.variant.stock
            user_item.save(update_fields=['quantity', 'updated_at'])

    guest_token = request.session.get('cart_guest_token')

    if not guest_token:
        return

    try:
        guest_cart = CartModel.objects.select_for_update().get(
            guest_token=guest_token
        )
    except CartModel.DoesNotExist:
        request.session.pop('cart_guest_token', None)
        return

    guest_items = guest_cart.items.select_for_update().select_related(
        'variant__product_color__product'
    )

    for guest_item in guest_items:

        variant = ProductVariantModel.objects.select_for_update().select_related(
            'product_color__product'
        ).get(
            pk=guest_item.variant_id
        )

        product = variant.product_color.product

        if (
            variant.stock < 1 or
            product.status != ProductStatusType.PUBLISHED
        ):
            guest_item.delete()
            continue

        user_item = CartItemModel.objects.select_for_update().filter(
            cart=user_cart,
            variant=variant
        ).first()

        if user_item:
            user_item.quantity = min(
                user_item.quantity + guest_item.quantity,
                variant.stock
            )

            user_item.save(update_fields=['quantity', 'updated_at'])

            guest_item.delete()

        else:
            guest_item.cart = user_cart
            guest_item.quantity = min(
                guest_item.quantity,
                variant.stock
            )

            guest_item.save(update_fields=[
                'cart',
                'quantity',
                'updated_at'
            ])

    guest_cart.delete()

    request.session.pop('cart_guest_token', None)
