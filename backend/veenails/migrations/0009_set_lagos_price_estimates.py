from decimal import Decimal

from django.db import migrations, models


SERVICE_PRICES = {
    "manicure": Decimal("8000.00"),
    "pedicure": Decimal("12000.00"),
    "nail-soak-off": Decimal("3000.00"),
    "gel-polish-painting": Decimal("12000.00"),
    "gel-nail-art": Decimal("18000.00"),
    "gel-with-extensions": Decimal("28000.00"),
    "acrylic-overlay": Decimal("20000.00"),
    "acrylic-with-extensions": Decimal("30000.00"),
    "press-on-nails": Decimal("22000.00"),
    "biab": Decimal("20000.00"),
}


def set_price_estimates(apps, schema_editor):
    database = schema_editor.connection.alias
    service_model = apps.get_model("veenails", "Service")

    for service_slug, price in SERVICE_PRICES.items():
        service_model.objects.using(database).filter(
            slug=service_slug,
            price__isnull=True,
        ).update(price=price)


def remove_unchanged_price_estimates(apps, schema_editor):
    database = schema_editor.connection.alias
    service_model = apps.get_model("veenails", "Service")

    for service_slug, price in SERVICE_PRICES.items():
        service_model.objects.using(database).filter(
            slug=service_slug,
            price=price,
        ).update(price=None)


def use_naira_for_default_currency(apps, schema_editor):
    database = schema_editor.connection.alias
    settings_model = apps.get_model("veenails", "BusinessSettings")
    settings_model.objects.using(database).filter(
        currency_symbol="$"
    ).update(currency_symbol="₦")


def restore_dollar_default(apps, schema_editor):
    database = schema_editor.connection.alias
    settings_model = apps.get_model("veenails", "BusinessSettings")
    settings_model.objects.using(database).filter(
        currency_symbol="₦"
    ).update(currency_symbol="$")


class Migration(migrations.Migration):

    dependencies = [
        ('veenails', '0008_service_catalog_and_gallery_groups'),
    ]

    operations = [
        migrations.AlterField(
            model_name='businesssettings',
            name='currency_symbol',
            field=models.CharField(default='₦', max_length=5),
        ),
        migrations.RunPython(
            set_price_estimates,
            remove_unchanged_price_estimates,
        ),
        migrations.RunPython(
            use_naira_for_default_currency,
            restore_dollar_default,
        ),
    ]
