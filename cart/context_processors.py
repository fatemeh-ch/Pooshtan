from django.db.models import Sum


def cart_item_count(request):
    """
    Returns the total quantity of products in the current user's or guest's cart.
    """

    cart_items = request.user.cart.items.all(
    ) if request.user.is_authenticated and hasattr(request.user, 'cart') else None

    if cart_items is None:
        token = request.session.get('cart_guest_token')

        if not token:
            return {'cart_item_count': 0}

        from .models import CartModel
        cart_items = CartModel.objects.filter(guest_token=token).first()

        if not cart_items:
            return {'cart_item_count': 0}

        cart_items = cart_items.items.all()

    return {
        'cart_item_count': cart_items.aggregate(total=Sum('quantity'))['total'] or 0
    }
