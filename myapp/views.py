from pathlib import Path

from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from django.templatetags.static import static
from django.core.paginator import Paginator
from django.db import models
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm

from .forms import RegistrationForm, CheckoutForm
from .models import Product, Order, OrderItem


# Initial product data (used to populate the DB if empty)
INITIAL_PRODUCTS = [
    {
        'slug': 'voltride-s1',
        'name': 'VoltRide S1',
        'category': 'Electric Scooters',
        'description': 'A nimble city scooter with 28-mile range and fast charging capabilities.',
        'details': 'Compact design, premium matte finish, and advanced LED controls for daily commuters.',
        'specs': ['18 mph top speed', '28-mile range', 'LED display & lights'],
        'price': 'KSH 89,900',
        'badge': 'Best seller',
        'icon': 'scooter',
        'static_image': 'images/scooter1.webp',
        'gallery': ['images/scooter2.jpg', 'images/scooter3.webp'],
    },
    {
        'slug': 'urbanglide-e2',
        'name': 'UrbanGlide E2',
        'category': 'E-Bike',
        'description': 'A sleek electric bike built for comfort and long-distance commuting.',
        'details': 'Hydraulic brakes, smart ride modes, and a responsive frame for city journeys.',
        'specs': ['45-mile range', '7-speed drivetrain', 'suspension fork'],
        'price': 'KSH 149,900',
        'badge': 'Top rated',
        'icon': 'ebike',
        'static_image': 'images/ebike2.webp',
        'gallery': ['images/ebike3.webp', 'images/ebike4.png'],
    },
    {
        'slug': 'rushrider-x',
        'name': 'RushRider X',
        'category': 'Electric Scooters',
        'description': 'High-torque acceleration and dynamic handling for modern urban riders.',
        'details': 'Dual disc brakes, foldable frame, and premium suspension for weekend freedom.',
        'specs': ['22 mph max speed', 'dual disc brakes', 'compact foldable frame'],
        'price': 'KSH 119,900',
        'badge': 'New arrival',
        'icon': 'trike',
        'static_image': 'images/scooter4.jpg',
        'gallery': ['images/scooter5.jpg', 'images/scooter6.jpg'],
    },
    {
        'slug': 'citycruise-e3',
        'name': 'CityCruise E3',
        'category': 'E-Bike',
        'description': 'A polished commuter e-bike with intelligent display and ride-assist modes.',
        'details': 'Intelligent speed control, integrated rear rack, and comfortable ergonomics.',
        'specs': ['35-mile range', 'smart display', 'built-in rack'],
        'price': 'KSH 159,900',
        'badge': 'Featured',
        'icon': 'ebike',
        'static_image': 'images/ebike3.webp',
        'gallery': ['images/ebike5.webp', 'images/ebike6.webp', 'images/ebike7.webp'],
    },
]

CATEGORIES = ['Electric Scooters', 'E-Bikes', 'Accessories', 'Deals']

DEAL_OFFERS = [
    {
        'slug': 'voltride-s1',
        'headline': 'Launch discount – VoltRide S1',
        'price': 'KSH 84,900',
        'savings': 'Save KSH 5,000 today',
        'description': 'City-ready scooter with fast charging and premium lighting.',
    },
    {
        'slug': 'urbanglide-e2',
        'headline': 'Bundle deal – UrbanGlide E2 + helmet',
        'price': 'KSH 159,900',
        'savings': 'Includes a free premium helmet',
        'description': 'Comfort e-bike package for safe and stylish commuting.',
    },
    {
        'slug': 'rushrider-x',
        'headline': 'Weekend sport offer – RushRider X',
        'price': 'KSH 107,900',
        'savings': 'Save KSH 12,000 on performance upgrades',
        'description': 'High-torque electric scooter built for dynamic riders.',
    },
    {
        'slug': 'citycruise-e3',
        'headline': 'Premium commuter deal – CityCruise E3',
        'price': 'KSH 149,900',
        'savings': 'Free service check on first delivery',
        'description': 'Reliable e-bike for long-range city journeys.',
    },
]


