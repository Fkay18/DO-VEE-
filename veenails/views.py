from django.contrib import messages
from django.db.models import Prefetch
from django.shortcuts import redirect, render
from django.utils.text import slugify

from .forms import AppointmentForm, ContactForm
from .models import BusinessSettings, Category, Gallery, Review, Service


def _business():
    return BusinessSettings.objects.first()


def home(request):
    appointment_form = AppointmentForm()
    selected_service_id = request.GET.get("service", "")
    if (
        request.method == "GET"
        and selected_service_id.isdecimal()
        and appointment_form.fields["service"].queryset.filter(
            pk=selected_service_id
        ).exists()
    ):
        appointment_form.initial["service"] = int(selected_service_id)

    if request.method == "POST":
        if request.POST.get("form_type") == "appointment":
            appointment_form = AppointmentForm(request.POST)
            if appointment_form.is_valid():
                appointment_form.save()
                messages.success(
                    request,
                    "Your appointment request is in. We’ll be in touch to confirm.",
                )
                return redirect("home")

    context = {
        "business": _business(),
        "gallery_items": Gallery.objects.filter(is_active=True),
        "reviews": Review.objects.filter(is_approved=True)[:3],
        "appointment_form": appointment_form,
    }
    return render(request, "veenails/home.html", context)


def prices(request):
    categories = Category.objects.filter(
        is_active=True,
        services__is_active=True,
    ).distinct().prefetch_related(
        Prefetch(
            "services",
            queryset=Service.objects.filter(is_active=True).order_by(
                "display_order", "name"
            ),
        )
    )
    price_categories = [
        {
            "category": category,
            "anchor": slugify(category.name),
            "services": category.services.all(),
        }
        for category in categories
    ]

    return render(
        request,
        "veenails/prices.html",
        {
            "business": _business(),
            "price_categories": price_categories,
        },
    )


def about(request):
    return render(request, "veenails/about.html", {"business": _business()})


def gallery(request):
    context = {
        "business": _business(),
        "gallery_items": Gallery.objects.filter(is_active=True),
    }
    return render(request, "veenails/gallery.html", context)


def contact(request):
    contact_form = ContactForm(
        data=request.POST if request.method == "POST" else None
    )
    if request.method == "POST" and contact_form.is_valid():
        contact_form.save()
        messages.success(
            request, "Thanks for reaching out. We’ll get back to you soon."
        )
        return redirect("contact")

    return render(
        request,
        "veenails/contact.html",
        {"business": _business(), "contact_form": contact_form},
    )
