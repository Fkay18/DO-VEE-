from django.db import migrations, models


SERVICE_GROUPS = [
    ("Basic Nail Care", "basic_care", 1, [
        ("Manicure", "manicure", 1),
        ("Pedicure", "pedicure", 2),
        ("Nail Soak Off", "nail-soak-off", 3),
    ]),
    ("Gel Nail Services", "gel_services", 2, [
        ("Gel Polish Painting", "gel-polish-painting", 1),
        ("Gel Nail Art", "gel-nail-art", 2),
    ]),
    ("Nail Extensions & Enhancements", "extensions", 3, [
        ("Gel with Extensions", "gel-with-extensions", 1),
        ("Acrylic Overlay", "acrylic-overlay", 2),
        ("Acrylic with Extensions", "acrylic-with-extensions", 3),
    ]),
    ("Custom Nail Services", "custom_services", 4, [
        ("Press-on Nails", "press-on-nails", 1),
    ]),
    ("BIAB (Builder in a Bottle)", "biab", 5, [
        ("BIAB", "biab", 1),
    ]),
]

GALLERY_CATEGORIES = [
    ("basic_care", "Basic Nail Care"),
    ("gel_services", "Gel Nail Services"),
    ("extensions", "Nail Extensions & Enhancements"),
    ("custom_services", "Custom Nail Services"),
    ("biab", "BIAB (Builder in a Bottle)"),
]

SEEDED_SERVICE_SLUGS = [
    service_slug
    for _, _, _, services in SERVICE_GROUPS
    for _, service_slug, _ in services
]


def migrate_service_catalog(apps, schema_editor):
    database = schema_editor.connection.alias
    category_model = apps.get_model("veenails", "Category")
    service_model = apps.get_model("veenails", "Service")
    gallery_model = apps.get_model("veenails", "Gallery")

    gallery_model.objects.using(database).filter(
        category__in=["manicure", "pedicure", "hands_feet"]
    ).update(category="basic_care")

    for category_name, _, category_order, services in SERVICE_GROUPS:
        category, _ = category_model.objects.using(database).get_or_create(
            name=category_name,
            defaults={
                "display_order": category_order,
                "description": "",
                "is_active": True,
            },
        )

        for service_name, service_slug, service_order in services:
            service_model.objects.using(database).get_or_create(
                slug=service_slug,
                defaults={
                    "name": service_name,
                    "category": category,
                    "description": "",
                    "duration_minutes": None,
                    "price": None,
                    "display_order": service_order,
                    "image_url": "",
                    "is_featured": False,
                    "is_active": True,
                },
            )


def reverse_service_catalog(apps, schema_editor):
    database = schema_editor.connection.alias
    service_model = apps.get_model("veenails", "Service")
    gallery_model = apps.get_model("veenails", "Gallery")

    service_model.objects.using(database).filter(
        slug__in=SEEDED_SERVICE_SLUGS
    ).delete()
    gallery_model.objects.using(database).filter(
        category__in=[value for value, _ in GALLERY_CATEGORIES]
    ).update(category="manicure")


class Migration(migrations.Migration):

    dependencies = [
        ("veenails", "0007_restore_project_gallery_images"),
    ]

    operations = [
        migrations.AlterField(
            model_name="gallery",
            name="category",
            field=models.CharField(
                choices=GALLERY_CATEGORIES,
                default="basic_care",
                max_length=24,
            ),
        ),
        migrations.AlterField(
            model_name="service",
            name="description",
            field=models.TextField(blank=True),
        ),
        migrations.AlterField(
            model_name="service",
            name="duration_minutes",
            field=models.PositiveIntegerField(
                blank=True,
                default=60,
                null=True,
            ),
        ),
        migrations.AlterField(
            model_name="service",
            name="price",
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                max_digits=8,
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="service",
            name="display_order",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AlterModelOptions(
            name="service",
            options={
                "ordering": [
                    "category__display_order",
                    "display_order",
                    "name",
                ],
            },
        ),
        migrations.RunPython(migrate_service_catalog, reverse_service_catalog),
    ]
