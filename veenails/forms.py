from django import forms
from django.utils import timezone

from .models import Appointment, ContactMessage, Service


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
        self.fields["preferred_date"].widget.attrs["min"] = timezone.localdate().isoformat()
        self.fields["service"].empty_label = None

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
