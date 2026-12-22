from django.contrib.auth import get_user_model
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from veenails.models import (
    Appointment,
    BusinessSettings,
    Category,
    ContactMessage,
    Gallery,
    Review,
    Service,
)


class PublicAPIReadTests(APITestCase):
    def setUp(self):
        self.active_category = Category.objects.create(
            name="Public category",
            is_active=True,
        )
        self.inactive_category = Category.objects.create(
            name="Hidden category",
            is_active=False,
        )
        self.public_service = Service.objects.create(
            category=self.active_category,
            name="Public manicure",
            description="Care and polish",
            is_featured=True,
            is_active=True,
        )
        self.inactive_service = Service.objects.create(
            category=self.inactive_category,
            name="Hidden service",
            is_active=True,
        )
        self.public_gallery_item = Gallery.objects.create(
            title="Public design",
            image_url="https://example.com/public.webp",
            is_active=True,
        )
        self.private_gallery_item = Gallery.objects.create(
            title="Hidden design",
            image_url="https://example.com/hidden.webp",
            is_active=False,
        )
        self.approved_review = Review.objects.create(
            customer_name="Ari",
            rating=5,
            message="Lovely service",
            is_approved=True,
        )
        self.pending_review = Review.objects.create(
            customer_name="Sam",
            rating=4,
            message="Not yet approved",
            is_approved=False,
        )

    def test_api_root_lists_resource_endpoints(self):
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("categories", response.data)
        self.assertIn("services", response.data)
        self.assertIn("business-settings", response.data)

    def test_health_check_is_public_and_does_not_require_database_access(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    @override_settings(
        CORS_ALLOWED_ORIGINS=["https://dovee.netlify.app"],
    )
    def test_netlify_origin_can_read_the_api(self):
        response = self.client.get(
            reverse("api:category-list"),
            HTTP_ORIGIN="https://dovee.netlify.app",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["Access-Control-Allow-Origin"],
            "https://dovee.netlify.app",
        )

    def test_anonymous_lists_only_public_content(self):
        category_ids = {
            item["id"]
            for item in self.client.get(
                reverse("api:category-list")
            ).data["results"]
        }
        service_ids = {
            item["id"]
            for item in self.client.get(
                reverse("api:service-list")
            ).data["results"]
        }
        gallery_ids = {
            item["id"]
            for item in self.client.get(
                reverse("api:gallery-list")
            ).data["results"]
        }
        review_ids = {
            item["id"]
            for item in self.client.get(
                reverse("api:review-list")
            ).data["results"]
        }

        self.assertIn(self.active_category.pk, category_ids)
        self.assertNotIn(self.inactive_category.pk, category_ids)
        self.assertIn(self.public_service.pk, service_ids)
        self.assertNotIn(self.inactive_service.pk, service_ids)
        self.assertIn(self.public_gallery_item.pk, gallery_ids)
        self.assertNotIn(self.private_gallery_item.pk, gallery_ids)
        self.assertIn(self.approved_review.pk, review_ids)
        self.assertNotIn(self.pending_review.pk, review_ids)

    def test_service_filtering_and_search(self):
        response = self.client.get(
            reverse("api:service-list"),
            {
                "category": self.active_category.pk,
                "featured": "true",
                "active": "true",
                "search": "manicure",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["id"] for item in response.data["results"]],
            [self.public_service.pk],
        )

    def test_invalid_service_filter_is_rejected(self):
        response = self.client.get(
            reverse("api:service-list"),
            {"featured": "sometimes"},
        )
        self.assertEqual(response.status_code, 400)

    def test_gallery_requires_an_image_or_image_url(self):
        staff = get_user_model().objects.create_user(
            username="gallery-api-staff",
            password="test-api-password",
            is_staff=True,
        )
        self.client.force_authenticate(user=staff)
        response = self.client.post(
            reverse("api:gallery-list"),
            {"title": "Missing image"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_private_resources_are_staff_only_and_public_writes_are_denied(self):
        self.assertEqual(
            self.client.get(reverse("api:appointment-list")).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(reverse("api:contact-message-list")).status_code,
            403,
        )
        response = self.client.post(
            reverse("api:category-list"),
            {"name": "Anonymous write"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_authenticated_non_staff_cannot_write(self):
        customer = get_user_model().objects.create_user(
            username="api-customer",
            password="test-api-password",
        )
        self.client.force_authenticate(user=customer)
        response = self.client.post(
            reverse("api:category-list"),
            {"name": "Customer write"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)


class StaffAPITests(APITestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username="api-staff",
            password="test-api-password",
            is_staff=True,
        )
        self.category = Category.objects.create(name="API category")
        self.service = Service.objects.create(
            category=self.category,
            name="API manicure",
        )
        self.appointment = Appointment.objects.create(
            service=self.service,
            customer_name="Client One",
            email="client@example.com",
            phone="+2348000000000",
            preferred_date="2027-01-15",
            preferred_time="10:30",
        )
        self.message = ContactMessage.objects.create(
            name="Client One",
            email="client@example.com",
            subject="Booking question",
            message="Can I book?",
        )

    def test_staff_can_create_and_filter_records(self):
        self.client.force_authenticate(user=self.staff)
        response = self.client.post(
            reverse("api:category-list"),
            {"name": "Staff-created category", "is_active": True},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        created_category_id = response.data["id"]

        response = self.client.patch(
            reverse(
                "api:category-detail",
                args=(created_category_id,),
            ),
            {"description": "Updated by staff"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.delete(
            reverse(
                "api:category-detail",
                args=(created_category_id,),
            )
        )
        self.assertEqual(response.status_code, 204)

        appointment_response = self.client.get(
            reverse("api:appointment-list"),
            {
                "status": Appointment.Status.PENDING,
                "date": "2027-01-15",
            },
        )
        self.assertEqual(appointment_response.status_code, 200)
        self.assertEqual(
            [item["id"] for item in appointment_response.data["results"]],
            [self.appointment.pk],
        )

        message_response = self.client.get(
            reverse("api:contact-message-list"),
            {"search": "booking"},
        )
        self.assertEqual(message_response.status_code, 200)
        self.assertEqual(
            [item["id"] for item in message_response.data["results"]],
            [self.message.pk],
        )

    def test_business_settings_are_publicly_readable_and_staff_writable(self):
        settings_record = BusinessSettings.objects.create(
            business_name="DO'VEE",
        )
        response = self.client.get(reverse("api:business-settings-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"][0]["id"], settings_record.pk)

        self.assertEqual(
            self.client.patch(
                reverse(
                    "api:business-settings-detail",
                    args=(settings_record.pk,),
                ),
                {"tagline": "Updated by anonymous"},
                format="json",
            ).status_code,
            403,
        )

        self.client.force_authenticate(user=self.staff)
        response = self.client.patch(
            reverse(
                "api:business-settings-detail",
                args=(settings_record.pk,),
            ),
            {"tagline": "Updated by staff"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        settings_record.refresh_from_db()
        self.assertEqual(settings_record.tagline, "Updated by staff")

    def test_business_settings_api_rejects_duplicate_singletons(self):
        BusinessSettings.objects.create()
        self.client.force_authenticate(user=self.staff)

        response = self.client.post(
            reverse("api:business-settings-list"),
            {"business_name": "Duplicate"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_jwt_obtain_refresh_and_verify(self):
        response = self.client.post(
            reverse("api:token"),
            {
                "username": self.staff.username,
                "password": "test-api-password",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        access_token = response.data["access"]
        refresh_token = response.data["refresh"]

        response = self.client.post(
            reverse("api:token_verify"),
            {"token": access_token},
            format="json",
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.post(
            reverse("api:token_refresh"),
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )
        response = self.client.post(
            reverse("api:category-list"),
            {"name": "JWT-created category"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)

    def test_session_authentication_requires_csrf_for_writes(self):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.staff)
        client.get(reverse("contact"))
        csrf_token = client.cookies["csrftoken"].value
        url = reverse("api:category-list")
        data = {"name": "Session-created category"}

        response = client.post(url, data, format="json")
        self.assertEqual(response.status_code, 403)

        response = client.post(
            url,
            data,
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(response.status_code, 201)
