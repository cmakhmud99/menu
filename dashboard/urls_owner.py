from django.urls import path

from . import owner_views

app_name = "owner"

urlpatterns = [
    path("owner/dashboard/", owner_views.owner_dashboard, name="dashboard"),
    path("owner/restaurant/", owner_views.owner_restaurant_settings, name="settings"),
    path("owner/categories/", owner_views.category_list, name="category_list"),
    path("owner/categories/create/", owner_views.category_create, name="category_create"),
    path("owner/categories/<int:pk>/edit/", owner_views.category_edit, name="category_edit"),
    path("owner/categories/<int:pk>/toggle/", owner_views.category_toggle, name="category_toggle"),
    path("owner/categories/<int:pk>/move/<str:direction>/", owner_views.category_move, name="category_move"),
    path("owner/categories/<int:pk>/delete/", owner_views.category_delete, name="category_delete"),
    path("owner/products/", owner_views.item_list, name="item_list"),
    path("owner/products/create/", owner_views.item_create, name="item_create"),
    path("owner/products/<int:pk>/edit/", owner_views.item_edit, name="item_edit"),
    path("owner/products/<int:pk>/toggle/", owner_views.item_toggle_availability, name="item_toggle"),
    path("owner/products/<int:pk>/move/<str:direction>/", owner_views.item_move, name="item_move"),
    path("owner/products/<int:pk>/delete/", owner_views.item_delete, name="item_delete"),
    path("owner/qr-code/", owner_views.owner_qr, name="qr"),
    path("owner/qr-code/download/", owner_views.owner_qr_download, name="qr_download"),
]