def ensure_products_exist():
    if Product.objects.exists():
        return
    for item in INITIAL_PRODUCTS:
        Product.objects.create(
            slug=item['slug'],
            name=item['name'],
            category=item['category'],
            description=item.get('description', ''),
            details=item.get('details', ''),
            specs=item.get('specs', []),
            price=item.get('price', ''),
            badge=item.get('badge', ''),
            icon=item.get('icon', ''),
            static_image=item.get('static_image', ''),
            gallery=item.get('gallery', []),
            available=True,
        )


def nav_context(request):
    return {
        'categories': CATEGORIES,
        'cart_count': len(request.session.get('cart', {})),
    }


def get_gallery_images():
    static_dir = Path(__file__).resolve().parent / 'static' / 'images'
    gallery_items = []

    product_map = []
    for product in Product.objects.filter(available=True):
        if product.static_image:
            product_map.append((product.static_image, product))
        for image in product.gallery or []:
            product_map.append((image, product))

    fallback_scooter = Product.objects.filter(category__icontains='scooter').first()
    fallback_ebike = Product.objects.filter(category__icontains='bike').first()

    if static_dir.exists():
        for img_path in sorted(static_dir.iterdir()):
            if img_path.suffix.lower() not in {'.jpg', '.jpeg', '.png', '.webp', '.gif'}:
                continue
            if img_path.name.lower().startswith('carousel'):
                continue
            rel_path = f'images/{img_path.name}'
            matched = next((prod for path, prod in product_map if path == rel_path), None)
            if matched:
                gallery_items.append({
                    'url': static(rel_path),
                    'name': matched.name,
                    'price': matched.price,
                    'category': matched.category,
                    'product': matched,
                })
            else:
                category = 'Featured'
                matched_product = None
                if 'scooter' in img_path.name.lower():
                    category = 'Electric Scooters'
                    matched_product = fallback_scooter
                elif 'ebike' in img_path.name.lower() or 'e-bike' in img_path.name.lower():
                    category = 'E-Bikes'
                    matched_product = fallback_ebike
                gallery_items.append({
                    'url': static(rel_path),
                    'name': img_path.stem.replace('-', ' ').title(),
                    'price': 'KSH 89,900' if 'scooter' in img_path.name.lower() else 'KSH 149,900',
                    'category': category,
                    'product': matched_product,
                })
    return gallery_items


def get_carousel_images():
    static_dir = Path(__file__).resolve().parent / 'static' / 'images'
    images = []
    if static_dir.exists():
        for img_path in sorted(static_dir.iterdir()):
            if img_path.suffix.lower() not in {'.jpg', '.jpeg', '.png', '.webp', '.gif'}:
                continue
            if img_path.name.lower().startswith('carousel'):
                images.append(static(f'images/{img_path.name}'))
    return images


def home(request):
    ensure_products_exist()
    qs = Product.objects.filter(available=True).order_by('name')
    
    # paginate on homepage: 6 per page
    paginator = Paginator(qs, 6)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    context = {
        'products': page_obj.object_list,
        'page_obj': page_obj,
        'gallery_images': get_gallery_images(),
        'carousel_images': get_carousel_images(),
        'featured_count': qs.count(),
        **nav_context(request),
    }
    return render(request, 'myapp/index.html', context)


def deals(request):
    ensure_products_exist()
    offers = []
    for offer in DEAL_OFFERS:
        try:
            product = Product.objects.get(slug=offer['slug'])
            image_url = product.image_url
        except Product.DoesNotExist:
            product = None
            image_url = static('images/scooter1.webp')
        offers.append({
            'headline': offer['headline'],
            'price': offer['price'],
            'savings': offer['savings'],
            'description': offer['description'],
            'image_url': image_url,
            'product': product,
        })

    return render(request, 'myapp/deals.html', {
        'offers': offers,
        **nav_context(request),
    })


def products(request):
    ensure_products_exist()
    query = request.GET.get('q', '').strip()
    qs = Product.objects.filter(available=True)
    if query:
        qs = qs.filter(
            models.Q(name__icontains=query) |
            models.Q(category__icontains=query) |
            models.Q(description__icontains=query)
        )
    # category filter
    category = request.GET.get('category')
    if category:
        # Make 'Electric Scooters' include any product that mentions 'scooter' in
        # the name/static path or category to handle legacy values.
        if category.lower() in ('electric scooters', 'scooters', 'scooter'):
            qs = qs.filter(
                models.Q(category__icontains=category) |
                models.Q(category__icontains='scooter') |
                models.Q(static_image__icontains='scooter') |
                models.Q(name__icontains='scooter')
            )
        else:
            qs = qs.filter(category__icontains=category)

    # pagination
    paginator = Paginator(qs, 6)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)

    context = {
        'products': page_obj.object_list,
        'page_obj': page_obj,
        'query': query,
        **nav_context(request),
    }
    return render(request, 'myapp/products.html', context)


