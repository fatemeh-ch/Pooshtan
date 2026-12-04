from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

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
