from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Restaurant, Profile, Category, MenuItem,
    ContactMessage, FAQ, PricingInquiry, PricingPlan,
)


class CategoryInline(admin.TabularInline):
    model = Category
    extra = 0
    fields = ("name", "sort_order", "is_active")


class MenuItemInline(admin.TabularInline):
    model = MenuItem
    extra = 0
    fields = ("name", "category", "price", "is_available", "sort_order")


class ProfileInline(admin.TabularInline):
    model = Profile
    extra = 0
    fields = ("user", "phone", "is_active_owner")
    verbose_name = "Owner"


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "payment_status", "subscription_end", "owner_username", "logo_tag")
    list_filter = ("is_active", "payment_status")
    search_fields = ("name", "slug", "email", "address")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProfileInline, CategoryInline]
    date_hierarchy = "created_at"

    @admin.display(description="Owner")
    def owner_username(self, obj):
        profile = obj.profiles.select_related("user").first()
        return profile.user.username if profile else "-"

    @admin.display(description="Logo")
    def logo_tag(self, obj):
        if obj.logo:
            return format_html('<img src="{}" style="height:32px;border-radius:4px"/>', obj.logo.url)
        return "-"


@admin.register(PricingPlan)
class PricingPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "monthly_price", "yearly_price", "is_recommended", "is_active", "sort_order")
    list_display_links = ("name",)
    list_editable = ("is_recommended", "is_active", "sort_order")
    list_filter = ("is_active", "is_recommended")
    search_fields = ("name", "description")


@admin.register(PricingInquiry)
class PricingInquiryAdmin(admin.ModelAdmin):
    list_display = ("full_name", "restaurant_name", "plan", "billing", "plan_price", "status", "created_at")
    list_filter = ("status", "billing", "plan")
    search_fields = ("full_name", "restaurant_name", "email", "phone")
    readonly_fields = ("full_name", "restaurant_name", "phone", "email", "plan", "plan_price", "billing", "message", "created_at")
    date_hierarchy = "created_at"

    fields = ("status", "full_name", "restaurant_name", "phone", "email", "plan", "billing", "plan_price", "message", "created_at")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "restaurant_name", "email", "phone", "created_at")
    search_fields = ("full_name", "restaurant_name", "email", "phone", "message")
    readonly_fields = ("full_name", "restaurant_name", "email", "phone", "message", "created_at")
    date_hierarchy = "created_at"


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("question", "answer")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "restaurant", "is_active_owner", "created_at")
    list_filter = ("is_active_owner",)
    search_fields = ("user__username", "user__email", "restaurant__name")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "sort_order", "is_active")
    list_filter = ("is_active", "restaurant")
    search_fields = ("name", "restaurant__name")


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "category", "price", "is_available", "image_tag")
    list_filter = ("is_available", "restaurant", "category")
    search_fields = ("name", "description", "restaurant__name")
    list_select_related = ("restaurant", "category")

    @admin.display(description="Image")
    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:32px;border-radius:4px"/>', obj.image.url)
        return "-"
