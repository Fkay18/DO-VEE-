from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import (
    FileExtensionValidator,
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.utils.text import slugify


# Service catalog
NAIL_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.FileField(
        upload_to="service-categories/",
        blank=True,
        validators=[FileExtensionValidator(NAIL_IMAGE_EXTENSIONS)],
        help_text="Optional homepage card image. Upload a JPG, PNG, or WebP.",
    )
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Service(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="services"
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(
        blank=True, default=60, null=True
    )
    price = models.DecimalField(
        blank=True, decimal_places=2, max_digits=8, null=True
    )
    display_order = models.PositiveIntegerField(default=0)
    image_url = models.URLField(
        blank=True,
        help_text=(
            "Optional homepage card image URL. Mark this service as featured "
            "to use it when the category has no uploaded image."
        ),
    )
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["category__display_order", "display_order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# Appointment booking
class Appointment(models.Model):
    class Location(models.TextChoices):
        HOME = "home", "Home service"
        STUDIO = "studio", "At the studio"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending confirmation"
        CONFIRMED = "confirmed", "Confirmed"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    service = models.ForeignKey(
        Service, on_delete=models.PROTECT, related_name="appointments"
    )
    location = models.CharField(
        "Appointment location",
        max_length=8,
        choices=Location.choices,
        default=Location.STUDIO,
    )
    address = models.CharField(
        "Home service address",
        max_length=240,
        blank=True,
        default="",
    )
    customer_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    preferred_date = models.DateField()
    preferred_time = models.TimeField()
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["preferred_date", "preferred_time"]

    def __str__(self):
        return f"{self.customer_name} - {self.service.name} ({self.preferred_date})"


# Gallery content and client feedback
class Gallery(models.Model):
    class DesignCategory(models.TextChoices):
        BASIC_CARE = "basic_care", "Basic Nail Care"
        GEL_SERVICES = "gel_services", "Gel Nail Services"
        EXTENSIONS = "extensions", "Nail Extensions & Enhancements"
        CUSTOM_SERVICES = "custom_services", "Custom Nail Services"
        BIAB = "biab", "BIAB (Builder in a Bottle)"

    title = models.CharField(max_length=120)
    image = models.FileField(
        upload_to="gallery/",
        blank=True,
        validators=[FileExtensionValidator(NAIL_IMAGE_EXTENSIONS)],
        help_text="Upload a JPG, PNG, or WebP image.",
    )
    image_url = models.URLField(
        blank=True,
        help_text="Optional external image URL, used when no file is uploaded.",
    )
    category = models.CharField(
        max_length=24,
        choices=DesignCategory.choices,
        default=DesignCategory.BASIC_CARE,
    )
    alt_text = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "title"]
        verbose_name_plural = "gallery"

    def clean(self):
        super().clean()
        if not self.image and not self.image_url:
            raise ValidationError(
                {"image": "Upload an image or enter an image URL."}
            )

    def __str__(self):
        return self.title


class Review(models.Model):
    customer_name = models.CharField(max_length=120)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    message = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer_name} - {self.rating}/5"


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    subject = models.CharField(max_length=160, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "contact message"
        verbose_name_plural = "contact messages"

    def __str__(self):
        return f"{self.name}: {self.subject or 'New message'}"


# Studio configuration and staff access
class BusinessSettings(models.Model):
    business_name = models.CharField(max_length=120, default="DO’VEE")
    tagline = models.CharField(
        max_length=180, default="Building the uniqueness in beauty."
    )
    about = models.TextField(
        blank=True,
        default="Thoughtful nail care, beautiful details, and a moment to slow down. "
        "Come as you are; leave feeling a little more like yourself.",
    )
    currency_symbol = models.CharField(max_length=5, default="₦")
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=240, blank=True)
    opening_hours = models.TextField(blank=True)
    instagram_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    whatsapp_url = models.URLField(blank=True)
    hero_image_url = models.URLField(blank=True)
    booking_note = models.CharField(
        max_length=240,
        default="Your appointment is a request. We’ll be in touch to confirm your time.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "business settings"
        verbose_name_plural = "business settings"

    def __str__(self):
        return self.business_name


class StaffInvitation(models.Model):
    email = models.EmailField()
    token_hash = models.CharField(max_length=64, unique=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="staff_invitations",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "staff invitation"
        verbose_name_plural = "staff invitations"

    def __str__(self):
        return f"Staff invitation for {self.email}"
