from django.urls import path

from cart.views import CartSummaryTemplateView

app_name = 'cart'


urlpatterns = [
    path('summary/',CartSummaryTemplateView.as_view(),name='cart-summary')
]
