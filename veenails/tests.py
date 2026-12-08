from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.test import override_settings
from django.urls import reverse

from .models import Category, ContactMessage, Gallery, Service


class BrandedPageTests(TestCase):
    def test_navigation_includes_responsive_menu_and_theme_controls(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="primary-navigation"')
        self.assertContains(response, "data-nav-toggle")
        self.assertContains(response, 'aria-expanded="false"')
        self.assertContains(response, "data-theme-toggle")
        self.assertContains(response, "Dark mode")

    def test_homepage_links_to_all_pages_and_shows_shared_credit(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("about"))
        self.assertContains(response, reverse("gallery"))
        self.assertContains(response, reverse("prices"))
        self.assertContains(response, reverse("contact"))
        self.assertContains(
            response,
            "https://www.tiktok.com/@do_veenails",
        )
        self.assertContains(response, "TikTok")
        self.assertContains(response, "Designed with care by")
        self.assertContains(response, "Fkay")

    def test_tiktok_is_shown_in_shared_footer_and_contact_socials(self):
        tiktok_url = "https://www.tiktok.com/@do_veenails"

        homepage_response = self.client.get(reverse("home"))
        contact_response = self.client.get(reverse("contact"))

        self.assertContains(homepage_response, tiktok_url)
        self.assertContains(homepage_response, "@do_veenails")
        self.assertContains(homepage_response, "TikTok")
        self.assertContains(contact_response, tiktok_url)
        self.assertContains(contact_response, "@do_veenails")
        self.assertContains(contact_response, "TikTok")

    def test_homepage_shows_five_sourced_service_group_cards(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.content.decode().count('class="service-showcase-card"'),
            5,
        )
        for filename in (
            "basic-nail-care-pexels-16041439.jpeg",
            "gel-services-pexels-3997392.jpeg",
            "nail-extensions-pexels-16363473.jpeg",
            "biab-pexels-30294770.jpeg",
        ):
            self.assertContains(
                response,
                f"/static/veenails/images/services/{filename}",
            )
        self.assertContains(response, "/media/DV6.jpeg")
        self.assertContains(response, "Price guide")
        self.assertNotContains(
            response,
            "photo-1779943745366-f3ec706dba95",
        )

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
        self.assertContains(response, "@do_veenails")
        self.assertContains(response, "Instagram")
        self.assertContains(response, "TikTok")
        self.assertContains(
            response,
            "https://www.tiktok.com/@do_veenails",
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
