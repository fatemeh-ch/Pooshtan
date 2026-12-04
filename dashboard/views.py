
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, DetailView

from order.models import OrderModel


class DashboardTemplateView(LoginRequiredMixin, TemplateView):
    """
    Displays the user dashboard and their orders.
    """

    template_name = 'dashboard/dashboard.html'

    def get_context_data(self, **kwargs):
        """
        Adds the authenticated user's orders to the context.
        """

        context = super().get_context_data(**kwargs)

        context['orders'] = OrderModel.objects.filter(
            user=self.request.user
        ).order_by('-created_at')

        return context


class OrderDetailView(LoginRequiredMixin, DetailView):
    """
    Displays the details of an order belonging to the authenticated user.
    """

    model = OrderModel
    template_name = 'dashboard/order-detail.html'
    context_object_name = 'order'
    slug_field = 'order_number'
    slug_url_kwarg = 'order_number'

    def get_queryset(self):
        """
        Returns the authenticated user's orders with related product images.
        """

        return OrderModel.objects.filter(
            user=self.request.user
        ).prefetch_related(
            'items__product_variant__product_color__images'
        )
