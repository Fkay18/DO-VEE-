import hashlib
import secrets
from datetime import timedelta

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Prefetch, Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods
from django.views.generic import (
    CreateView,
    DeleteView,
    FormView,
    ListView,
    UpdateView,
)

from .forms import (
    AppointmentAdminForm,
    AppointmentForm,
    BusinessSettingsForm,
    CategoryForm,
    ContactForm,
    ContactMessageAdminForm,
    GalleryForm,
    ReviewForm,
    ServiceForm,
    StaffInvitationForm,
    StaffPasswordResetForm,
    StaffSignupForm,
)
from .models import (
    Appointment,
    BusinessSettings,
    Category,
    ContactMessage,
    Gallery,
    Review,
    Service,
    StaffInvitation,
)


DEFAULT_CATEGORY_CARD_IMAGES = {
    "basic-nail-care": {
        "path": "veenails/images/services/basic-nail-care-pin-11.jpg",
        "alt": "A hand with glossy burgundy almond-shaped nails",
    },
    "gel-nail-services": {
        "path": "veenails/images/services/gel-services-pexels-3997392.jpeg",
        "alt": "Red gel nails curing under a salon UV lamp",
    },
    "nail-extensions-enhancements": {
        "path": "veenails/images/services/nail-extensions-pexels-16363473.jpeg",
        "alt": "A nail technician applying an extension",
    },
    "custom-nail-services": {
        "url": "/media/DV6.jpeg",
        "alt": "A DO’VEE custom press-on nail design, DV6",
    },
    "biab-builder-in-a-bottle": {
        "path": "veenails/images/services/biab-pin-10.jpg",
        "alt": "A brush lifting builder gel from its pot",
    },
}


# Shared public-page data
def _business():
    return BusinessSettings.objects.first()


def _active_service_categories():
    categories = (
        Category.objects.filter(is_active=True, services__is_active=True)
        .distinct()
        .prefetch_related(
            Prefetch(
                "services",
                queryset=Service.objects.filter(is_active=True).order_by(
                    "display_order", "name"
                ),
            )
        )
    )
    service_groups = []
    for category in categories:
        category_anchor = slugify(category.name)
        services = list(category.services.all())
        featured_service = next(
            (
                service
                for service in services
                if service.is_featured and service.image_url
            ),
            None,
        )
        service_groups.append(
            {
                "category": category,
                "anchor": category_anchor,
                "services": services,
                "service_image_url": (
                    featured_service.image_url if featured_service else ""
                ),
                **DEFAULT_CATEGORY_CARD_IMAGES.get(category_anchor, {}),
            }
        )
    return service_groups


# Public website pages and forms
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
        "service_categories": _active_service_categories(),
    }
    return render(request, "veenails/home.html", context)


def prices(request):
    return render(
        request,
        "veenails/prices.html",
        {
            "business": _business(),
            "price_categories": _active_service_categories(),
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


# Dashboard authentication and staff provisioning
class DashboardLoginView(LoginView):
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True
    next_page = reverse_lazy("dashboard-category-list")


class DashboardLogoutView(LogoutView):
    next_page = reverse_lazy("dashboard-login")


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = "dashboard-login"

    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied


class SuperuserRequiredMixin(StaffRequiredMixin):
    def test_func(self):
        return self.request.user.is_superuser


class StaffInvitationCreateView(SuperuserRequiredMixin, FormView):
    form_class = StaffInvitationForm
    template_name = "dashboard/staff_invitation_form.html"

    def form_valid(self, form):
        email = form.cleaned_data["email"]
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        now = timezone.now()
        expires_at = now + timedelta(hours=48)

        with transaction.atomic():
            StaffInvitation.objects.filter(
                email__iexact=email,
                used_at__isnull=True,
                expires_at__gt=now,
            ).update(expires_at=now)
            StaffInvitation.objects.create(
                email=email,
                token_hash=token_hash,
                created_by=self.request.user,
                expires_at=expires_at,
            )

        # Keep only the token digest in the database; reveal the link once.
        self.request.session["new_staff_invitation"] = {
            "email": email,
            "url": self.request.build_absolute_uri(
                reverse("dashboard-staff-signup", kwargs={"token": token})
            ),
        }
        messages.success(
            self.request,
            "Invitation link created. Share it only with the invited person.",
        )
        return redirect("dashboard-staff-invite")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["invitation"] = self.request.session.pop(
            "new_staff_invitation",
            None,
        )
        return context


class StaffPasswordResetView(PasswordResetView):
    form_class = StaffPasswordResetForm
    template_name = "dashboard/password_reset_form.html"
    email_template_name = "dashboard/password_reset_email.txt"
    subject_template_name = "dashboard/password_reset_subject.txt"
    success_url = reverse_lazy("dashboard-password-reset-done")


class StaffPasswordResetDoneView(PasswordResetDoneView):
    template_name = "dashboard/password_reset_done.html"


class StaffPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "dashboard/password_reset_confirm.html"
    success_url = reverse_lazy("dashboard-password-reset-complete")


class StaffPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "dashboard/password_reset_complete.html"


def staff_signup(request, token):
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    invitation_filters = {
        "token_hash": token_hash,
        "used_at__isnull": True,
        "expires_at__gt": timezone.now(),
    }

    if request.method == "POST":
        with transaction.atomic():
            # Serialize redemption so one invitation cannot create two accounts.
            invitation = get_object_or_404(
                StaffInvitation.objects.select_for_update(),
                **invitation_filters,
            )
            form = StaffSignupForm(
                request.POST,
                invitation_email=invitation.email,
            )
            if form.is_valid():
                form.save()
                invitation.used_at = timezone.now()
                invitation.save(update_fields=["used_at"])
                messages.success(
                    request,
                    "Your staff account is ready. Sign in to open the dashboard.",
                )
                return redirect("dashboard-login")
    else:
        invitation = get_object_or_404(
            StaffInvitation.objects,
            **invitation_filters,
        )
        form = StaffSignupForm(invitation_email=invitation.email)

    return render(
        request,
        "dashboard/staff_signup.html",
        {"form": form},
    )


# Shared dashboard CRUD view behavior
class DashboardListView(StaffRequiredMixin, ListView):
    paginate_by = 20
    search_fields = ()

    def get_queryset(self):
        queryset = super().get_queryset()
        search_query = self.request.GET.get("q", "").strip()
        if search_query:
            search_filter = Q()
            for field_name in self.search_fields:
                search_filter |= Q(**{f"{field_name}__icontains": search_query})
            queryset = queryset.filter(search_filter)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "").strip()
        context["page_title"] = self.page_title
        return context


class DashboardFormPageMixin:
    page_title = ""
    list_url_name = ""
    submit_label = "Save"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": self.page_title,
                "submit_label": self.submit_label,
                "cancel_url": reverse(self.list_url_name),
            }
        )
        return context


