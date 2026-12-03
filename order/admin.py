from django.contrib import admin, messages
from django.utils.html import format_html

from order.models import OrderModel, OrderItemModel
from order.services import (
    approve_order_payment,
    reject_order_payment,
    update_order_status,
)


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
        'status',
        'payment_status',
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

    actions = (
        'approve_selected_orders',
        'reject_selected_orders',
        'start_processing_selected_orders',
        'ship_selected_orders',
    )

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

    @admin.action(description='تأیید پرداخت سفارش‌های انتخاب‌شده')
    def approve_selected_orders(self, request, queryset):

        success_count = 0
        error_count = 0

        for order in queryset:
            try:
                approve_order_payment(order)
                success_count += 1

            except ValueError as error:
                error_count += 1
                self.message_user(
                    request,
                    f'سفارش {order.order_number}: {error}',
                    level=messages.ERROR,
                )

        if success_count:
            self.message_user(
                request,
                f'پرداخت {success_count} سفارش با موفقیت تأیید شد.',
                level=messages.SUCCESS,
            )

        if error_count:
            self.message_user(
                request,
                f'پرداخت {error_count} سفارش تأیید نشد.',
                level=messages.WARNING,
            )

    @admin.action(description='رد پرداخت سفارش‌های انتخاب‌شده')
    def reject_selected_orders(self, request, queryset):

        success_count = 0
        error_count = 0

        for order in queryset:
            try:
                reject_order_payment(order)
                success_count += 1

            except ValueError as error:
                error_count += 1
                self.message_user(
                    request,
                    f'سفارش {order.order_number}: {error}',
                    level=messages.ERROR,
                )

        if success_count:
            self.message_user(
                request,
                f'پرداخت {success_count} سفارش رد شد.',
                level=messages.SUCCESS,
            )

        if error_count:
            self.message_user(
                request,
                f'پرداخت {error_count} سفارش رد نشد.',
                level=messages.WARNING,
            )

    @admin.action(description='شروع آماده‌سازی سفارش‌های انتخاب‌شده')
    def start_processing_selected_orders(self, request, queryset):

        success_count = 0
        error_count = 0

        for order in queryset:
            try:
                update_order_status(
                    order,
                    OrderModel.OrderStatus.PROCESSING
                )
                success_count += 1

            except ValueError as error:
                error_count += 1
                self.message_user(
                    request,
                    f'سفارش {order.order_number}: {error}',
                    level=messages.ERROR,
                )

        if success_count:
            self.message_user(
                request,
                f'وضعیت {success_count} سفارش به در حال آماده‌سازی تغییر کرد.',
                level=messages.SUCCESS,
            )

        if error_count:
            self.message_user(
                request,
                f'وضعیت {error_count} سفارش تغییر نکرد.',
                level=messages.WARNING,
            )

    @admin.action(description='ارسال سفارش‌های انتخاب‌شده')
    def ship_selected_orders(self, request, queryset):

        success_count = 0
        error_count = 0

        for order in queryset:
            try:
                update_order_status(
                    order,
                    OrderModel.OrderStatus.SHIPPED
                )
                success_count += 1

            except ValueError as error:
                error_count += 1
                self.message_user(
                    request,
                    f'سفارش {order.order_number}: {error}',
                    level=messages.ERROR,
                )

        if success_count:
            self.message_user(
                request,
                f'وضعیت {success_count} سفارش به ارسال شده تغییر کرد.',
                level=messages.SUCCESS,
            )

        if error_count:
            self.message_user(
                request,
                f'وضعیت {error_count} سفارش تغییر نکرد.',
                level=messages.WARNING,
            )
