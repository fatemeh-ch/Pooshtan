
from django.urls import path

from cart.views import (
    CartSummaryTemplateView,
    AddToCartView,
    UpdateCartItemQuantityView,
    RemoveCartItemView,
    ClearCartView
)


app_name = 'cart'

urlpatterns = [
    path('summary/', CartSummaryTemplateView.as_view(), name='cart-summary'),

    path('add/', AddToCartView.as_view(), name='add-to-cart'),

    path('item/update/', UpdateCartItemQuantityView.as_view(),
         name='update-cart-item'),

    path('item/remove/', RemoveCartItemView.as_view(), name='remove-cart-item'),

    path('clear/', ClearCartView.as_view(), name='clear-cart'),
]
