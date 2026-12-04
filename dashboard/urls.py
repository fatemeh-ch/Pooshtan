from django.urls import path
from dashboard.views import DashboardTemplateView, OrderDetailView

app_name = 'dashboard'

urlpatterns = [
    path('', DashboardTemplateView.as_view(), name='home'),
    path('order/<str:order_number>/',
         OrderDetailView.as_view(), name='order-detail'),

]
