from django.shortcuts import get_object_or_404
from django.db.models import Count, Q
from django.views.generic import (
    ListView,
    DetailView)

from shop.models import (ProductModel,
                         ProductSizeModel,
                         ProductComment,
                         ProductCategoryModel,
                         ProductSizeModel)

from shop.choices import ProductStatusType

# Create your views here.


class ProductDetailView(DetailView):
    """Display the details of a published product."""

    template_name = 'shop/product-detail.html'

    queryset = ProductModel.objects.filter(
        status=ProductStatusType.PUBLISHED
    )

    slug_url_kwarg = 'slug'
    context_object_name = 'product'

    def get_queryset(self):
        """Optimize queries for product colors, images, and variants."""
        return super().get_queryset().prefetch_related(
            'product_colors__color',
            'product_colors__images',
            'product_colors__variants__product_size',
        )


    def get_context_data(self, **kwargs):
        """Add product color images, sizes, and approved comments to the template context."""

        context = super().get_context_data(**kwargs)

        color_images = []

        for product_color in self.object.product_colors.all():

            images = [
                {
                    'url': image.image.url,
                    'alt': image.alt_text,
                }
                for image in product_color.images.all()
            ]

            color_images.append({
                'id': product_color.id,
                'images': images,
            })

        context['color_images'] = color_images

        context['sizes'] = ProductSizeModel.objects.filter(
            variants__product_color__product=self.object,
            variants__stock__gt=0
        ).distinct()

        context['comments'] = ProductComment.objects.filter(
            product=self.object,
            is_approved=True
        )

        context['similar_products'] = ProductModel.objects.filter(
            status=ProductStatusType.PUBLISHED,
            category=self.object.category
        ).exclude(
            id=self.object.id
        )[:8]

        return context


class ProductListView(ListView):
    """
    Display published products with search, filtering, sorting, and pagination.

    Supports searching products by title and description, filtering by
    category and available sizes, sorting products, and pagination.
    """

    template_name = 'shop/product-list.html'
    queryset = ProductModel.objects.filter(
        status=ProductStatusType.PUBLISHED
    )
    context_object_name = 'products'
    paginate_by = 6

    sort_options = {
        'newest': '-created_at',
        'highest_price': '-price',
        'lowest_price': 'price',
    }

    def get_category(self):
        """
        Retrieve the selected category from GET parameters or URL slug.
        """

        selected_categories = self.request.GET.getlist('category')

        if not selected_categories and self.kwargs.get('slug'):
            category = get_object_or_404(
                ProductCategoryModel,
                slug=self.kwargs['slug'],
                is_active=True
            )

            selected_categories = [str(category.id)]

        return selected_categories

    def get_queryset(self):
        """
        Retrieve published products based on search, filters, and sorting.

        Searches products by title and description, filters them by
        category and available sizes, and sorts the results.
        """

        queryset = super().get_queryset()

        # Search Filter
        search_query = self.request.GET.get('q', '').strip()

        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        # Category Filter
        selected_categories = self.get_category()

        if selected_categories:
            queryset = queryset.filter(
                category__id__in=selected_categories
            )

        # Size Filter
        selected_sizes = self.request.GET.getlist('size')

        if selected_sizes:
            queryset = queryset.filter(
                product_colors__variants__product_size__id__in=selected_sizes,
                product_colors__variants__stock__gt=0,
            ).distinct()

        # Sorting
        selected_sort = self.request.GET.get('sort', 'newest')

        if selected_sort not in self.sort_options:
            selected_sort = 'newest'

        queryset = queryset.order_by(
            self.sort_options[selected_sort]
        )

        return queryset

    def get_context_data(self, **kwargs):
        """
        Add search query, filter options, and selected values to the context.

        Provides active categories with their published product counts,
        available sizes, selected categories and sizes, and sorting option.
        """

        context = super().get_context_data(**kwargs)

        # Categories
        context['categories'] = ProductCategoryModel.objects.filter(
            is_active=True
        ).annotate(
            products_count=Count(
                'products',
                filter=Q(
                    products__status=ProductStatusType.PUBLISHED
                )
            )
        )

        # Sizes
        context['sizes'] = ProductSizeModel.objects.all()

        # Search Query
        search_query = self.request.GET.get('q', '').strip()
        context['search_query'] = search_query

        # Selected Categories
        selected_categories = self.get_category()

        if not selected_categories and search_query:
            selected_categories = self.object_list.values_list(
                'category_id',
                flat=True
            ).distinct()

            selected_categories = [
                str(category_id)
                for category_id in selected_categories
            ]

        context['selected_categories'] = selected_categories

        # Selected Sizes
        context['selected_sizes'] = self.request.GET.getlist('size')

        # Selected Sorting
        selected_sort = self.request.GET.get('sort', 'newest')

        if selected_sort not in self.sort_options:
            selected_sort = 'newest'

        context['selected_sort'] = selected_sort

        return context
