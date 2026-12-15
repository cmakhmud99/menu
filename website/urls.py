from django.urls import path

from . import views

app_name = "site"

urlpatterns = [
    path("set-language/", views.set_language, name="set_language"),
    path("pricing/", views.pricing, name="pricing"),
    path("pricing/<slug:slug>/request/", views.request_plan, name="request_plan"),
    path("pricing/<slug:slug>/requested/", views.request_plan_success, name="request_plan_success"),
    path("demo/", views.demo, name="demo"),
    path("contact/", views.contact, name="contact"),
    path("contact/sent/", views.contact_success, name="contact_success"),
    path("", views.home, name="home"),
]
