from django.urls import path
from . import views

app_name = 'myapp'

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.products, name='products'),
    path('products/<slug:slug>/', views.product_detail, name='product_detail'),
    path('deals/', views.deals, name='deals'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/checkout/', views.checkout, name='checkout'),
    path('cart/success/<int:order_id>/', views.order_success, name='order_success'),
    path('cart/add/<slug:slug>/', views.cart_add, name='cart_add'),
    path('cart/decrease/<slug:slug>/', views.cart_decrease, name='cart_decrease'),
    path('cart/remove/<slug:slug>/', views.cart_remove, name='cart_remove'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', views.login_view, name='login'),
    path('accounts/logout/', views.logout_view, name='logout'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]
