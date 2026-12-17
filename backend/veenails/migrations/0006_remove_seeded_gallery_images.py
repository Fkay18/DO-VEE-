from django.db import migrations


IMAGE_FILENAMES = [
    *(f"DV{number}.jpeg" for number in range(1, 25)),
    *(f"SV{number}.jpeg" for number in range(1, 6)),
]


def remove_seeded_images(apps, schema_editor):
    gallery_model = apps.get_model("veenails", "Gallery")
    gallery_model.objects.using(schema_editor.connection.alias).filter(
        image__in=IMAGE_FILENAMES
    ).delete()


def restore_seeded_images(apps, schema_editor):
    gallery_model = apps.get_model("veenails", "Gallery")
    database = schema_editor.connection.alias

    for display_order, filename in enumerate(IMAGE_FILENAMES, start=1):
        image_id = filename.removesuffix(".jpeg")
        title = f"DO’VEE Nail Design {image_id}"
        gallery_model.objects.using(database).get_or_create(
            title=title,
            defaults={
                "image": filename,
                "image_url": "",
                "category": "manicure",
                "alt_text": f"DO’VEE nail design {image_id}",
                "display_order": display_order,
                "is_active": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("veenails", "0005_gallery_category"),
    ]

    operations = [
        migrations.RunPython(remove_seeded_images, restore_seeded_images),
    ]
