from django.shortcuts import render, get_object_or_404
from django.http import Http404

from restaurants.models import Restaurant, Category, MenuItem


def _menu_context(request, restaurant, categories, items, active_category=""):
    lang = getattr(request, "LANGUAGE_CODE", "en")[:2]
    visible_categories = [c for c in categories if c.items.count() > 0]
    ctx = {
        "restaurant": restaurant,
        "lang": lang,
        "categories": visible_categories,
        "items": items,
        "active_category": active_category,
        # Localized restaurant fields with sensible fallback
        "r_name": restaurant.localized("name", lang),
        "r_desc": restaurant.localized("description", lang),
    }
    if restaurant.latitude and restaurant.longitude:
        ctx["maps_url"] = (
            "https://www.google.com/maps/search/?api=1&query="
            f"{restaurant.latitude},{restaurant.longitude}"
        )
    elif restaurant.address:
        from urllib.parse import quote
        ctx["maps_url"] = "https://www.google.com/maps/search/?api=1&query=" + quote(restaurant.address)
    return ctx


def public_menu(request, slug):
    Restaurant.apply_subscription_expiry()
    restaurant = get_object_or_404(
        Restaurant.objects.select_related(),
        slug=slug,
        is_active=True,
    )
    if restaurant.payment_status in ("cancelled",) and not restaurant.is_active:
        raise Http404

    categories = (
        Category.objects.filter(restaurant=restaurant, is_active=True)
        .prefetch_related("items")
    )
    items = (
        MenuItem.objects.filter(
            restaurant=restaurant,
            is_available=True,
            category__is_active=True,
        )
        .select_related("category")
    )

    active_category = request.GET.get("category") or ""
    if active_category.isdigit():
        items = items.filter(category_id=int(active_category))

    ctx = _menu_context(request, restaurant, categories, items, active_category)

    # Localized category/item display values used by the template
    lang = ctx["lang"]
    for category in ctx["categories"]:
        category.display_name = category.localized("name", lang)
        # Template renders category.items.all (prefetched instances), which are
        # separate objects from `items` — set localized fields on both.
        for item in category.items.all():
            item.display_name = item.localized("name", lang)
            item.display_description = item.localized("description", lang)
    for item in items:
        item.display_name = item.localized("name", lang)
        item.display_description = item.localized("description", lang)

    return render(request, "public/menu.html", ctx)
