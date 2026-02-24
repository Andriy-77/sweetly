from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.cache import cache_page
from .models import CustomUser, Category, Product, ProductImage, Favorite, Order, OrderItem
from .forms import CustomUserCreationForm, CustomUserChangeForm, OrderForm

@cache_page(60 * 15)
def index(request):
    popular_products = Product.objects.select_related('category').prefetch_related('images', 'favorites').filter(is_active=True)[:8]
    categories = Category.objects.all()
    context = {
        'popular_products': popular_products,
        'categories': categories,
    }
    return render(request, 'index.html', context)

def about(request):
    return render(request, 'about.html')

def delivery(request):
    return render(request, 'delivery.html')

@require_http_methods(["GET"])
def search_autocomplete(request):
    q = request.GET.get('q', '')
    if len(q) < 2:
        return JsonResponse({'results': []})

    products = Product.objects.filter(
        Q(name__icontains=q) | Q(category__name__icontains=q),
        is_active=True
    ).values('id', 'name', 'slug', 'category__slug').distinct()[:10]

    results = [
        {
            'id': p['id'],
            'name': p['name'],
            'slug': p['slug'],
            'category_slug': p['category__slug'],
        }
        for p in products
    ]
    return JsonResponse({'results': results})

def page_not_found(request, exception):
    return render(request, '404.html', status=404)

def category_list(request):
    categories = Category.objects.all()
    return render(request, 'catalog/categories.html', {'categories': categories})

def product_list(request, category_slug=None):
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=category, is_active=True)
    else:
        category = None
        products = Product.objects.filter(is_active=True)

    sort = request.GET.get('sort', '')
    search = request.GET.get('search', '')

    if search:
        products = products.filter(name__icontains=search)

    if sort == 'name':
        products = products.order_by('name')
    elif sort == '-name':
        products = products.order_by('-name')
    elif sort == 'price':
        products = products.order_by('price')
    elif sort == '-price':
        products = products.order_by('-price')
    else:
        products = products.order_by('-created_at')

    products = products.select_related('category').prefetch_related('images', 'favorites')

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'category': category,
        'sort': sort,
        'search': search,
    }
    return render(request, 'catalog/product_list.html', context)

def product_detail(request, category_slug, product_slug):
    product = get_object_or_404(
        Product,
        slug=product_slug,
        category__slug=category_slug,
        is_active=True
    )
    product = Product.objects.select_related('category').prefetch_related('images', 'favorites').get(id=product.id)

    similar_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product.id).select_related('category').prefetch_related('images', 'favorites')[:4]

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, product=product).exists()

    recently_viewed = request.session.get('recently_viewed', [])
    if product.id not in recently_viewed:
        recently_viewed.insert(0, product.id)
        recently_viewed = recently_viewed[:5]
        request.session['recently_viewed'] = recently_viewed

    context = {
        'product': product,
        'similar_products': similar_products,
        'is_favorite': is_favorite,
    }
    return render(request, 'catalog/product_detail.html', context)

@login_required(login_url='login')
@require_http_methods(["POST"])
def toggle_favorite(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, product=product)

    if not created:
        favorite.delete()
        is_favorite = False
    else:
        is_favorite = True

    return JsonResponse({'is_favorite': is_favorite})

@require_http_methods(["POST"])
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1:
        quantity = 1
    if quantity > product.quantity:
        quantity = product.quantity

    cart = request.session.get('cart', {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        cart[product_id_str]['quantity'] += quantity
    else:
        cart[product_id_str] = {'quantity': quantity}

    request.session['cart'] = cart
    messages.success(request, f'{product.name} додано в кошик')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': sum(item['quantity'] for item in cart.values())})

    return redirect(request.META.get('HTTP_REFERER', 'index'))

@require_http_methods(["POST"])
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        del cart[product_id_str]
        request.session['cart'] = cart
        messages.info(request, 'Товар видалено з кошика')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': sum(item['quantity'] for item in cart.values())})

    return redirect('cart')

@require_http_methods(["POST"])
def update_quantity(request, product_id):
    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1:
        return remove_from_cart(request, product_id)

    product = get_object_or_404(Product, id=product_id)
    if quantity > product.quantity:
        quantity = product.quantity

    cart = request.session.get('cart', {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        cart[product_id_str]['quantity'] = quantity
        request.session['cart'] = cart

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        subtotal = float(product.price) * quantity
        return JsonResponse({
            'success': True,
            'subtotal': subtotal,
            'cart_count': sum(item['quantity'] for item in cart.values())
        })

    return redirect('cart')

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0

    for product_id, data in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            quantity = data.get('quantity', 0)
            price = float(product.price)
            subtotal = price * quantity

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })
            total_price += subtotal
        except Product.DoesNotExist:
            pass

    return render(request, 'catalog/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
    })

@require_http_methods(["POST"])
def clear_cart(request):
    request.session['cart'] = {}
    messages.info(request, 'Кошик очищено')
    return redirect('cart')

@login_required(login_url='login')
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('index')

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()

            total_price = 0
            for product_id, data in cart.items():
                try:
                    product = Product.objects.get(id=product_id)
                    quantity = data.get('quantity', 0)
                    price = product.price
                    subtotal = float(price) * quantity

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price=price
                    )
                    total_price += subtotal
                    product.quantity -= quantity
                    product.save()
                except Product.DoesNotExist:
                    pass

            order.total_price = total_price
            order.save()

            request.session['cart'] = {}
            messages.success(request, 'Замовлення створено успішно!')
            return redirect('order_detail', order_id=order.id)
    else:
        initial = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
            'phone': request.user.phone,
            'address': request.user.address,
            'city': request.user.city,
            'postal_code': request.user.postal_code,
        }
        form = OrderForm(initial=initial)

    cart_items = []
    total_price = 0
    for product_id, data in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            quantity = data.get('quantity', 0)
            price = float(product.price)
            subtotal = price * quantity
            cart_items.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})
            total_price += subtotal
        except Product.DoesNotExist:
            pass

    return render(request, 'catalog/checkout.html', {
        'form': form,
        'cart_items': cart_items,
        'total_price': total_price,
    })

@login_required(login_url='login')
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'catalog/order_detail.html', {'order': order})

def register(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Реєстрація успішна!')
            return redirect('index')
    else:
        form = CustomUserCreationForm()

    return render(request, 'auth/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, 'Ви увійшли в систему!')
            return redirect(request.GET.get('next', 'index'))
        else:
            messages.error(request, 'Неправильне ім\'я користувача або пароль.')

    return render(request, 'auth/login.html')

@login_required(login_url='login')
def logout_view(request):
    logout(request)
    messages.success(request, 'Ви вийшли з системи.')
    return redirect('index')

@login_required(login_url='login')
def profile(request):
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профіль оновлено!')
            return redirect('profile')
    else:
        form = CustomUserChangeForm(instance=request.user)

    return render(request, 'auth/profile.html', {'form': form})

@login_required(login_url='login')
def favorites_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('product')
    return render(request, 'auth/favorites.html', {'favorites': favorites})

@login_required(login_url='login')
def orders_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product').order_by('-created_at')
    return render(request, 'auth/orders.html', {'orders': orders})
