from django.urls import path

from cart.views import CartSummaryTemplateView, AddToCartView


app_name = 'cart'

urlpatterns = [
    path('summary/', CartSummaryTemplateView.as_view(), name='cart-summary'),
    path('add/', AddToCartView.as_view(), name='add-to-cart'),
]