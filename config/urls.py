from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from sweetly import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('delivery/', views.delivery, name='delivery'),
    path('api/search/', views.search_autocomplete, name='search_autocomplete'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('favorites/', views.favorites_list, name='favorites'),
    path('orders/', views.orders_list, name='orders'),
    path('cart/', views.view_cart, name='cart'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update-quantity/<int:product_id>/', views.update_quantity, name='update_quantity'),
    path('product/<int:product_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('catalog/', views.product_list, name='product_list'),
    path('catalog/categories/', views.category_list, name='categories'),
    path('catalog/<slug:category_slug>/', views.product_list, name='category_products'),
    path('catalog/<slug:category_slug>/<slug:product_slug>/', views.product_detail, name='product_detail'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

handler404 = 'sweetly.views.page_not_found'
