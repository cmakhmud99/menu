from django.urls import path

from . import views

app_name = "menus"

urlpatterns = [
    path("menu/<slug:slug>/", views.public_menu, name="public_menu"),
]
