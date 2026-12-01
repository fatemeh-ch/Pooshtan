from django.contrib import admin

from .models import CartModel, CartItemModel

# Register your models here.

class CartItemInline(admin.TabularInline):
    """
    Displays cart items inside the cart administration page.
    """

    model = CartItemModel
    extra = 0
    autocomplete_fields = ('variant',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CartModel)
class CartModelAdmin(admin.ModelAdmin):
    """
    Admin configuration for shopping carts.
    """

    list_display = (
        'id',
        'user',
        'guest_token',
        'created_at',
        'updated_at',
    )

    list_display_links = ('id', 'user')

    search_fields = (
        'user__email',
        'guest_token',
    )

    list_filter = (
        'created_at',
        'updated_at',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    inlines = (CartItemInline,)

    date_hierarchy = 'created_at'

    ordering = ('-created_at',)


@admin.register(CartItemModel)
class CartItemModelAdmin(admin.ModelAdmin):
    """
    Admin configuration for shopping cart items.
    """

    list_display = (
        'id',
        'cart',
        'get_product_title',
        'variant',
        'quantity',
        'created_at',
        'updated_at',
    )

    list_display_links = ('id', 'get_product_title')

    search_fields = (
        'cart__user__email',
        'cart__guest_token',
        'variant__product_color__product__title',
    )

    list_filter = (
        'created_at',
        'updated_at',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    autocomplete_fields = (
        'cart',
        'variant',
    )

    date_hierarchy = 'created_at'

    ordering = ('-created_at',)

    @admin.display(description='محصول')
    def get_product_title(self, obj):
        """
        Returns the title of the product associated with the variant.
        """

        return obj.variant.product_color.product.title
