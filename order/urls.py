from django.urls import path

from .views import CheckoutTemplateView


app_name = 'order'

urlpatterns = [
    path('checkout/', CheckoutTemplateView.as_view(), name='checkout'),
]