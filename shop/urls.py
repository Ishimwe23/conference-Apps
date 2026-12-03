from django.urls import path

from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.home, name='home'),
    path('collection/', views.collection, name='collection'),
    path('collection/<slug:slug>/', views.collection, name='collection_category'),
    path('objects/<slug:slug>/', views.product_detail, name='product_detail'),
    path('bag/add/', views.add_to_bag, name='add_to_bag'),
    path('bag/update/', views.update_bag, name='update_bag'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/<str:number>/', views.order_confirmation, name='order_confirmation'),
]
