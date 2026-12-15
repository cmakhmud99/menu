
from django import forms
from django.contrib.auth.models import User

from .models import Restaurant, Profile, Category, MenuItem


MAX_UPLOAD_MB = 2


def _validate_image_size(image, field_label="Image"):
    if image and hasattr(image, "size") and image.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise forms.ValidationError(
            f"{field_label} is too large. Please choose a file under {MAX_UPLOAD_MB} MB."
        )
    return image


class RestaurantForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = [
            "name", "name_az", "name_ru", "slug", "logo", "description",
            "description_az", "description_ru", "address",
            "phone", "email", "is_active", "payment_status",
            "subscription_start", "subscription_end"
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "description_az": forms.Textarea(attrs={"rows": 2}),
            "description_ru": forms.Textarea(attrs={"rows": 2}),
            "address": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (
                css + " w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            )

    def clean_logo(self):
        return _validate_image_size(self.cleaned_data.get("logo"), "Logo")


class RestaurantOwnerForm(forms.ModelForm):
    """Owner-facing form: cannot change activation or payment fields."""

    class Meta:
        model = Restaurant
        fields = [
            "name", "name_az", "name_ru", "slug", "logo", "description",
            "description_az", "description_ru",
            "address", "phone", "email"
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "description_az": forms.Textarea(attrs={"rows": 2}),
            "description_ru": forms.Textarea(attrs={"rows": 2}),
            "address": forms.Textarea(attrs={"rows": 2}),
        }

    def clean_logo(self):
        return _validate_image_size(self.cleaned_data.get("logo"), "Logo")


class OwnerForm(forms.ModelForm):
    """Create/edit a restaurant owner."""

    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField(required=False)
    phone = forms.CharField(max_length=40, required=False)

    is_active_owner = forms.BooleanField(
        required=False,
        initial=True
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        required=False,
        help_text="Leave blank when editing to keep the current password."
    )

    class Meta:
        model = Profile
        fields = ["restaurant"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            user = self.instance.user

            self.fields["username"].initial = user.username
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
            self.fields["email"].initial = user.email
            self.fields["phone"].initial = self.instance.phone
            self.fields["is_active_owner"].initial = (
                self.instance.is_active_owner
            )

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "")
            field.widget.attrs["class"] += (
                " w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            )

    def clean_username(self):
        username = self.cleaned_data["username"]

        qs = User.objects.filter(username=username)

        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.user_id)

        if qs.exists():
            raise forms.ValidationError(
                "A user with this username already exists."
            )

        return username

    def save(self, commit=True):
        profile = super().save(commit=False)

        # Editing: retrieve existing user.
        # Creating: create a new user.
        if profile.pk:
            user = profile.user
        else:
            user = User()

        user.username = self.cleaned_data["username"]
        user.first_name = self.cleaned_data.get("first_name", "")
        user.last_name = self.cleaned_data.get("last_name", "")
        user.email = self.cleaned_data.get("email", "")

        user.is_staff = False
        user.is_superuser = False

        password = self.cleaned_data.get("password")

        if password:
            user.set_password(password)
        elif not user.pk:
            user.set_unusable_password()

        # Save user before assigning it to Profile.
        user.save()

        profile.user = user
        profile.phone = self.cleaned_data.get("phone", "")
        profile.is_active_owner = self.cleaned_data.get(
            "is_active_owner", True
        )

        if commit:
            profile.save()

        return profile


class OwnerFormWithUsername(OwnerForm):
    """Compatibility alias for existing views using this form name."""
    pass


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "name_az", "name_ru", "is_active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "")
            field.widget.attrs["class"] += (
                " rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            )


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = [
            "name", "name_az", "name_ru", "description",
            "description_az", "description_ru", "price",
            "category", "image", "is_available"
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "description_az": forms.Textarea(attrs={"rows": 2}),
            "description_ru": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        self.restaurant = kwargs.pop("restaurant", None)

        super().__init__(*args, **kwargs)

        if self.restaurant:
            self.fields["category"].queryset = Category.objects.filter(
                restaurant=self.restaurant
            )

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "")
            field.widget.attrs["class"] += (
                " rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            )

    def clean_category(self):
        category = self.cleaned_data.get("category")

        if (
            category
            and self.restaurant
            and category.restaurant_id != self.restaurant.id
        ):
            raise forms.ValidationError(
                "This category does not belong to your restaurant."
            )

        return category

    def clean_image(self):
        return _validate_image_size(
            self.cleaned_data.get("image"),
            "Product image"
        )
