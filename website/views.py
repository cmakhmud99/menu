from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import (
    check_for_language,
    activate as activate_language,
)
from django.utils.translation import gettext as _

from restaurants.models import ContactMessage, FAQ, PricingInquiry, PricingPlan

from .forms import ContactMessageForm, PricingInquiryForm


def set_language(request):
    if request.method != "POST":
        return redirect("site:home")
    lang = request.POST.get("language", "")
    next_url = request.POST.get("next") or "/"
    from django.conf import settings as dj_settings
    supported = dict(dj_settings.LANGUAGES)
    if lang in supported and check_for_language(lang):
        activate_language(lang)
        response = redirect(next_url)
        response.set_cookie(dj_settings.LANGUAGE_COOKIE_NAME, lang)
        return response
    return redirect(next_url)

COMPANY_CONTACT = {
    "email": "hello@qrmenu.example",
    "phone": "+1 (555) 000-1122",
    "address": "88 Market Street, Suite 400",
}


def home(request):
    ctx = {
        "plans": PricingPlan.objects.filter(is_active=True),
        "faqs": FAQ.objects.filter(is_active=True),
        "demo_restaurant_slug": "demo-bistro",
    }
    return render(request, "site/home.html", ctx)


def pricing(request):
    return render(request, "site/pricing.html", {
        "plans": PricingPlan.objects.filter(is_active=True),
    })


def request_plan(request, slug):
    plan = get_object_or_404(PricingPlan, slug=slug, is_active=True)
    initial = {
        "billing": request.GET.get("billing", "monthly"),
    }
    form = PricingInquiryForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        inquiry = form.save(commit=False)
        inquiry.plan = plan
        # Price is captured at inquiry time; never creates a subscription.
        if inquiry.billing == "yearly":
            inquiry.plan_price = plan.yearly_price
        else:
            inquiry.plan_price = plan.monthly_price
        inquiry.save()
        messages.success(request, _("Thank you for your interest! Our team will contact you shortly."))
        return redirect("site:request_plan_success", slug=plan.slug)
    return render(request, "site/request_plan.html", {"form": form, "plan": plan})


def request_plan_success(request, slug):
    plan = get_object_or_404(PricingPlan, slug=slug, is_active=True)
    return render(request, "site/request_plan_success.html", {"plan": plan})


def demo(request):
    return render(request, "site/demo.html")


def contact(request):
    form = ContactMessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Thank you for your interest! Our team will contact you shortly."))
        return redirect("site:contact_success")
    return render(request, "site/contact.html", {"form": form, "company": COMPANY_CONTACT})


def contact_success(request):
    return render(request, "site/contact_success.html", {"company": COMPANY_CONTACT})
