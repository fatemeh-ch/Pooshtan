from django.urls import path

from .views import (
    ProductDetailView,
    ProductListView
)


app_name = 'shop'


urlpatterns = [
    path('product/<slug:slug>/', ProductDetailView.as_view(), name='product-detail'),
    path('product-list/', ProductListView.as_view(), name='product-list'),
    path('product-category/<slug:slug>/', ProductListView.as_view(), name='product-category'),
]
