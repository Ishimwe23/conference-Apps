"""Session-backed bag helpers.

The bag is a dict in the session: {product_id (str): quantity (int)}.
Nothing is written to the database until checkout.
"""

from decimal import Decimal

from .models import FREE_SHIPPING_FROM, SHIPPING_FLAT, Product, money

SESSION_KEY = 'shop_bag'
MAX_QUANTITY = 20


def get_bag(session):
    raw = session.get(SESSION_KEY) or {}
    bag = {}
    for product_id, quantity in raw.items():
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            continue
        if quantity > 0:
            bag[str(product_id)] = min(quantity, MAX_QUANTITY)
    return bag


def save_bag(session, bag):
    session[SESSION_KEY] = bag
    session.modified = True


def bag_items(bag):
    ids = [int(product_id) for product_id in bag]
    products = {product.id: product for product in Product.objects.filter(id__in=ids)}
    items = []
    for product_id, quantity in bag.items():
        product = products.get(int(product_id))
        if not product:
            continue
        items.append({
            'product': product,
            'quantity': quantity,
            'line_total': product.price * quantity,
            'line_total_display': money(product.price * quantity),
        })
    return items


def bag_totals(items):
    subtotal = sum((item['line_total'] for item in items), Decimal('0.00'))
    shipping = Decimal('0.00') if subtotal >= FREE_SHIPPING_FROM or not items else SHIPPING_FLAT
    return {
        'subtotal': subtotal,
        'shipping': shipping,
        'total': subtotal + shipping,
        'subtotal_display': money(subtotal),
        'shipping_display': 'Complimentary' if shipping == 0 else money(shipping),
        'total_display': money(subtotal + shipping),
    }
