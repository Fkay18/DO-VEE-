from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordResetForm, UserCreationForm
from django.utils import timezone

from .models import (
    Appointment,
    BusinessSettings,
    Category,
    ContactMessage,
    Gallery,
    Review,
    Service,
)


# Public booking form controls
class ServiceSelect(forms.Select):
    def create_option(
        self, name, value, label, selected, index, subindex=None, attrs=None
    ):
        option = super().create_option(
            name,
            value,
            label,
            selected,
            index,
            subindex=subindex,
            attrs=attrs,
        )
        if value == "":
            # Keep the prompt visible without allowing it as a valid service.
            option["attrs"].update({"disabled": True, "hidden": True})
        return option


# Public-facing forms
class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = [
            "service",
            "customer_name",
            "location",
            "address",
            "email",
            "phone",
            "preferred_date",
            "preferred_time",
            "message",
        ]
        widgets = {
            "service": ServiceSelect(
                attrs={"aria-label": "Choose your nail care or treatment"}
            ),
            "location": forms.Select(
                attrs={"data-appointment-location": ""}
            ),
            "address": forms.TextInput(
                attrs={
                    "placeholder": "Enter the address for home service"
                }
            ),
            "preferred_date": forms.DateInput(attrs={"type": "date"}),
            "preferred_time": forms.TimeInput(attrs={"type": "time"}),
            "message": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(
            is_active=True, category__is_active=True
        ).select_related("category")
        self.fields["service"].empty_label = (
            "Choose your nail care or treatment"
        )
        self.fields["preferred_date"].widget.attrs["min"] = (
            timezone.localdate().isoformat()
        )

    def clean(self):
        cleaned_data = super().clean()
        address = cleaned_data.get("address", "").strip()
        is_home_service = (
            cleaned_data.get("location") == Appointment.Location.HOME
        )
        if is_home_service and not address:
            self.add_error(
                "address",
                "Please enter the address for your home service appointment.",
            )
        elif is_home_service:
            cleaned_data["address"] = address
        else:
            cleaned_data["address"] = ""
        return cleaned_data

    def clean_preferred_date(self):
        preferred_date = self.cleaned_data["preferred_date"]
        if preferred_date < timezone.localdate():
            raise forms.ValidationError("Please choose a date in the future.")
        return preferred_date


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


# Shared dashboard form styling and model forms
class DashboardModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget_class = (
                "form-check-input"
                if getattr(field.widget, "input_type", "") == "checkbox"
                else "form-select"
                if isinstance(field.widget, forms.Select)
                else "form-control"
            )
            existing_classes = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (
                f"{existing_classes} {widget_class}".strip()
            )


class CategoryForm(DashboardModelForm):
    class Meta:
        model = Category
        fields = [
            "name",
            "description",
            "image",
            "display_order",
            "is_active",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class ServiceForm(DashboardModelForm):
    class Meta:
        model = Service
        fields = [
            "category",
            "name",
            "description",
            "duration_minutes",
            "price",
            "display_order",
            "image_url",
            "is_featured",
            "is_active",
        ]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "price": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "duration_minutes": forms.NumberInput(attrs={"min": "1"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["category"].queryset = Category.objects.filter(
            is_active=True
        )


class AppointmentAdminForm(DashboardModelForm):
    class Meta:
        model = Appointment
        fields = [
            "service",
            "location",
            "address",
            "customer_name",
            "email",
            "phone",
            "preferred_date",
            "preferred_time",
            "message",
            "status",
        ]
        widgets = {
            "preferred_date": forms.DateInput(attrs={"type": "date"}),
            "preferred_time": forms.TimeInput(attrs={"type": "time"}),
            "message": forms.Textarea(attrs={"rows": 4}),
        }


class GalleryForm(DashboardModelForm):
    class Meta:
        model = Gallery
        fields = [
            "title",
            "image",
            "image_url",
            "category",
            "alt_text",
            "display_order",
            "is_active",
        ]


class ReviewForm(DashboardModelForm):
    class Meta:
        model = Review
        fields = ["customer_name", "rating", "message", "is_approved"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class ContactMessageAdminForm(DashboardModelForm):
    class Meta:
        model = ContactMessage
        fields = [
            "name",
            "email",
            "phone",
            "subject",
            "message",
            "is_read",
        ]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class BusinessSettingsForm(DashboardModelForm):
    class Meta:
        model = BusinessSettings
        fields = [
            "business_name",
            "tagline",
            "about",
            "currency_symbol",
            "phone",
            "email",
            "address",
            "opening_hours",
            "instagram_url",
            "tiktok_url",
            "facebook_url",
            "whatsapp_url",
            "hero_image_url",
            "booking_note",
        ]
        widgets = {
            "about": forms.Textarea(attrs={"rows": 5}),
            "opening_hours": forms.Textarea(attrs={"rows": 4}),
            "booking_note": forms.Textarea(attrs={"rows": 3}),
        }


# Invitation-only staff signup and password recovery
class StaffInvitationForm(forms.Form):
    email = forms.EmailField(
        help_text="The invitation link will only work for this email address."
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update(
            {"class": "form-control", "autocomplete": "email"}
        )

    def clean_email(self):
        email = self.cleaned_data["email"]
        if get_user_model()._default_manager.filter(
            email__iexact=email
        ).exists():
            raise forms.ValidationError(
                "A user with this email address already exists."
            )
        return email


class StaffSignupForm(UserCreationForm):
    email = forms.EmailField(disabled=True)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")

    def __init__(self, *args, invitation_email, **kwargs):
        self.invitation_email = invitation_email
        super().__init__(*args, **kwargs)
        self.fields["email"].initial = invitation_email
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        if get_user_model()._default_manager.filter(
            email__iexact=self.invitation_email
        ).exists():
            raise forms.ValidationError(
                "This invitation email already has an account."
            )
        return self.invitation_email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.invitation_email
        user.is_staff = True
        if commit:
            user.save()
        return user


class StaffPasswordResetForm(PasswordResetForm):
    def get_users(self, email):
        return (
            user
            for user in super().get_users(email)
            if user.is_staff
        )