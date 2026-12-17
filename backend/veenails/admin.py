from django.contrib import admin

from .models import (
    Appointment,
    BusinessSettings,
    Category,
    ContactMessage,
    Gallery,
    Review,
    Service,
)


# Django admin registrations for business models
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "image", "display_order", "is_active")
    list_editable = ("display_order", "is_active")
    search_fields = ("name",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "duration_minutes",
        "display_order",
        "is_featured",
        "is_active",
    )
    list_filter = ("category", "is_featured", "is_active")
    list_editable = ("display_order", "is_featured", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "service",
        "location",
        "preferred_date",
        "preferred_time",
        "status",
    )
    list_filter = ("status", "location", "preferred_date")
    list_editable = ("status",)
    search_fields = ("customer_name", "email", "phone")
    date_hierarchy = "preferred_date"


@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "image", "display_order", "is_active")
    list_filter = ("category", "is_active")
    list_editable = ("category", "display_order", "is_active")
    search_fields = ("title",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "rating", "is_approved", "created_at")
    list_filter = ("rating", "is_approved")
    list_editable = ("is_approved",)
    search_fields = ("customer_name", "message")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "subject", "email", "is_read", "created_at")
    list_filter = ("is_read", "created_at")
    list_editable = ("is_read",)
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("created_at",)


@admin.register(BusinessSettings)
class BusinessSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Brand", {"fields": ("business_name", "tagline", "about", "hero_image_url")}),
        (
            "Contact and socials",
            {
                "fields": (
                    "phone",
                    "email",
                    "address",
                    "opening_hours",
                    "instagram_url",
                    "tiktok_url",
                    "facebook_url",
                    "whatsapp_url",
                )
            },
        ),
        ("Booking", {"fields": ("currency_symbol", "booking_note")}),
    )
    readonly_fields = ("updated_at",)

