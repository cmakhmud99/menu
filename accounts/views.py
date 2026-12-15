from django.utils.translation import gettext as _
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods

from .forms import StyledAuthenticationForm


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)
    if request.method == "POST":
        form = StyledAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, _("Welcome back!"))
            return _redirect_by_role(user)
    else:
        form = StyledAuthenticationForm(request)
    return render(request, "registration/login.html", {"form": form})


def logout_view(request):
    auth_logout(request)
    messages.info(request, _("You have been logged out."))
    return redirect("accounts:login")


def _redirect_by_role(user):
    if user.is_superuser:
        return redirect("dashboard:index")
    return redirect("owner:dashboard")
