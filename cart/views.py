from django.shortcuts import redirect
from django.views import View
from django.views.generic import TemplateView
from django.contrib import messages

from shop.models import ProductVariantModel

from .services import add_to_cart


class CartSummaryTemplateView(TemplateView):
    template_name = 'cart/cart-summary.html'


class AddToCartView(View):

    def post(self, request):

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