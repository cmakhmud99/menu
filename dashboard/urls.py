from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("dashboard/", views.dashboard_home, name="index"),
    path("restaurants/", views.restaurant_list, name="restaurant_list"),
    path("restaurants/create/", views.restaurant_create, name="restaurant_create"),
    path("restaurants/<int:pk>/", views.restaurant_detail, name="restaurant_detail"),
    path("restaurants/<int:pk>/edit/", views.restaurant_edit, name="restaurant_edit"),
    path("restaurants/<int:pk>/toggle-active/", views.restaurant_toggle_active, name="restaurant_toggle_active"),
    path("restaurants/<int:pk>/payment/", views.restaurant_update_payment, name="restaurant_update_payment"),
    path("restaurants/<int:pk>/delete/", views.restaurant_delete, name="restaurant_delete"),
    path("owners/", views.owner_list, name="owner_list"),
    path("owners/create/", views.owner_create, name="owner_create"),
    path("owners/<int:pk>/edit/", views.owner_edit, name="owner_edit"),
    path("owners/<int:pk>/toggle-active/", views.owner_toggle_active, name="owner_toggle_active"),
    path("owners/<int:pk>/reset-password/", views.owner_reset_password, name="owner_reset_password"),
]
