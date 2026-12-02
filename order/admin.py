from django.contrib import admin
from django.utils.html import format_html

from order.models import OrderModel, OrderItemModel


class OrderItemInline(admin.TabularInline):

    model = OrderItemModel
    extra = 1

    fields = (
        'product_variant',
        'product_name',
        'color_name',
        'size_name',
        'quantity',
        'unit_price',
        'line_price',
    )


@admin.register(OrderModel)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'order_number',
        'user',
        'recipient_first_name',
        'recipient_last_name',
        'total_price',
        'status',
        'payment_status',
        'created_at',
    )

    list_filter = (
        'status',
        'payment_status',
        'created_at',
    )

    search_fields = (
        'order_number',
        'user__email',
        'phone_number',
        'recipient_first_name',
        'recipient_last_name',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
        'receipt_preview',
    )

    fieldsets = (
        ('اطلاعات سفارش', {
            'fields': (
                'user',
                'status',
                'payment_status',
            )
        }),

        ('اطلاعات گیرنده', {
            'fields': (
                'recipient_first_name',
                'recipient_last_name',
                'phone_number',
            )
        }),

        ('آدرس ارسال', {
            'fields': (
                'province',
                'city',
                'full_address',
                'postal_code',
            )
        }),

        ('اطلاعات پرداخت', {
            'fields': (
                'receipt_image',
                'receipt_preview',
            )
        }),

        ('اطلاعات مالی', {
            'fields': (
                'subtotal',
                'shipping_cost',
                'total_price',
            )
        }),

        ('تاریخ‌ها', {
            'fields': (
                'created_at',
                'updated_at',
            )
        }),
    )

    inlines = [OrderItemInline]

    ordering = ('-created_at',)

    @admin.display(description='پیش‌نمایش رسید پرداخت')
    def receipt_preview(self, obj):
        if obj and obj.receipt_image:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" width="250" style="border-radius: 8px;">'
                '</a>',
                obj.receipt_image.url,
                obj.receipt_image.url,
            )

        return 'رسیدی بارگذاری نشده است'
