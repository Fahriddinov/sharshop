from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path("login/", views.login_page, name="login"),
    path("register/", views.register_page, name="register"),
    path("logout/", views.logout_page, name="logout"),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:pk>/", views.add_cart, name="add_cart"),
    path("favorites/", views.favorites, name="favorites"),
    path("favorites/add/<int:pk>/", views.add_favorite, name="add_favorite"),
    path("profile/", views.profile, name="profile"),
    path("search/", views.search, name="search"),
    path("buy/", views.buy, name="buy"),
    path("buy/<int:pk>/", views.buy_now, name="buy_now"),
    path("buy/<int:pk>/", views.buy_now, name="buy_now"),
    path("cart/remove/<int:pk>/", views.remove_cart, name="remove_cart"),
    path("favorites/remove/<int:pk>/", views.remove_favorite, name="remove_favorite"),
    path("cart/increase/<int:pk>/", views.increase_cart, name="increase_cart"),
    path("cart/decrease/<int:pk>/", views.decrease_cart, name="decrease_cart"),
]