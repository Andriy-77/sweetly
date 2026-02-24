from .models import Product
from decimal import Decimal

def cart_context(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = Decimal('0.00')
    total_quantity = 0

    for product_id, data in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            quantity = data.get('quantity', 0)
            price = Decimal(str(product.price))
            subtotal = price * quantity

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })
            total_price += subtotal
            total_quantity += quantity
        except Product.DoesNotExist:
            pass

    return {
        'cart': cart,
        'cart_items': cart_items,
        'cart_total_price': total_price,
        'cart_total_quantity': total_quantity,
    }
