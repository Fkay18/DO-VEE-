from rest_framework import serializers

# DRF serializers for the website's API resources.
from veenails.models import (
    Appointment,
    BusinessSettings,
    Category,
    ContactMessage,
    Gallery,
    Review,
    Service,
)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = "__all__"
        read_only_fields = ("slug",)


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = "__all__"
        read_only_fields = ("created_at",)

    def validate(self, attrs):
        location = attrs.get(
            "location",
            getattr(self.instance, "location", Appointment.Location.STUDIO),
        )
        address = attrs.get(
            "address",
            getattr(self.instance, "address", ""),
        ).strip()

        if location == Appointment.Location.HOME and not address:
            raise serializers.ValidationError(
                {"address": "An address is required for home service."}
            )
        if location == Appointment.Location.STUDIO:
            attrs["address"] = ""
        return attrs


class GallerySerializer(serializers.ModelSerializer):
    class Meta:
        model = Gallery
        fields = "__all__"

    def validate(self, attrs):
        image = attrs.get("image", getattr(self.instance, "image", None))
        image_url = attrs.get(
            "image_url",
            getattr(self.instance, "image_url", ""),
        )
        if not image and not image_url:
            raise serializers.ValidationError(
                {"image": "Upload an image or provide an image URL."}
            )
        return attrs


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = "__all__"
        read_only_fields = ("created_at",)


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = "__all__"
        read_only_fields = ("created_at",)


class BusinessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessSettings
        fields = "__all__"
        read_only_fields = ("updated_at",)
