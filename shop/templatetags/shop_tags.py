from django import template

from shop.models import ProductModel, ProductStatusType


register = template.Library()


@register.inclusion_tag('includes/latest-products.html')
def show_latest_products():
    """
    Display the latest published products.

    Retrieves published products and orders them by creation date,
    showing the newest products first.
    """

    products = ProductModel.objects.filter(
        status=ProductStatusType.PUBLISHED
    ).order_by('-created_at')[:8]

    return {
        'products': products
    }


@register.inclusion_tag('includes/similar-products.html')
def show_similar_products(product):
    """
    Display published products belonging to the same category.

    Excludes the current product and orders similar products
    by their creation date, showing the newest products first.
    """

    similar_products = ProductModel.objects.filter(
        status=ProductStatusType.PUBLISHED,
        category=product.category
    ).exclude(
        id=product.id
    ).order_by('-created_at')

    return {
        'similar_products': similar_products
    }
