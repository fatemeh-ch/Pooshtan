from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import DetailView, FormView

from cart.services import get_or_create_cart
from .forms import CheckoutForm
from .models import OrderModel
from .services import calculate_product_price, SHIPPING_COST, create_order


class CheckoutFormView(LoginRequiredMixin, FormView):
    """
    Displays the checkout page, validates customer information,
    and creates an order from the authenticated user's cart.
    """

    form_class = CheckoutForm
    template_name = 'order/checkout.html'

    def get_context_data(self, **kwargs):
        """
        Adds cart items and order price details to the template context.
        """

        context = super().get_context_data(**kwargs)

        cart = get_or_create_cart(self.request)

        cart_items = list(
            cart.items.select_related(
                'variant__product_color__product',
                'variant__product_color__color',
                'variant__product_size',
            ).prefetch_related(
                'variant__product_color__images'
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

    def form_valid(self, form):
        """
        Creates an order using validated checkout information.
        """

        cleaned_data = form.cleaned_data

        try:
            order = create_order(
                request=self.request,
                recipient_first_name=cleaned_data['recipient_first_name'],
                recipient_last_name=cleaned_data['recipient_last_name'],
                phone_number=cleaned_data['phone_number'],
                province=cleaned_data['province'],
                city=cleaned_data['city'],
                full_address=cleaned_data['full_address'],
                postal_code=cleaned_data['postal_code'],
                receipt_image=cleaned_data['receipt_image'],
            )

        except ValueError as error:
            form.add_error(None, str(error))
            return self.form_invalid(form)

        return redirect(
            'order:success',
            order_number=order.order_number
        )


class OrderSuccessDetailView(LoginRequiredMixin, DetailView):
    """
    Displays the details of a successfully registered order.
    """

    model = OrderModel
    template_name = 'order/success.html'
    context_object_name = 'order'
    slug_field = 'order_number'
    slug_url_kwarg = 'order_number'

    def get_queryset(self):
        """
        Restricts access to orders belonging to the current user.
        """

        return OrderModel.objects.filter(user=self.request.user)
