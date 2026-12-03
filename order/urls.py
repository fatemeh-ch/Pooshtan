
from django.urls import path

from .views import CheckoutFormView, OrderSuccessDetailView


app_name = 'order'

urlpatterns = [
    path('checkout/', CheckoutFormView.as_view(), name='checkout'),
    path('success/<str:order_number>/', OrderSuccessDetailView.as_view(), name='success'),
]
