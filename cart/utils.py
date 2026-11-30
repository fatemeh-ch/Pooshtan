
import uuid

from .models import CartModel


def get_cart(request):
    """
    Retrieves the current user's cart or creates a new one.

    Authenticated users are identified by their user account.
    Guest users are identified by a unique token stored in a cookie.
    """

    if request.user.is_authenticated:
        cart, created = CartModel.objects.get_or_create(
            user=request.user
        )

        return cart, None

    guest_token = request.COOKIES.get('cart_token')

    if not guest_token:
        guest_token = uuid.uuid4().hex

    cart, created = CartModel.objects.get_or_create(
        guest_token=guest_token
    )

    return cart, guest_token