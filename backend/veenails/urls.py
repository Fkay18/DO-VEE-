from django.urls import path

from . import views


urlpatterns = [
    # Public website pages
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("gallery/", views.gallery, name="gallery"),
    path("prices/", views.prices, name="prices"),

    # Staff authentication and account recovery
    path(
        "dashboard/",
        views.CategoryListView.as_view(),
        name="dashboard-home",
    ),
    path(
        "dashboard/login/",
        views.DashboardLoginView.as_view(),
        name="dashboard-login",
    ),
    path(
        "dashboard/logout/",
        views.DashboardLogoutView.as_view(),
        name="dashboard-logout",
    ),
    path(
        "dashboard/staff-invite/",
        views.StaffInvitationCreateView.as_view(),
        name="dashboard-staff-invite",
    ),
    path(
        "dashboard/staff-signup/<str:token>/",
        views.staff_signup,
        name="dashboard-staff-signup",
    ),
    path(
        "dashboard/password-reset/",
        views.StaffPasswordResetView.as_view(),
        name="dashboard-password-reset",
    ),
    path(
        "dashboard/password-reset/done/",
        views.StaffPasswordResetDoneView.as_view(),
        name="dashboard-password-reset-done",
    ),
    path(
        "dashboard/password-reset/complete/",
        views.StaffPasswordResetCompleteView.as_view(),
        name="dashboard-password-reset-complete",
    ),
    path(
        "dashboard/password-reset/<uidb64>/<token>/",
        views.StaffPasswordResetConfirmView.as_view(),
        name="dashboard-password-reset-confirm",
    ),

    # Singleton business settings
    path(
        "dashboard/settings/",
        views.business_settings,
        name="dashboard-settings",
    ),

    # Category and service CRUD
    path(
        "dashboard/categories/",
        views.CategoryListView.as_view(),
        name="dashboard-category-list",
    ),
    path(
        "dashboard/categories/add/",
        views.CategoryCreateView.as_view(),
        name="dashboard-category-create",
    ),
    path(
        "dashboard/categories/<int:pk>/edit/",
        views.CategoryUpdateView.as_view(),
        name="dashboard-category-update",
    ),
    path(
        "dashboard/categories/<int:pk>/delete/",
        views.CategoryDeleteView.as_view(),
        name="dashboard-category-delete",
    ),
    path(
        "dashboard/services/",
        views.ServiceListView.as_view(),
        name="dashboard-service-list",
    ),
    path(
        "dashboard/services/add/",
        views.ServiceCreateView.as_view(),
        name="dashboard-service-create",
    ),
    path(
        "dashboard/services/<int:pk>/edit/",
        views.ServiceUpdateView.as_view(),
        name="dashboard-service-update",
    ),
    path(
        "dashboard/services/<int:pk>/delete/",
        views.ServiceDeleteView.as_view(),
        name="dashboard-service-delete",
    ),

    # Appointment CRUD
    path(
        "dashboard/appointments/",
        views.AppointmentListView.as_view(),
        name="dashboard-appointment-list",
    ),
    path(
        "dashboard/appointments/add/",
        views.AppointmentCreateView.as_view(),
        name="dashboard-appointment-create",
    ),
    path(
        "dashboard/appointments/<int:pk>/edit/",
        views.AppointmentUpdateView.as_view(),
        name="dashboard-appointment-update",
    ),
    path(
        "dashboard/appointments/<int:pk>/delete/",
        views.AppointmentDeleteView.as_view(),
        name="dashboard-appointment-delete",
    ),

    # Gallery and review CRUD
    path(
        "dashboard/gallery/",
        views.GalleryListView.as_view(),
        name="dashboard-gallery-list",
    ),
    path(
        "dashboard/gallery/add/",
        views.GalleryCreateView.as_view(),
        name="dashboard-gallery-create",
    ),
    path(
        "dashboard/gallery/<int:pk>/edit/",
        views.GalleryUpdateView.as_view(),
        name="dashboard-gallery-update",
    ),
    path(
        "dashboard/gallery/<int:pk>/delete/",
        views.GalleryDeleteView.as_view(),
        name="dashboard-gallery-delete",
    ),
    path(
        "dashboard/reviews/",
        views.ReviewListView.as_view(),
        name="dashboard-review-list",
    ),
    path(
        "dashboard/reviews/add/",
        views.ReviewCreateView.as_view(),
        name="dashboard-review-create",
    ),
    path(
        "dashboard/reviews/<int:pk>/edit/",
        views.ReviewUpdateView.as_view(),
        name="dashboard-review-update",
    ),
    path(
        "dashboard/reviews/<int:pk>/delete/",
        views.ReviewDeleteView.as_view(),
        name="dashboard-review-delete",
    ),

    # Contact-message CRUD
    path(
        "dashboard/contact-messages/",
        views.ContactMessageListView.as_view(),
        name="dashboard-contactmessage-list",
    ),
    path(
        "dashboard/contact-messages/add/",
        views.ContactMessageCreateView.as_view(),
        name="dashboard-contactmessage-create",
    ),
    path(
        "dashboard/contact-messages/<int:pk>/edit/",
        views.ContactMessageUpdateView.as_view(),
        name="dashboard-contactmessage-update",
    ),
    path(
        "dashboard/contact-messages/<int:pk>/delete/",
        views.ContactMessageDeleteView.as_view(),
        name="dashboard-contactmessage-delete",
    ),
]
