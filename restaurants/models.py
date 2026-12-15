from django.db import models
from django.contrib.auth.models import User
from django.db.models import Q
from django.utils import text


class LocalizedModelMixin:
    """Return a translated field for `lang` with fallback to the base field."""

    def localized(self, field, lang):
        suffix = {"az": "az", "ru": "ru"}.get(lang)
        if suffix:
            value = getattr(self, f"{field}_{suffix}", "") or ""
            if value.strip():
                return value
        return getattr(self, field) or ""


class PricingPlan(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.CharField(max_length=300, blank=True)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    yearly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    features = models.TextField(blank=True, help_text="One feature per line.")
    limits = models.CharField(max_length=300, blank=True, help_text="Usage limitations, e.g. 'Up to 50 products'.")
    is_recommended = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "monthly_price"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = text.slugify(self.name)[:140] or "plan"
        super().save(*args, **kwargs)

    @property
    def feature_list(self):
        return [f.strip() for f in self.features.splitlines() if f.strip()]


class PricingInquiry(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("negotiating", "Negotiating"),
        ("completed", "Completed"),
        ("rejected", "Rejected"),
    ]
    BILLING_CHOICES = [("monthly", "Monthly"), ("yearly", "Yearly")]

    full_name = models.CharField(max_length=200)
    restaurant_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=40)
    email = models.EmailField()
    plan = models.ForeignKey(PricingPlan, on_delete=models.PROTECT, related_name="inquiries")
    plan_price = models.DecimalField(max_digits=10, decimal_places=2)
    billing = models.CharField(max_length=10, choices=BILLING_CHOICES, default="monthly")
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.restaurant_name} — {self.plan.name} ({self.billing})"


class ContactMessage(models.Model):
    full_name = models.CharField(max_length=200)
    restaurant_name = models.CharField(max_length=200, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} — {self.restaurant_name or self.email}"


class FAQ(models.Model):
    question = models.CharField(max_length=300)
    answer = models.TextField()
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class Restaurant(LocalizedModelMixin, models.Model):
    PAYMENT_CHOICES = [
        ("unpaid", "Unpaid"),
        ("paid", "Paid"),
        ("expired", "Expired"),
        ("cancelled", "Cancelled"),
    ]

    name = models.CharField(max_length=200)
    name_az = models.CharField(max_length=200, blank=True)
    name_ru = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    logo = models.ImageField(upload_to="restaurant_logos/", blank=True, null=True)
    description = models.TextField(blank=True)
    description_az = models.TextField(blank=True)
    description_ru = models.TextField(blank=True)
    address = models.CharField(max_length=300, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    opening_hours = models.CharField(max_length=300, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    instagram_url = models.URLField(max_length=300, blank=True)
    facebook_url = models.URLField(max_length=300, blank=True)
    whatsapp_number = models.CharField(max_length=40, blank=True)
    is_active = models.BooleanField(default=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default="unpaid")
    subscription_start = models.DateField(blank=True, null=True)
    subscription_end = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base = text.slugify(self.name)[:200] or "restaurant"
        slug = base
        counter = 2
        while Restaurant.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base}-{counter}"
            counter += 1
        return slug

    @property
    def owner_profile(self):
        return getattr(self, "profiles", None) and self.profiles.first()

    @classmethod
    def apply_subscription_expiry(cls, today=None):
        """Flip paid subscriptions past their end date to 'expired'.

        Never deletes data: subscription dates and payment history stay intact.
        """
        from django.utils import timezone

        today = today or timezone.now().date()
        return cls.objects.filter(
            payment_status="paid",
            subscription_end__lt=today,
        ).update(payment_status="expired")

    @property
    def owner(self):
        profile = self.profiles.select_related("user").first()
        return profile.user if profile else None


class Profile(models.Model):
    """Links a user account to exactly one restaurant."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="profiles")
    phone = models.CharField(max_length=40, blank=True)
    is_active_owner = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.restaurant.name}"


class Category(LocalizedModelMixin, models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField(max_length=120)
    name_az = models.CharField(max_length=120, blank=True)
    name_ru = models.CharField(max_length=120, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["restaurant", "name"],
                condition=Q(is_active=True),
                name="unique_active_category_name_per_restaurant",
            )
        ]

    def __str__(self):
        return f"{self.restaurant.name} / {self.name}"


class MenuItem(LocalizedModelMixin, models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="menu_items")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, related_name="items", blank=True, null=True)
    name = models.CharField(max_length=200)
    name_az = models.CharField(max_length=200, blank=True)
    name_ru = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    description_az = models.TextField(blank=True)
    description_ru = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="product_images/", blank=True, null=True)
    is_available = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category__sort_order", "sort_order", "name"]

    def __str__(self):
        return f"{self.restaurant.name} / {self.name}"

    def save(self, *args, **kwargs):
        # Enforce data isolation invariant: product and its category share the restaurant.
        if self.category and self.category.restaurant_id != self.restaurant_id:
            raise ValueError("MenuItem category must belong to the same restaurant.")
        super().save(*args, **kwargs)
