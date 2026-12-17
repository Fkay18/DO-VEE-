from django.db import transaction
from django.utils.dateparse import parse_date
from rest_framework import filters, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

from veenails.models import (
    Appointment,
    BusinessSettings,
    Category,
    ContactMessage,
    Gallery,
    Review,
    Service,
)

from .permissions import StaffOnly, StaffWriteOrReadOnly
from veenails.serializers import (
    AppointmentSerializer,
    BusinessSettingsSerializer,
    CategorySerializer,
    ContactMessageSerializer,
    GallerySerializer,
    ReviewSerializer,
    ServiceSerializer,
)


def _boolean_filter(query_params, name):
    value = query_params.get(name)
    if value is None:
        return None

    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes"}:
        return True
    if normalized in {"false", "0", "no"}:
        return False
    raise ValidationError({name: "Use true or false."})


class StaffWriteViewSet(viewsets.ModelViewSet):
    permission_classes = (StaffWriteOrReadOnly,)
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)


class CategoryViewSet(StaffWriteViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    search_fields = ("name",)
    ordering_fields = ("name", "display_order")

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)
        return queryset


class ServiceViewSet(StaffWriteViewSet):
    queryset = Service.objects.select_related("category").all()
    serializer_class = ServiceSerializer
    search_fields = ("name", "description")
    ordering_fields = (
        "name",
        "price",
        "duration_minutes",
        "display_order",
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                is_active=True,
                category__is_active=True,
            )

        category = self.request.query_params.get("category")
        if category is not None:
            try:
                category_id = int(category)
            except ValueError as exc:
                raise ValidationError(
                    {"category": "Provide a valid category ID."}
                ) from exc
            if category_id < 1:
                raise ValidationError(
                    {"category": "Provide a positive category ID."}
                )
            queryset = queryset.filter(category_id=category_id)

        featured = _boolean_filter(self.request.query_params, "featured")
        if featured is not None:
            queryset = queryset.filter(is_featured=featured)

        active = _boolean_filter(self.request.query_params, "active")
        if active is not None:
            queryset = queryset.filter(is_active=active)
        return queryset


class AppointmentViewSet(StaffWriteViewSet):
    queryset = Appointment.objects.select_related("service").all()
    serializer_class = AppointmentSerializer
    permission_classes = (StaffOnly,)
    ordering_fields = ("preferred_date", "created_at", "status")

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.query_params.get("status")
        if status is not None:
            allowed_statuses = {
                choice
                for choice, _label in Appointment.Status.choices
            }
            if status not in allowed_statuses:
                raise ValidationError(
                    {"status": "Provide a valid appointment status."}
                )
            queryset = queryset.filter(status=status)

        date_value = self.request.query_params.get("date")
        if date_value is not None:
            preferred_date = parse_date(date_value)
            if preferred_date is None:
                raise ValidationError(
                    {"date": "Use an ISO date in YYYY-MM-DD format."}
                )
            queryset = queryset.filter(preferred_date=preferred_date)
        return queryset


class GalleryViewSet(StaffWriteViewSet):
    queryset = Gallery.objects.all()
    serializer_class = GallerySerializer
    ordering_fields = ("title", "display_order")

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)
        return queryset


class ReviewViewSet(StaffWriteViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    search_fields = ("customer_name",)
    ordering_fields = ("customer_name", "rating", "created_at")

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_approved=True)

        approved = _boolean_filter(self.request.query_params, "approved")
        if approved is not None:
            queryset = queryset.filter(is_approved=approved)
        return queryset


class ContactMessageViewSet(StaffWriteViewSet):
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = (StaffOnly,)
    search_fields = ("subject", "email")
    ordering_fields = ("subject", "email", "created_at")


class BusinessSettingsViewSet(StaffWriteViewSet):
    queryset = BusinessSettings.objects.all()
    serializer_class = BusinessSettingsSerializer
    ordering_fields = ("business_name", "updated_at")

    def get_queryset(self):
        first_settings_id = (
            BusinessSettings.objects.order_by("pk")
            .values_list("pk", flat=True)
            .first()
        )
        if first_settings_id is None:
            return BusinessSettings.objects.none()
        return BusinessSettings.objects.filter(
            pk=first_settings_id
        ).order_by("pk")

    def perform_create(self, serializer):
        with transaction.atomic():
            if BusinessSettings.objects.select_for_update().exists():
                raise ValidationError(
                    {
                        "detail": (
                            "Business settings already exist. Update the "
                            "existing record instead."
                        )
                    }
                )
            serializer.save()


class ThrottledTokenObtainPairView(TokenObtainPairView):
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "api_token"


class ThrottledTokenRefreshView(TokenRefreshView):
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "api_token_refresh"


class ThrottledTokenVerifyView(TokenVerifyView):
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "api_token_verify"
