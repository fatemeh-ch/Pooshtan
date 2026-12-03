from decimal import Decimal

from django.shortcuts import redirect
from django.views import View
from django.views.generic import TemplateView
from django.contrib import messages

from shop.models import ProductVariantModel

from .services import (
    add_to_cart,
    get_or_create_cart,
    synchronize_cart_with_stock,
    update_cart_item_quantity,
    remove_cart_item,
    clear_cart
)


class CartSummaryTemplateView(TemplateView):
    """
    Displays the user's or guest's shopping cart.

    Retrieves cart items, calculates discounted prices,
    shipping cost, subtotal and final payable amount.
    """

    template_name = 'cart/cart-summary.html'

    def get_context_data(self, **kwargs):
        """
        Adds cart items and calculated prices to the template context.
        """

        context = super().get_context_data(**kwargs)

        cart = synchronize_cart_with_stock(self.request)

        cart_items = cart.items.select_related(
            'variant__product_color__product',
            'variant__product_color__color',
            'variant__product_size'
        ).prefetch_related(
            'variant__product_color__images'
        )

        cart_items = list(cart_items)

        subtotal = Decimal('0')
        total_quantity = 0

        for item in cart_items:

            product = item.variant.product_color.product

            # Calculate discounted unit price
            discount_amount = (
                product.price * Decimal(product.discount_percent) / Decimal('100')
            )

            item.unit_price = Decimal(round(product.price - discount_amount))

            # Calculate total price for this item
            item.total_price = item.unit_price * item.quantity

            # Format prices with thousand separators
            item.show_unit_price = '{:,}'.format(item.unit_price)
            item.show_total_price = '{:,}'.format(item.total_price)

            # Get product images
            item.product_images = list(
                item.variant.product_color.images.all()
            )

            subtotal += item.total_price
            total_quantity += item.quantity

        # Shipping cost
        shipping_cost = Decimal('150000') if cart_items else Decimal('0')

        # Final payable amount
        total_price = subtotal + shipping_cost

        # Format summary prices
        show_subtotal = '{:,}'.format(subtotal)
        show_shipping_cost = '{:,}'.format(shipping_cost)
        show_total_price = '{:,}'.format(total_price)

        context['cart'] = cart
        context['cart_items'] = cart_items
        context['subtotal'] = subtotal
        context['shipping_cost'] = shipping_cost
        context['total_price'] = total_price
        context['total_quantity'] = total_quantity

        context['show_subtotal'] = show_subtotal
        context['show_shipping_cost'] = show_shipping_cost
        context['show_total_price'] = show_total_price

        return context


class AddToCartView(View):
    """
    Handles adding a product variant to the shopping cart.
    """

    def post(self, request):
        """
        Validates the selected color and size,
        then adds the product variant to the cart.
        """

        color_id = request.POST.get('color_id')
        size_id = request.POST.get('size_id')
        quantity = request.POST.get('quantity', 1)

        if not color_id or not size_id:
            messages.error(request, 'لطفاً رنگ و سایز محصول را انتخاب کنید.')
            return redirect(request.META.get('HTTP_REFERER', '/'))

        try:
            variant = ProductVariantModel.objects.get(
                product_color_id=color_id,
                product_size_id=size_id
            )

            add_to_cart(
                request=request,
                variant_id=variant.id,
                quantity=quantity
            )

            messages.success(request, 'محصول به سبد خرید اضافه شد.')

        except ProductVariantModel.DoesNotExist:
            messages.error(request, 'تنوع انتخاب‌شده برای این محصول موجود نیست.')

        except ValueError as error:
            messages.error(request, str(error))

        return redirect(request.META.get('HTTP_REFERER', '/'))


class UpdateCartItemQuantityView(View):
    """
    Handles increasing or decreasing the quantity of a cart item.
    """

    def post(self, request):
        """
        Updates the selected cart item's quantity
        and displays the result using Django messages.
        """

        item_id = request.POST.get('item_id')
        action = request.POST.get('action')

        if not item_id:
            messages.error(request, 'آیتم موردنظر مشخص نشده است.')
            return redirect('cart:cart-summary')

        try:
            cart_item = update_cart_item_quantity(
                request=request,
                item_id=item_id,
                action=action
            )

            if cart_item is None:
                messages.warning(
                    request,
                    'این محصول دیگر قابل خرید نیست و از سبد خرید حذف شد.'
                )
            else:
                messages.success(
                    request,
                    'تعداد محصول به‌روزرسانی شد.'
                )

        except ValueError as error:
            messages.error(request, str(error))

        return redirect('cart:cart-summary')


class RemoveCartItemView(View):
    """
    Handles removing a product from the shopping cart.
    """

    def post(self, request):
        """
        Removes the selected cart item
        and displays the result using Django messages.
        """

        item_id = request.POST.get('item_id')

        if not item_id:
            messages.error(request, 'آیتم موردنظر مشخص نشده است.')
            return redirect('cart:cart-summary')

        try:
            remove_cart_item(
                request=request,
                item_id=item_id
            )

            messages.success(request, 'محصول از سبد خرید حذف شد.')

        except ValueError as error:
            messages.error(request, str(error))

        return redirect('cart:cart-summary')


class ClearCartView(View):
    """
    Handles removing all products from the shopping cart.
    """

    def post(self, request):
        """
        Clears all items from the current user's or guest's cart.
        """

        clear_cart(request)

        messages.success(request, 'تمام محصولات از سبد خرید حذف شدند.')

        return redirect('cart:cart-summary')


class AddFirstVariantToCartView(View):
    """
    Adds the first registered variant of a product to the shopping cart.
    """

    def post(self, request, product_id):
        """
        Finds the first variant of the selected product
        and adds one unit to the shopping cart.
        """

        variant = ProductVariantModel.objects.filter(
            product_color__product_id=product_id
        ).order_by('id').first()

        if not variant:
            messages.error(request, 'این محصول واریانتی ندارد.')
            return redirect(request.META.get('HTTP_REFERER', '/'))

        try:
            add_to_cart(
                request=request,
                variant_id=variant.id
            )

            messages.success(request, 'محصول به سبد خرید اضافه شد.')

        except ValueError as error:
            messages.error(request, str(error))

        return redirect(request.META.get('HTTP_REFERER', '/'))
