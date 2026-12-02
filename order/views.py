from decimal import Decimal

from django.views.generic import TemplateView

from cart.services import get_or_create_cart
from .services import calculate_product_price, SHIPPING_COST


class CheckoutTemplateView(TemplateView):
    template_name = 'order/checkout.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        cart = get_or_create_cart(self.request)

        cart_items = list(
            cart.items.select_related(
                'variant__product_color__product',
                'variant__product_color__color',
                'variant__product_size',
            )
        )

        subtotal = Decimal('0')

        for item in cart_items:
            product = item.variant.product_color.product

            unit_price = calculate_product_price(product)
            item_total = unit_price * item.quantity

            item.show_total_price = f'{item_total:,.0f}'
            subtotal += item_total

        total_price = subtotal + SHIPPING_COST

        context.update({
            'cart_items': cart_items,
            'show_subtotal': f'{subtotal:,.0f}',
            'show_shipping_cost': f'{SHIPPING_COST:,.0f}',
            'show_total_price': f'{total_price:,.0f}',
        })

        return context