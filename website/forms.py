from django import forms

from restaurants.models import ContactMessage, PricingInquiry, PricingPlan


def _style(field):
    field.widget.attrs.setdefault("class", "")
    field.widget.attrs["class"] += (
        " w-full rounded-xl border border-stone-300 bg-white px-4 py-3 text-sm text-stone-900 "
        "placeholder-stone-400 focus:border-amber-500 focus:outline-none focus:ring-2 focus:ring-amber-100"
    )
    return field


class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["full_name", "restaurant_name", "email", "phone", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            _style(f)
        self.fields["full_name"].widget.attrs["placeholder"] = "Jane Doe"
        self.fields["restaurant_name"].widget.attrs["placeholder"] = "Bistro Novara"
        self.fields["email"].widget.attrs["placeholder"] = "you@restaurant.com"
        self.fields["phone"].widget.attrs["placeholder"] = "+1 555 0100"


class PricingInquiryForm(forms.ModelForm):
    class Meta:
        model = PricingInquiry
        fields = ["full_name", "restaurant_name", "phone", "email", "billing", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            _style(f)
        self.fields["full_name"].widget.attrs["placeholder"] = "Jane Doe"
        self.fields["restaurant_name"].widget.attrs["placeholder"] = "Bistro Novara"
        self.fields["phone"].widget.attrs["placeholder"] = "+1 555 0100"
        self.fields["email"].widget.attrs["placeholder"] = "you@restaurant.com"
