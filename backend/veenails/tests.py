import hashlib
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .forms import BusinessSettingsForm, ServiceForm
from .models import (
    Appointment,
    BusinessSettings,
    Category,
    ContactMessage,
    Gallery,
    Service,
    StaffInvitation,
)


class BrandedPageTests(TestCase):
    def test_navigation_includes_responsive_menu_and_theme_controls(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="site-nav"')
        self.assertContains(response, 'data-nav-toggle')
        self.assertContains(response, 'aria-controls="site-nav-menu"')
        self.assertContains(response, 'data-theme-toggle')
        self.assertContains(response, 'aria-label="Switch to dark mode"')
        self.assertContains(
            response,
            f'class="nav-booking" href="{reverse("home")}#book"',
        )
        for label in ("Nail care", "Our story", "Our work", "Price guide", "Contact"):
            self.assertContains(response, label)
        self.assertNotContains(
            response,
            "Staff sign in",
        )

    def test_homepage_links_to_all_pages_and_shows_shared_credit(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("about"))
        self.assertContains(response, reverse("gallery"))
        self.assertContains(response, reverse("prices"))
        self.assertContains(response, reverse("contact"))
        self.assertContains(
            response,
            "https://www.tiktok.com/@do%27veenails",
        )
        self.assertContains(
            response,
            "https://www.instagram.com/official_doveenails_/",
        )
        self.assertContains(
            response,
            "https://wa.me/2348068548832",
        )
        self.assertContains(response, "TikTok")
        self.assertContains(response, "Designed by")
        self.assertContains(response, "Fkay_18")

    def test_tiktok_is_shown_in_shared_footer_and_contact_socials(self):
        tiktok_url = "https://www.tiktok.com/@do%27veenails"

        homepage_response = self.client.get(reverse("home"))
        contact_response = self.client.get(reverse("contact"))

        self.assertContains(homepage_response, tiktok_url)
        self.assertContains(homepage_response, "TikTok")
        self.assertContains(contact_response, tiktok_url)
        self.assertContains(contact_response, "@do'veenails")
        self.assertContains(contact_response, "TikTok")
        self.assertContains(
            contact_response,
            "https://www.instagram.com/official_doveenails_/",
        )
        self.assertContains(contact_response, "@official_doveenails_")
        self.assertContains(contact_response, "https://wa.me/2348068548832")
        self.assertContains(contact_response, "tel:+2348068548832")
        self.assertContains(contact_response, "+234 806 854 8832")

    def test_booking_forms_route_to_whatsapp_and_ctas_to_booking_section(self):
        home_response = self.client.get(reverse("home"))
        contact_response = self.client.get(reverse("contact"))
        whatsapp_url = "https://wa.me/2348068548832"

        self.assertContains(
            home_response,
            f'data-whatsapp-url="{whatsapp_url}"',
        )
        self.assertContains(
            home_response,
            'data-whatsapp-intro="Hello DO’VEE, I would like to request an appointment."',
        )
        self.assertContains(
            contact_response,
            f'data-whatsapp-url="{whatsapp_url}"',
        )
        self.assertContains(
            contact_response,
            'data-whatsapp-intro="Hello DO’VEE, I have a message for you."',
        )
        for page_name in ("about", "contact", "gallery", "prices"):
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertContains(
                    response,
                    f'href="{reverse("home")}#book">Request an appointment',
                )
        for page_name, cta_label in (
            ("about", "Come meet us"),
            ("prices", "Book a visit"),
            ("gallery", "Create your own"),
        ):
            with self.subTest(page=page_name, cta=cta_label):
                response = self.client.get(reverse(page_name))
                self.assertContains(
                    response,
                    f'href="{reverse("home")}#book">{cta_label}',
                )

    def test_homepage_shows_five_sourced_service_group_cards(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.content.decode().count('class="service-showcase-card"'),
            5,
        )
        for filename in (
            "basic-nail-care-pin-11.jpg",
            "gel-services-pexels-3997392.jpeg",
            "nail-extensions-pexels-16363473.jpeg",
            "biab-pin-10.jpg",
        ):
            self.assertContains(
                response,
                f"/static/veenails/images/services/{filename}",
            )
        service_images = {
            group["anchor"]: group.get("path")
            for group in response.context["service_categories"]
        }
        self.assertEqual(
            service_images["basic-nail-care"],
            "veenails/images/services/basic-nail-care-pin-11.jpg",
        )
        self.assertEqual(
            service_images["biab-builder-in-a-bottle"],
            "veenails/images/services/biab-pin-10.jpg",
        )
        self.assertContains(response, "/media/DV6.jpeg")
        self.assertContains(response, "Price guide")
        self.assertNotContains(
            response,
            "photo-1779943745366-f3ec706dba95",
        )

    def test_homepage_hero_uses_local_autorotating_background_images(self):
        response = self.client.get(reverse("home"))
        content = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-hero-carousel')
        self.assertContains(response, 'aria-roledescription="carousel"')
        self.assertEqual(content.count("data-hero-slide>"), 4)
        self.assertEqual(content.count('data-hero-slide-to='), 4)
        for image in ("pin%203.jpg", "pin%205.jpg", "PIN9.jpg"):
            self.assertContains(response, f'/media/{image}')
        self.assertContains(response, "/static/veenails/images/hero-pin-4.png")
        self.assertNotContains(response, "image-stamp")

    def test_homepage_uses_local_pin_photography_for_its_moodboard(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="home-editorial-images"')
        for image in ("pin%201.jpg", "pin%203.jpg", "pin%205.jpg"):
            self.assertContains(response, f'/media/{image}')

    def test_homepage_embeds_each_requested_pinterest_video(self):
        response = self.client.get(reverse("home"))
        content = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(content.count('class="pinterest-video-card '), 4)
        self.assertEqual(content.count('data-pin-width="medium"'), 4)
        self.assertEqual(content.count('class="video-interlude '), 2)
        self.assertContains(response, 'aria-labelledby="welcome-video-title"')
        self.assertContains(response, 'aria-labelledby="gallery-video-title"')
        self.assertNotContains(response, "booking-video-float")
        self.assertNotContains(response, "reviews-video-float")
        self.assertNotContains(response, "home-cta-video")
        self.assertContains(response, "https://assets.pinterest.com/js/pinit.js")
        self.assertLess(
            content.index('id="about"'),
            content.index('aria-labelledby="welcome-video-title"'),
        )
        self.assertLess(
            content.index('aria-labelledby="welcome-video-title"'),
            content.index('id="services"'),
        )
        self.assertLess(
            content.index('id="gallery"'),
            content.index('aria-labelledby="gallery-video-title"'),
        )
        self.assertLess(
            content.index('aria-labelledby="gallery-video-title"'),
            content.index('class="home-contact-cta"'),
        )
        for pin_id in (
            "1009650810225165697",
            "876372408769380252",
            "1036883514222874892",
            "1110137376910409396",
        ):
            self.assertContains(response, f"https://www.pinterest.com/pin/{pin_id}/")

    def test_homepage_shows_compact_service_lists_and_keeps_booking_choices(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        for label in (
            "Basic Nail Care",
            "Gel Nail Services",
            "Nail Extensions &amp; Enhancements",
            "Custom Nail Services",
            "BIAB",
            "Builder in a Bottle",
            "Nail Soak Off",
            "Gel Polish Painting",
            "Gel Nail Art",
            "Acrylic Overlay",
            "Acrylic with Extensions",
            "Press-on Nails",
        ):
            self.assertContains(response, label)
        self.assertNotContains(response, "$0.00")
        self.assertNotContains(response, "60 min")
        self.assertNotContains(response, "Choose your treatment")
        self.assertNotContains(response, '<label for="id_service">')
        self.assertContains(
            response,
            'aria-label="Choose your nail care or treatment"',
        )
        self.assertRegex(
            str(response.context["appointment_form"]["service"]),
            r'<option(?=[^>]*value="")(?=[^>]*disabled)(?=[^>]*hidden)[^>]*>'
            r"Choose your nail care or treatment</option>",
        )
        self.assertEqual(
            list(
                response.context["appointment_form"]
                .fields["service"]
                .queryset.values_list("name", flat=True)
            ),
            [
                "Manicure",
                "Pedicure",
                "Nail Soak Off",
                "Gel Polish Painting",
                "Gel Nail Art",
                "Gel with Extensions",
                "Acrylic Overlay",
                "Acrylic with Extensions",
                "Press-on Nails",
                "BIAB",
            ],
        )
        self.assertContains(response, "Home service")
        self.assertContains(response, "At the studio")
        self.assertContains(response, "data-appointment-location")
        self.assertContains(response, "data-home-address-field")
        self.assertContains(response, "View studio address")
        self.assertContains(
            response,
            "Opposite old Auditorium, Pillar 18A, Redemption City, "
            "Lagos/Ibadan Expressway.",
        )
        content = response.content.decode()
        self.assertLess(
            content.index('id="id_customer_name"'),
            content.index('id="id_location"'),
        )
        self.assertLess(
            content.index('id="id_location"'),
            content.index('id="id_address"'),
        )

    def test_home_service_requires_and_saves_the_address(self):
        service = Service.objects.get(slug="manicure")
        appointment_data = {
            "form_type": "appointment",
            "service": service.pk,
            "location": Appointment.Location.HOME,
            "customer_name": "Ari Client",
            "email": "ari@example.com",
            "phone": "08060000000",
            "preferred_date": (timezone.localdate() + timedelta(days=1)).isoformat(),
            "preferred_time": "10:00",
            "message": "Please confirm availability.",
        }

        invalid_response = self.client.post(reverse("home"), appointment_data)
        self.assertEqual(invalid_response.status_code, 200)
        self.assertFormError(
            invalid_response.context["appointment_form"],
            "address",
            "Please enter the address for your home service appointment.",
        )
        self.assertFalse(Appointment.objects.exists())

        appointment_data["address"] = "12 Palm Street, Lagos"
        valid_response = self.client.post(reverse("home"), appointment_data)

        self.assertRedirects(valid_response, reverse("home"))
        appointment = Appointment.objects.get(customer_name="Ari Client")
        self.assertEqual(appointment.location, Appointment.Location.HOME)
        self.assertEqual(appointment.address, "12 Palm Street, Lagos")

        studio_data = {
            **appointment_data,
            "location": Appointment.Location.STUDIO,
            "customer_name": "Studio Client",
        }
        studio_data.pop("address")
        studio_response = self.client.post(reverse("home"), studio_data)

        self.assertRedirects(studio_response, reverse("home"))
        studio_appointment = Appointment.objects.get(
            customer_name="Studio Client"
        )
        self.assertEqual(
            studio_appointment.location,
            Appointment.Location.STUDIO,
        )
        self.assertEqual(studio_appointment.address, "")

    def test_contact_page_shows_the_studio_address(self):
        response = self.client.get(reverse("contact"))

        self.assertContains(
            response,
            "Opposite old Auditorium, Pillar 18A, Redemption City, "
            "Lagos/Ibadan Expressway.",
        )

    def test_service_cards_link_to_their_price_list_sections(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        for anchor in (
            "basic-nail-care",
            "gel-nail-services",
            "nail-extensions-enhancements",
            "custom-nail-services",
            "biab-builder-in-a-bottle",
        ):
            self.assertContains(response, f'href="/prices/#{anchor}"')
        self.assertEqual(
            response.content.decode().count("See price list"),
            5,
        )

    def test_price_list_sections_link_to_a_preselected_booking(self):
        response = self.client.get(reverse("prices"))

        self.assertEqual(response.status_code, 200)
        for anchor in (
            "basic-nail-care",
            "gel-nail-services",
            "nail-extensions-enhancements",
            "custom-nail-services",
            "biab-builder-in-a-bottle",
        ):
            self.assertContains(response, f'id="{anchor}"')
        self.assertContains(response, "Book this service")
        self.assertContains(response, "₦8,000")
        self.assertContains(response, "₦30,000")
        self.assertNotContains(response, "Price on request")

        service = Service.objects.get(slug="gel-polish-painting")
        booking_response = self.client.get(
            reverse("home"),
            {"service": service.pk},
        )
        self.assertContains(
            booking_response,
            f'<option value="{service.pk}" selected>',
        )

    def test_about_page_uses_shared_base_template(self):
        response = self.client.get(reverse("about"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "veenails/base.html")
        self.assertContains(response, "Beauty, made")

    def test_about_page_introduces_victoria_after_the_do_vee_story(self):
        response = self.client.get(reverse("about"))
        content = response.content.decode()
        story_start = content.index('<section class="about-story">')
        story_end = content.index("</section>", story_start)
        founder_start = content.index(
            '<section class="about-story about-founder"'
        )

        self.assertGreater(founder_start, story_end)
        self.assertContains(response, "Atubi")
        self.assertContains(response, "Victoria.")
        self.assertContains(response, "owner and face of DO’VEE")
        self.assertContains(
            response,
            'src="/static/veenails/images/atubi-victoria.jpg"',
        )
        self.assertContains(
            response,
            'alt="Atubi Victoria, owner and face of DO’VEE Nail Studio"',
        )

    def test_all_pages_include_faded_nail_care_notes(self):
        page_photos = (
            ("home", "/static/veenails/images/services/basic-nail-care-pexels-6135675.jpeg"),
            ("about", "/static/veenails/images/services/nail-extensions-pexels-16363473.jpeg"),
            ("contact", "https://images.unsplash.com/photo-1632345031435-8727f6897d53"),
            ("prices", "/static/veenails/images/services/biab-pexels-30294770.jpeg"),
            ("gallery", "/static/veenails/images/services/press-on-nails-pexels-8476207.jpeg"),
        )

        for page_name, photo_url in page_photos:
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'class="beauty-note ')
                self.assertContains(response, "DO’VEE NAIL NOTE")
                self.assertContains(response, photo_url)

    def test_homepage_places_editorial_notes_in_open_sections(self):
        response = self.client.get(reverse("home"))
        content = response.content.decode()
        reviews_section = content.split(
            '<section class="reviews-section" id="reviews">', 1
        )[1].split("</section>", 1)[0]
        contact_cta = content.split(
            '<section class="home-contact-cta">', 1
        )[1].split("</section>", 1)[0]

        self.assertIn("beauty-note--reviews", reviews_section)
        self.assertIn("home-cta-note", contact_cta)

    def test_interior_ctas_include_editorial_notes(self):
        for page_name in ("about", "contact", "prices", "gallery"):
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'class="beauty-note beauty-note--cta"')

    def test_interior_page_heroes_include_selected_images_and_glass_captions(self):
        hero_images = (
            ("about", "/media/pin%201.jpg"),
            ("contact", "/media/pin%202.jpg"),
            ("prices", "/media/pin%203.jpg"),
            ("gallery", "/media/pin%204.jpg"),
        )

        for page_name, image_url in hero_images:
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'class="page-hero-visual"')
                self.assertContains(response, f'src="{image_url}"')
                self.assertContains(response, 'class="page-hero-glass"')

    def test_interior_pages_show_their_requested_feature_after_the_hero(self):
        features = {
            "about": ("video", "1126533294320586167"),
            "prices": ("video", "1009650810225165697"),
            "gallery": ("video", "1047931407052268466"),
            "contact": ("image", "pin-12-contact.jpg"),
        }

        for page_name, (feature_type, asset) in features.items():
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                content = response.content.decode()
                hero_start = content.index('<section class="page-hero ')
                hero_end = content.index("</section>", hero_start)
                feature_start = content.index(
                    '<section class="interior-feature ',
                    hero_end,
                )

                self.assertEqual(response.status_code, 200)
                self.assertGreater(feature_start, hero_end)
                self.assertContains(
                    response,
                    f'class="interior-feature interior-feature--{page_name}"',
                )
                if feature_type == "video":
                    self.assertContains(
                        response,
                        f"https://www.pinterest.com/pin/{asset}/",
                    )
                    self.assertContains(
                        response,
                        'data-pin-width="medium"',
                    )
                    self.assertContains(
                        response,
                        "https://assets.pinterest.com/js/pinit.js",
                    )
                else:
                    self.assertContains(
                        response,
                        f"/static/veenails/images/{asset}",
                    )

    def test_gallery_page_displays_the_restored_project_images(self):
        response = self.client.get(reverse("gallery"))
        homepage_response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Gallery.objects.count(), 29)
        self.assertEqual(
            Gallery.objects.filter(
                category=Gallery.DesignCategory.BASIC_CARE
            ).count(),
            29,
        )
        self.assertContains(response, "/media/DV1.jpeg")
        self.assertContains(response, "/media/SV5.jpeg")
        self.assertNotContains(response, "DO’VEE Nail Design DV1")
        self.assertContains(response, "DO’VEE ✳")
        self.assertContains(homepage_response, "/media/DV1.jpeg")

    def test_gallery_page_has_an_empty_state_when_no_images_are_active(self):
        Gallery.objects.all().update(is_active=False)

        response = self.client.get(reverse("gallery"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Our lookbook is getting ready.")

    def test_gallery_shows_each_filter_and_item_category(self):
        Gallery.objects.create(
            title="Pedicure design",
            image="gallery/pedicure.jpeg",
            category=Gallery.DesignCategory.GEL_SERVICES,
        )
        Gallery.objects.create(
            title="Hands and feet design",
            image="gallery/hands-feet.jpeg",
            category=Gallery.DesignCategory.EXTENSIONS,
        )

        response = self.client.get(reverse("gallery"))

        self.assertContains(response, "ALL")
        self.assertContains(response, "BASIC NAIL CARE")
        self.assertContains(response, "GEL NAIL SERVICES")
        self.assertContains(response, "NAIL EXTENSIONS &amp; ENHANCEMENTS")
        self.assertContains(response, "CUSTOM NAIL SERVICES")
        self.assertContains(response, "BIAB")
        self.assertContains(response, 'data-gallery-category="gel_services"')
        self.assertContains(response, 'data-gallery-category="extensions"')

    def test_gallery_page_displays_uploaded_image_files(self):
        Gallery.objects.create(
            title="Pink nail design",
            image="gallery/pink-nails.jpeg",
            alt_text="Pink nail design",
        )

        response = self.client.get(reverse("gallery"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/media/gallery/pink-nails.jpeg")
        self.assertContains(response, "DO’VEE ✳")

    def test_admin_can_upload_gallery_images(self):
        user = get_user_model().objects.create_superuser(
            username="galleryadmin",
            email="galleryadmin@example.com",
            password="test-password",
        )
        self.client.force_login(user)

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("admin:veenails_gallery_add"),
                    {
                        "title": "Fresh nail set",
                        "image": SimpleUploadedFile(
                            "fresh-set.jpeg",
                            b"test image data",
                            content_type="image/jpeg",
                        ),
                        "image_url": "",
                        "category": Gallery.DesignCategory.BASIC_CARE,
                        "alt_text": "Fresh nail set",
                        "display_order": 1,
                        "is_active": "on",
                    },
                )

                self.assertEqual(response.status_code, 302)
                gallery_item = Gallery.objects.get(title="Fresh nail set")
                self.assertEqual(gallery_item.image.name, "gallery/fresh-set.jpeg")
                self.assertTrue(
                    Path(media_root, gallery_item.image.name).is_file()
                )

    def test_admin_can_upload_homepage_category_images(self):
        user = get_user_model().objects.create_superuser(
            username="categoryadmin",
            email="categoryadmin@example.com",
            password="test-password",
        )
        self.client.force_login(user)
        category = Category.objects.get(name="Basic Nail Care")

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse(
                        "admin:veenails_category_change",
                        args=[category.pk],
                    ),
                    {
                        "name": category.name,
                        "description": category.description,
                        "image": SimpleUploadedFile(
                            "basic-care.jpeg",
                            b"test image data",
                            content_type="image/jpeg",
                        ),
                        "display_order": category.display_order,
                        "is_active": "on",
                    },
                )

                self.assertEqual(response.status_code, 302)
                category.refresh_from_db()
                self.assertEqual(
                    category.image.name,
                    "service-categories/basic-care.jpeg",
                )
                self.assertTrue(
                    Path(media_root, category.image.name).is_file()
                )
                self.assertContains(
                    self.client.get(reverse("home")),
                    "/media/service-categories/basic-care.jpeg",
                )

    def test_admin_can_update_service_prices(self):
        user = get_user_model().objects.create_superuser(
            username="priceadmin",
            email="priceadmin@example.com",
            password="test-password",
        )
        self.client.force_login(user)
        service = Service.objects.get(slug="manicure")

        response = self.client.post(
            reverse("admin:veenails_service_change", args=[service.pk]),
            {
                "category": service.category_id,
                "name": service.name,
                "slug": service.slug,
                "description": service.description,
                "duration_minutes": service.duration_minutes or "",
                "price": "9500.00",
                "display_order": service.display_order,
                "image_url": "https://example.com/manicure.webp",
                "is_featured": "on",
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(reverse("prices")), "₦9,500")
        self.assertContains(
            self.client.get(reverse("home")),
            'src="https://example.com/manicure.webp"',
        )

    def test_contact_page_shows_brand_social_and_saves_messages(self):
        response = self.client.get(reverse("contact"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "@official_doveenails_")
        self.assertContains(response, "Instagram")
        self.assertContains(response, "TikTok")
        self.assertContains(
            response,
            "https://www.tiktok.com/@do%27veenails",
        )

        response = self.client.post(
            reverse("contact"),
            {
                "name": "Ari Client",
                "email": "ari@example.com",
                "phone": "555-0100",
                "subject": "Appointment question",
                "message": "Do you have an opening this week?",
            },
        )

        self.assertRedirects(response, reverse("contact"))
        self.assertTrue(
            ContactMessage.objects.filter(
                name="Ari Client", subject="Appointment question"
            ).exists()
        )


class DashboardTests(TestCase):
    def setUp(self):
        self.staff_user = get_user_model().objects.create_user(
            username="dashboard-staff",
            password="test-password",
            is_staff=True,
        )
        self.category = Category.objects.create(
            name="Dashboard Test Category",
            is_active=True,
        )
        self.service = Service.objects.create(
            category=self.category,
            name="Dashboard Test Service",
            price="5000.00",
        )

    def test_dashboard_requires_login_and_staff_status(self):
        dashboard_url = reverse("dashboard-category-list")
        response = self.client.get(dashboard_url)

        self.assertRedirects(
            response,
            f"{reverse('dashboard-login')}?next={dashboard_url}",
        )

        regular_user = get_user_model().objects.create_user(
            username="dashboard-customer",
            password="test-password",
        )
        self.client.force_login(regular_user)
        self.assertEqual(self.client.get(dashboard_url).status_code, 403)
        settings_response = self.client.get(reverse("dashboard-settings"))
        self.assertRedirects(
            settings_response,
            f"{reverse('dashboard-login')}?next={reverse('dashboard-settings')}",
            fetch_redirect_response=False,
        )

    def test_dashboard_home_requires_staff_and_opens_categories(self):
        dashboard_url = reverse("dashboard-home")
        response = self.client.get(dashboard_url)
        self.assertRedirects(
            response,
            f"{reverse('dashboard-login')}?next={dashboard_url}",
        )

        self.client.force_login(self.staff_user)
        response = self.client.get(dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard/category_list.html")

    def test_dashboard_nav_link_is_visible_only_to_staff(self):
        public_response = self.client.get(reverse("home"))
        self.assertNotContains(
            public_response,
            f'href="{reverse("dashboard-home")}">Dashboard',
        )
        self.assertNotContains(public_response, "Staff sign in")

        regular_user = get_user_model().objects.create_user(
            username="navbar-customer",
            password="test-password",
        )
        self.client.force_login(regular_user)
        customer_response = self.client.get(reverse("home"))
        self.assertNotContains(
            customer_response,
            f'href="{reverse("dashboard-home")}">Dashboard',
        )

        self.client.force_login(self.staff_user)
        staff_response = self.client.get(reverse("home"))
        self.assertContains(
            staff_response,
            f'href="{reverse("dashboard-home")}">Dashboard',
        )
        self.assertNotContains(
            staff_response,
            f'href="{reverse("dashboard-login")}">Staff sign in',
        )

    def test_staff_can_open_all_dashboard_lists_and_create_category(self):
        self.client.force_login(self.staff_user)
        list_routes = (
            ("dashboard-category-list", "dashboard/category_list.html"),
            ("dashboard-service-list", "dashboard/service_list.html"),
            ("dashboard-appointment-list", "dashboard/appointment_list.html"),
            ("dashboard-gallery-list", "dashboard/gallery_list.html"),
            ("dashboard-review-list", "dashboard/review_list.html"),
            (
                "dashboard-contactmessage-list",
                "dashboard/contactmessage_list.html",
            ),
        )
        for route_name, template_name in list_routes:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template_name)

        for route_name in (
            "dashboard-category-create",
            "dashboard-service-create",
            "dashboard-appointment-create",
            "dashboard-gallery-create",
            "dashboard-review-create",
            "dashboard-contactmessage-create",
        ):
            with self.subTest(create_route=route_name):
                self.assertEqual(
                    self.client.get(reverse(route_name)).status_code,
                    200,
                )

        response = self.client.post(
            reverse("dashboard-category-create"),
            {
                "name": "Dashboard Created Category",
                "description": "Managed by staff.",
                "display_order": 3,
                "is_active": "on",
            },
        )
        self.assertRedirects(response, reverse("dashboard-category-list"))
        self.assertTrue(
            Category.objects.filter(name="Dashboard Created Category").exists()
        )

    def test_dashboard_appointment_edit_can_change_status(self):
        self.client.force_login(self.staff_user)
        appointment = Appointment.objects.create(
            service=self.service,
            customer_name="Dashboard Client",
            email="client@example.com",
            phone="+2348000000000",
            preferred_date=timezone.localdate() + timedelta(days=2),
            preferred_time="10:00",
        )
        response = self.client.post(
            reverse("dashboard-appointment-update", args=[appointment.pk]),
            {
                "service": self.service.pk,
                "location": Appointment.Location.STUDIO,
                "address": "",
                "customer_name": appointment.customer_name,
                "email": appointment.email,
                "phone": appointment.phone,
                "preferred_date": appointment.preferred_date.isoformat(),
                "preferred_time": "10:00",
                "message": "",
                "status": Appointment.Status.CONFIRMED,
            },
        )

        self.assertRedirects(response, reverse("dashboard-appointment-list"))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.CONFIRMED)

    def test_dashboard_gallery_form_accepts_an_uploaded_image(self):
        self.client.force_login(self.staff_user)
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("dashboard-gallery-create"),
                    {
                        "title": "Dashboard gallery upload",
                        "image": SimpleUploadedFile(
                            "dashboard-gallery.jpg",
                            b"test image data",
                            content_type="image/jpeg",
                        ),
                        "image_url": "",
                        "category": Gallery.DesignCategory.BASIC_CARE,
                        "alt_text": "A test gallery upload",
                        "display_order": 0,
                        "is_active": "on",
                    },
                )

                self.assertRedirects(
                    response,
                    reverse("dashboard-gallery-list"),
                )
                gallery_item = Gallery.objects.get(
                    title="Dashboard gallery upload"
                )
                self.assertTrue(
                    Path(media_root, gallery_item.image.name).is_file()
                )

    def test_dashboard_category_form_accepts_an_uploaded_image(self):
        self.client.force_login(self.staff_user)
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("dashboard-category-create"),
                    {
                        "name": "Dashboard Category Upload",
                        "description": "",
                        "image": SimpleUploadedFile(
                            "dashboard-category.png",
                            b"test image data",
                            content_type="image/png",
                        ),
                        "display_order": 0,
                        "is_active": "on",
                    },
                )

                self.assertRedirects(
                    response,
                    reverse("dashboard-category-list"),
                )
                category = Category.objects.get(
                    name="Dashboard Category Upload"
                )
                self.assertTrue(
                    Path(media_root, category.image.name).is_file()
                )

    def test_dashboard_search_and_pagination(self):
        self.client.force_login(self.staff_user)
        category_list = reverse("dashboard-category-list")
        search_response = self.client.get(
            category_list,
            {"q": "Dashboard Test Category"},
        )
        self.assertEqual(
            list(search_response.context["object_list"]),
            [self.category],
        )

        Category.objects.bulk_create(
            [
                Category(
                    name=f"Dashboard Page Category {index}",
                    display_order=index,
                )
                for index in range(22)
            ]
        )
        page_response = self.client.get(category_list)
        self.assertTrue(page_response.context["is_paginated"])
        self.assertEqual(len(page_response.context["object_list"]), 20)

    def test_dashboard_can_delete_an_unreferenced_category(self):
        self.client.force_login(self.staff_user)
        category = Category.objects.create(name="Dashboard Delete Category")

        response = self.client.post(
            reverse("dashboard-category-delete", args=[category.pk])
        )

        self.assertRedirects(response, reverse("dashboard-category-list"))
        self.assertFalse(Category.objects.filter(pk=category.pk).exists())

    def test_owner_can_issue_and_redeem_a_one_time_staff_invitation(self):
        invitation_url = reverse("dashboard-staff-invite")
        self.client.force_login(self.staff_user)
        self.assertEqual(self.client.get(invitation_url).status_code, 403)

        owner = get_user_model().objects.create_superuser(
            username="dashboard-owner",
            email="owner@example.com",
            password="test-password",
        )
        self.client.force_login(owner)
        response = self.client.post(
            invitation_url,
            {"email": "new-staff@example.com"},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        invitation_link = response.context["invitation"]["url"]
        invitation_token = urlsplit(invitation_link).path.split("/")[-2]
        invitation = StaffInvitation.objects.get(email="new-staff@example.com")
        self.assertEqual(
            invitation.token_hash,
            hashlib.sha256(invitation_token.encode("utf-8")).hexdigest(),
        )
        self.assertContains(response, invitation_link)

        signup_url = reverse(
            "dashboard-staff-signup",
            kwargs={"token": invitation_token},
        )
        self.client.logout()
        signup_response = self.client.post(
            signup_url,
            {
                "username": "invited-staff",
                "password1": "StrongNailPassphrase2026!",
                "password2": "StrongNailPassphrase2026!",
            },
        )

        self.assertRedirects(
            signup_response,
            reverse("dashboard-login"),
            fetch_redirect_response=False,
        )
        invited_user = get_user_model().objects.get(username="invited-staff")
        self.assertEqual(invited_user.email, "new-staff@example.com")
        self.assertTrue(invited_user.is_staff)
        invitation.refresh_from_db()
        self.assertIsNotNone(invitation.used_at)
        self.assertEqual(self.client.get(signup_url).status_code, 404)

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    )
    def test_password_reset_emails_are_sent_only_to_staff_accounts(self):
        staff_user = get_user_model().objects.get(
            username="dashboard-staff"
        )
        staff_user.email = "dashboard-staff@example.com"
        staff_user.save(update_fields=["email"])
        regular_user = get_user_model().objects.create_user(
            username="regular-reset-user",
            email="regular@example.com",
            password="test-password",
        )
        self.client.logout()

        reset_url = reverse("dashboard-password-reset")
        response = self.client.post(
            reset_url,
            {"email": staff_user.email},
        )
        self.assertRedirects(
            response,
            reverse("dashboard-password-reset-done"),
        )
        self.assertEqual(len(mail.outbox), 1)
        reset_link = next(
            line
            for line in mail.outbox[0].body.splitlines()
            if line.startswith("http://")
        )
        reset_path = urlsplit(reset_link).path
        confirm_response = self.client.get(reset_path, follow=True)
        self.assertEqual(confirm_response.status_code, 200)
        self.assertContains(confirm_response, "Choose a new password")
        set_password_path = urlsplit(
            confirm_response.redirect_chain[-1][0]
        ).path
        password_response = self.client.post(
            set_password_path,
            {
                "new_password1": "AnotherStrongNailPassphrase2026!",
                "new_password2": "AnotherStrongNailPassphrase2026!",
            },
        )
        self.assertRedirects(
            password_response,
            reverse("dashboard-password-reset-complete"),
        )
        staff_user.refresh_from_db()
        self.assertTrue(
            staff_user.check_password("AnotherStrongNailPassphrase2026!")
        )

        mail.outbox.clear()
        self.client.post(reset_url, {"email": regular_user.email})
        self.assertEqual(mail.outbox, [])

    def test_settings_page_creates_and_updates_the_first_settings_record(self):
        self.client.force_login(self.staff_user)
        settings_url = reverse("dashboard-settings")
        self.assertEqual(self.client.get(settings_url).status_code, 200)
        business_settings = BusinessSettings.objects.get()
        self.assertEqual(BusinessSettings.objects.count(), 1)

        form = BusinessSettingsForm(instance=business_settings)
        data = {
            field_name: getattr(business_settings, field_name) or ""
            for field_name in form.fields
        }
        data["business_name"] = "DO’VEE Dashboard"
        response = self.client.post(settings_url, data)

        self.assertRedirects(response, settings_url)
        business_settings.refresh_from_db()
        self.assertEqual(business_settings.business_name, "DO’VEE Dashboard")
        self.assertEqual(BusinessSettings.objects.count(), 1)

    def test_service_form_only_offers_active_categories(self):
        inactive_category = Category.objects.create(
            name="Dashboard Inactive Category",
            is_active=False,
        )
        form = ServiceForm()

        self.assertIn(self.category, form.fields["category"].queryset)
        self.assertNotIn(inactive_category, form.fields["category"].queryset)
