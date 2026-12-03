
from decimal import Decimal

from django.db import transaction

from cart.services import get_or_create_cart
from shop.choices import ProductStatusType

from .models import OrderModel, OrderItemModel


SHIPPING_COST = Decimal('150000')


def calculate_product_price(product):
    """
    Calculates the final product price after applying its discount.
    """

    discount_amount = (
        product.price * Decimal(product.discount_percent) / Decimal('100')
    )

    return Decimal(round(product.price - discount_amount))


@transaction.atomic
def create_order(
    request,
    recipient_first_name,
    recipient_last_name,
    phone_number,
    province,
    city,
    full_address,
    postal_code,
    receipt_image,
):
    """
    Creates an order from the authenticated user's shopping cart.

    Calculates prices, creates order items, and clears the cart
    after successfully creating the order.
    """

    if not request.user.is_authenticated:
        raise ValueError('برای ثبت سفارش ابتدا وارد حساب کاربری خود شوید.')

    cart = get_or_create_cart(request)

    cart_items = list(
        cart.items.select_for_update().select_related(
            'variant__product_color__product',
            'variant__product_color__color',
            'variant__product_size',
        )
    )

    if not cart_items:
        raise ValueError('سبد خرید شما خالی است.')

    order_items_data = []
    subtotal = Decimal('0')

    for cart_item in cart_items:

        variant = cart_item.variant
        product = variant.product_color.product

        if product.status != ProductStatusType.PUBLISHED:
            raise ValueError(
                f'محصول {product.title} در حال حاضر قابل خرید نیست.'
            )

        if variant.stock < cart_item.quantity:
            raise ValueError(
                f'موجودی محصول {product.title} کافی نیست.'
            )

        unit_price = calculate_product_price(product)
        line_price = unit_price * cart_item.quantity

        subtotal += line_price

        order_items_data.append({
            'variant': variant,
            'product_name': product.title,
            'color_name': variant.product_color.color.title,
            'size_name': variant.product_size.title,
            'quantity': cart_item.quantity,
            'unit_price': unit_price,
            'line_price': line_price,
        })

    total_price = subtotal + SHIPPING_COST

    order = OrderModel.objects.create(
        user=request.user,
        recipient_first_name=recipient_first_name,
        recipient_last_name=recipient_last_name,
        phone_number=phone_number,
        province=province,
        city=city,
        full_address=full_address,
        postal_code=postal_code,
        receipt_image=receipt_image,
        subtotal=subtotal,
        shipping_cost=SHIPPING_COST,
        total_price=total_price,
        status=OrderModel.OrderStatus.PENDING,
        payment_status=OrderModel.PaymentStatus.PENDING,
    )

    for item in order_items_data:

        OrderItemModel.objects.create(
            order=order,
            product_variant=item['variant'],
            product_name=item['product_name'],
            color_name=item['color_name'],
            size_name=item['size_name'],
            quantity=item['quantity'],
            unit_price=item['unit_price'],
            line_price=item['line_price'],
        )

    cart.items.all().delete()

    return order


@transaction.atomic
def approve_order_payment(order):
    """
    Approves an order payment and decreases product variant stock.
    """

    order = OrderModel.objects.select_for_update().get(pk=order.pk)

    if order.payment_status != OrderModel.PaymentStatus.PENDING:
        raise ValueError('وضعیت پرداخت این سفارش قبلاً بررسی شده است.')

    order_items = OrderItemModel.objects.filter(order=order)

    variants = []

    # Check stock availability before decreasing it.
    for item in order_items:
        variant = item.product_variant.__class__.objects.select_for_update().get(
            pk=item.product_variant_id
        )

        if variant.stock < item.quantity:
            raise ValueError(
                f'موجودی محصول {item.product_name} کافی نیست.'
            )

        variants.append((variant, item.quantity))

    # Decrease product stock.
    for variant, quantity in variants:
        variant.stock -= quantity
        variant.save(update_fields=['stock'])

    order.payment_status = OrderModel.PaymentStatus.APPROVED
    order.status = OrderModel.OrderStatus.CONFIRMED

    order.save(update_fields=['payment_status', 'status', 'updated_at'])

    return order


@transaction.atomic
def reject_order_payment(order):
    """
    Rejects an order payment without changing the order status.
    """

    order = OrderModel.objects.select_for_update().get(pk=order.pk)

    if order.payment_status != OrderModel.PaymentStatus.PENDING:
        raise ValueError('وضعیت پرداخت این سفارش قبلاً بررسی شده است.')

    order.payment_status = OrderModel.PaymentStatus.REJECTED
    order.save(update_fields=['payment_status', 'updated_at'])

    return order



@transaction.atomic
def update_order_status(order, new_status):
    """
    Updates an order status through valid status transitions.
    """

    order = OrderModel.objects.select_for_update().get(pk=order.pk)

    if order.payment_status != OrderModel.PaymentStatus.APPROVED:
        raise ValueError(
            'وضعیت سفارش فقط پس از تأیید پرداخت قابل تغییر است.'
        )

    allowed_transitions = {
        OrderModel.OrderStatus.CONFIRMED: (
            OrderModel.OrderStatus.PROCESSING,
        ),
        OrderModel.OrderStatus.PROCESSING: (
            OrderModel.OrderStatus.SHIPPED,
        ),
    }

    allowed_statuses = allowed_transitions.get(order.status, ())

    if new_status not in allowed_statuses:
        raise ValueError('تغییر وضعیت سفارش امکان‌پذیر نیست.')

    order.status = new_status

    order.save(update_fields=['status', 'updated_at'])

    return order
