from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AppointmentViewSet,
    BusinessSettingsViewSet,
    CategoryViewSet,
    ContactMessageViewSet,
    GalleryViewSet,
    ReviewViewSet,
    ServiceViewSet,
    ThrottledTokenObtainPairView,
    ThrottledTokenRefreshView,
    ThrottledTokenVerifyView,
)


app_name = "api"

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("services", ServiceViewSet, basename="service")
router.register("appointments", AppointmentViewSet, basename="appointment")
router.register("gallery", GalleryViewSet, basename="gallery")
router.register("reviews", ReviewViewSet, basename="review")
router.register(
    "contact-messages",
    ContactMessageViewSet,
    basename="contact-message",
)
router.register(
    "business-settings",
    BusinessSettingsViewSet,
    basename="business-settings",
)

urlpatterns = [
    path("token/", ThrottledTokenObtainPairView.as_view(), name="token"),
    path(
        "token/refresh/",
        ThrottledTokenRefreshView.as_view(),
        name="token_refresh",
    ),
    path(
        "token/verify/",
        ThrottledTokenVerifyView.as_view(),
        name="token_verify",
    ),
    path("", include(router.urls)),
]