class DashboardSuccessMessageMixin:
    success_message = ""

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, self.success_message)
        return response


class DashboardCreateView(
    DashboardFormPageMixin,
    DashboardSuccessMessageMixin,
    StaffRequiredMixin,
    CreateView,
):
    template_name = "dashboard/object_form.html"


class DashboardUpdateView(
    DashboardFormPageMixin,
    DashboardSuccessMessageMixin,
    StaffRequiredMixin,
    UpdateView,
):
    template_name = "dashboard/object_form.html"


class DashboardDeleteView(StaffRequiredMixin, DeleteView):
    template_name = "dashboard/object_confirm_delete.html"
    protected_message = ""

    def has_blocking_relations(self):
        return False

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.has_blocking_relations():
            messages.error(request, self.protected_message)
            return HttpResponseRedirect(self.get_success_url())
        response = super().post(request, *args, **kwargs)
        messages.success(request, self.success_message)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Delete {self.object}"
        context["cancel_url"] = reverse(self.list_url_name)
        return context


# Category and service management
class CategoryListView(DashboardListView):
    model = Category
    template_name = "dashboard/category_list.html"
    search_fields = ("name",)
    page_title = "Categories"


class CategoryCreateView(DashboardCreateView):
    model = Category
    form_class = CategoryForm
    page_title = "Create category"
    list_url_name = "dashboard-category-list"
    success_url = reverse_lazy("dashboard-category-list")
    success_message = "Category created successfully."


class CategoryUpdateView(DashboardUpdateView):
    model = Category
    form_class = CategoryForm
    page_title = "Edit category"
    list_url_name = "dashboard-category-list"
    success_url = reverse_lazy("dashboard-category-list")
    success_message = "Category updated successfully."


class CategoryDeleteView(DashboardDeleteView):
    model = Category
    list_url_name = "dashboard-category-list"
    success_url = reverse_lazy("dashboard-category-list")
    success_message = "Category deleted successfully."
    protected_message = (
        "This category cannot be deleted while it contains services."
    )

    def has_blocking_relations(self):
        return self.object.services.exists()


class ServiceListView(DashboardListView):
    model = Service
    template_name = "dashboard/service_list.html"
    search_fields = ("name",)
    page_title = "Services"

    def get_queryset(self):
        return super().get_queryset().select_related("category")


class ServiceCreateView(DashboardCreateView):
    model = Service
    form_class = ServiceForm
    page_title = "Create service"
    list_url_name = "dashboard-service-list"
    success_url = reverse_lazy("dashboard-service-list")
    success_message = "Service created successfully."


class ServiceUpdateView(DashboardUpdateView):
    model = Service
    form_class = ServiceForm
    page_title = "Edit service"
    list_url_name = "dashboard-service-list"
    success_url = reverse_lazy("dashboard-service-list")
    success_message = "Service updated successfully."


class ServiceDeleteView(DashboardDeleteView):
    model = Service
    list_url_name = "dashboard-service-list"
    success_url = reverse_lazy("dashboard-service-list")
    success_message = "Service deleted successfully."
    protected_message = (
        "This service cannot be deleted while it has appointments."
    )

    def has_blocking_relations(self):
        return self.object.appointments.exists()