def product_detail(request, slug):
    ensure_products_exist()
    try:
        product = Product.objects.get(slug=slug)
    except Product.DoesNotExist:
        raise Http404('Product not found')
    context = {
        'product': product,
        **nav_context(request),
    }
    return render(request, 'myapp/product_detail.html', context)


def about(request):
    return render(request, 'myapp/about.html', {**nav_context(request)})


def contact(request):
    return render(request, 'myapp/contact.html', {**nav_context(request)})


def register(request):
    if request.user.is_authenticated:
        return redirect('myapp:home')

    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('myapp:home')

    return render(request, 'myapp/register.html', {
        'form': form,
        **nav_context(request),
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('myapp:home')

    form = AuthenticationForm(request, data=request.POST or None)
    next_url = request.POST.get('next') or request.GET.get('next') or reverse('myapp:home')
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect(next_url)

    return render(request, 'myapp/login.html', {
        'form': form,
        'next': next_url,
        **nav_context(request),
    })


def logout_view(request):
    logout(request)
    return redirect('myapp:home')


def parse_price(price):
    if not price:
        return 0
    digits = ''.join(ch for ch in price if ch.isdigit())
    return int(digits) if digits else 0


# Session-based cart
def cart_view(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(slug__in=cart.keys())
    items = []
    total_qty = 0
    total_price = 0
    for p in products:
        qty = cart.get(p.slug, 0)
        if qty <= 0:
            continue
        items.append({'product': p, 'qty': qty})
        total_qty += qty
        total_price += parse_price(p.price) * qty

    return render(request, 'myapp/cart.html', {
        **nav_context(request),
        'items': items,
        'total_qty': total_qty,
        'total_price': f"KSH {total_price:,}" if total_price else 'KSH 0',
    })


def cart_add(request, slug):
    try:
        Product.objects.get(slug=slug)
    except Product.DoesNotExist:
        raise Http404('Product not found')
    cart = request.session.get('cart', {})
    cart[slug] = cart.get(slug, 0) + 1
    request.session['cart'] = cart
    return redirect('myapp:cart')


def cart_decrease(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        if cart[slug] > 1:
            cart[slug] -= 1
        else:
            cart.pop(slug, None)
        request.session['cart'] = cart
    return redirect('myapp:cart')


def cart_remove(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        del cart[slug]
        request.session['cart'] = cart
    return redirect('myapp:cart')


def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('myapp:cart')

    products = Product.objects.filter(slug__in=cart.keys())
    items = []
    total_qty = 0
    total_price = 0
    for p in products:
        qty = cart.get(p.slug, 0)
        if qty <= 0:
            continue
        items.append({'product': p, 'qty': qty})
        total_qty += qty
        total_price += parse_price(p.price) * qty

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=form.cleaned_data['full_name'],
                email=form.cleaned_data['email'],
                payment_method=form.cleaned_data['payment_method'],
                notes=form.cleaned_data['notes'],
                total_price=total_price,
            )
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    quantity=item['qty'],
                    unit_price=parse_price(item['product'].price),
                    line_total=parse_price(item['product'].price) * item['qty'],
                )
            request.session['cart'] = {}
            return redirect('myapp:order_success', order_id=order.id)
    else:
        initial = {
            'full_name': request.user.get_full_name() if request.user.is_authenticated else '',
            'email': request.user.email if request.user.is_authenticated else '',
            'payment_method': 'card',
        }
        form = CheckoutForm(initial=initial)

    return render(request, 'myapp/checkout.html', {
        **nav_context(request),
        'items': items,
        'total_qty': total_qty,
        'total_price': f'KSH {total_price:,}' if total_price else 'KSH 0',
        'form': form,
    })


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'myapp/order_success.html', {
        **nav_context(request),
        'order': order,
    })
