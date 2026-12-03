from .cart import bag_items, bag_totals, get_bag


def bag(request):
    """Expose the bag to every template so the side tray can render anywhere."""
    items = bag_items(get_bag(request.session))
    totals = bag_totals(items)
    return {
        'bag_items': items,
        'bag_count': sum(item['quantity'] for item in items),
        'bag_subtotal': totals['subtotal_display'],
        'bag_open': request.session.pop('shop_bag_open', False),
    }