# Appointment management
class AppointmentListView(DashboardListView):
    model = Appointment
    template_name = "dashboard/appointment_list.html"
    search_fields = ("customer_name",)
    page_title = "Appointments"

    def get_queryset(self):
        return super().get_queryset().select_related("service")


class AppointmentCreateView(DashboardCreateView):
    model = Appointment
    form_class = AppointmentAdminForm
    page_title = "Create appointment"
    list_url_name = "dashboard-appointment-list"
    success_url = reverse_lazy("dashboard-appointment-list")
    success_message = "Appointment created successfully."


class AppointmentUpdateView(DashboardUpdateView):
    model = Appointment
    form_class = AppointmentAdminForm
    page_title = "Edit appointment"
    list_url_name = "dashboard-appointment-list"
    success_url = reverse_lazy("dashboard-appointment-list")
    success_message = "Appointment updated successfully."


class AppointmentDeleteView(DashboardDeleteView):
    model = Appointment
    list_url_name = "dashboard-appointment-list"
    success_url = reverse_lazy("dashboard-appointment-list")
    success_message = "Appointment deleted successfully."


# Gallery and review management
class GalleryListView(DashboardListView):
    model = Gallery
    template_name = "dashboard/gallery_list.html"
    search_fields = ("title",)
    page_title = "Gallery"


class GalleryCreateView(DashboardCreateView):
    model = Gallery
    form_class = GalleryForm
    page_title = "Add gallery item"
    list_url_name = "dashboard-gallery-list"
    success_url = reverse_lazy("dashboard-gallery-list")
    success_message = "Gallery item created successfully."


class GalleryUpdateView(DashboardUpdateView):
    model = Gallery
    form_class = GalleryForm
    page_title = "Edit gallery item"
    list_url_name = "dashboard-gallery-list"
    success_url = reverse_lazy("dashboard-gallery-list")
    success_message = "Gallery item updated successfully."


class GalleryDeleteView(DashboardDeleteView):
    model = Gallery
    list_url_name = "dashboard-gallery-list"
    success_url = reverse_lazy("dashboard-gallery-list")
    success_message = "Gallery item deleted successfully."


class ReviewListView(DashboardListView):
    model = Review
    template_name = "dashboard/review_list.html"
    search_fields = ("customer_name",)
    page_title = "Reviews"


class ReviewCreateView(DashboardCreateView):
    model = Review
    form_class = ReviewForm
    page_title = "Create review"
    list_url_name = "dashboard-review-list"
    success_url = reverse_lazy("dashboard-review-list")
    success_message = "Review created successfully."


class ReviewUpdateView(DashboardUpdateView):
    model = Review
    form_class = ReviewForm
    page_title = "Edit review"
    list_url_name = "dashboard-review-list"
    success_url = reverse_lazy("dashboard-review-list")
    success_message = "Review updated successfully."


class ReviewDeleteView(DashboardDeleteView):
    model = Review
    list_url_name = "dashboard-review-list"
    success_url = reverse_lazy("dashboard-review-list")
    success_message = "Review deleted successfully."


# Contact-message management
class ContactMessageListView(DashboardListView):
    model = ContactMessage
    template_name = "dashboard/contactmessage_list.html"
    search_fields = ("subject", "name")
    page_title = "Contact messages"


class ContactMessageCreateView(DashboardCreateView):
    model = ContactMessage
    form_class = ContactMessageAdminForm
    page_title = "Create contact message"
    list_url_name = "dashboard-contactmessage-list"
    success_url = reverse_lazy("dashboard-contactmessage-list")
    success_message = "Contact message created successfully."


class ContactMessageUpdateView(DashboardUpdateView):
    model = ContactMessage
    form_class = ContactMessageAdminForm
    page_title = "Edit contact message"
    list_url_name = "dashboard-contactmessage-list"
    success_url = reverse_lazy("dashboard-contactmessage-list")
    success_message = "Contact message updated successfully."


class ContactMessageDeleteView(DashboardDeleteView):
    model = ContactMessage
    list_url_name = "dashboard-contactmessage-list"
    success_url = reverse_lazy("dashboard-contactmessage-list")
    success_message = "Contact message deleted successfully."


# Singleton business settings
@staff_member_required(login_url="dashboard-login")
@require_http_methods(["GET", "POST"])
def business_settings(request):
    instance = BusinessSettings.objects.order_by("pk").first()
    if instance is None:
        instance = BusinessSettings.objects.create()

    form = BusinessSettingsForm(
        request.POST or None,
        request.FILES or None,
        instance=instance,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Business settings saved successfully.")
        return redirect("dashboard-settings")

    return render(
        request,
        "dashboard/object_form.html",
        {
            "form": form,
            "page_title": "Business settings",
            "submit_label": "Save settings",
            "cancel_url": reverse("dashboard-category-list"),
        },
    )
