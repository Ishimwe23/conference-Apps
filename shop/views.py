from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import MAX_QUANTITY, bag_items, bag_totals, get_bag, save_bag
from .forms import CheckoutForm
from .models import Category, Order, OrderItem, Product


def _safe_next(request, fallback):
    target = request.POST.get('next') or ''
    if target and url_has_allowed_host_and_scheme(
        target,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return target
    return fallback


def home(request):
    products = list(Product.objects.filter(in_stock=True).select_related('category')[:6])
    hero_product = next((product for product in products if product.featured), None)
    return render(request, 'shop/home.html', {
        'products': products,
        'hero_product': hero_product or (products[0] if products else None),
        'categories': Category.objects.all(),
    })


def collection(request, slug=None):
    products = Product.objects.filter(in_stock=True).select_related('category')
    active = None
    if slug:
        active = get_object_or_404(Category, slug=slug)
        products = products.filter(category=active)
    return render(request, 'shop/collection.html', {
        'products': products,
        'categories': Category.objects.all(),
        'active_category': active,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related('category'), slug=slug)
    related = (
        Product.objects.filter(in_stock=True, category=product.category)
        .exclude(pk=product.pk)
        .select_related('category')[:3]
    )
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related': related,
    })


@require_POST
def add_to_bag(request):
    product = get_object_or_404(Product, pk=request.POST.get('product_id'), in_stock=True)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, MAX_QUANTITY))

    bag = get_bag(request.session)
    key = str(product.pk)
    bag[key] = min(bag.get(key, 0) + quantity, MAX_QUANTITY)
    save_bag(request.session, bag)
    request.session['shop_bag_open'] = True

    return redirect(_safe_next(request, product.get_absolute_url()))


@require_POST
def update_bag(request):
    bag = get_bag(request.session)
    key = str(request.POST.get('product_id', ''))
    action = request.POST.get('action')

    if key in bag:
        if action == 'increase':
            bag[key] = min(bag[key] + 1, MAX_QUANTITY)
        elif action == 'decrease':
            bag[key] -= 1
            if bag[key] <= 0:
                bag.pop(key, None)
        elif action == 'remove':
            bag.pop(key, None)
        save_bag(request.session, bag)
        request.session['shop_bag_open'] = True

    return redirect(_safe_next(request, reverse('shop:collection')))


def checkout(request):
    bag = get_bag(request.session)
    items = bag_items(bag)
    if not items:
        return redirect('shop:collection')

    totals = bag_totals(items)
    form = CheckoutForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            order = Order.objects.create(
                full_name=form.cleaned_data['full_name'],
                email=form.cleaned_data['email'],
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                country=form.cleaned_data['country'],
                subtotal=totals['subtotal'],
                shipping=totals['shipping'],
                total=totals['total'],
            )
            OrderItem.objects.bulk_create([
                OrderItem(
                    order=order,
                    product=item['product'],
                    name=item['product'].name,
                    price=item['product'].price,
                    quantity=item['quantity'],
                )
                for item in items
            ])
        save_bag(request.session, {})
        request.session.pop('shop_bag_open', None)
        return redirect('shop:order_confirmation', number=order.number)

    return render(request, 'shop/checkout.html', {
        'form': form,
        'items': items,
        'totals': totals,
    })


def order_confirmation(request, number):
    order = get_object_or_404(Order.objects.prefetch_related('items'), number=number)
    return render(request, 'shop/order_confirmation.html', {'order': order})
