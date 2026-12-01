from decimal import Decimal
from pathlib import Path
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orders.models import Shop, Category, MenuItem


MENU = [
    ("Cow Trotters", "cow_trotters.png"),
    ("Chicken Feet", "chicken_feet.png"),
    ("Nyama Ye'Nhloko", "nyama_yenhloko.png"),
    ("Slaughtered Chicken", "slaughtered_chicken.png"),
    ("Mogodu", "mogodu.png"),
]


class Command(BaseCommand):
    help = "Sync Ntimas African Cuisine menu, images and address."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        project_root = Path(settings.BASE_DIR)
        asset_root = project_root / "ntimas_railway_assets"
        media_root = Path(settings.MEDIA_ROOT)

        source_folder = asset_root / "menu_items" / "ntimas_menu_images"

        missing = [
            str(source_folder / filename)
            for _, filename in MENU
            if not (source_folder / filename).is_file()
        ]

        if missing:
            raise CommandError("Missing Ntimas images:\n" + "\n".join(missing))

        try:
            shop = Shop.objects.get(slug="ntimas-african-cuisine")
        except Shop.DoesNotExist:
            raise CommandError("Ntimas African Cuisine was not found.")

        if options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(
                "DRY RUN OK: Ntimas, 5 meals and all 5 images found. No changes made."
            ))
            return

        destination = media_root / "menu_items" / "ntimas_menu_images"
        destination.mkdir(parents=True, exist_ok=True)

        copied = 0
        for _, filename in MENU:
            shutil.copy2(source_folder / filename, destination / filename)
            copied += 1

        created = 0
        updated = 0

        with transaction.atomic():
            shop.address = (
                "235 15th Avenue, Alexandra, Johannesburg, Gauteng, "
                "2090, South Africa"
            )
            shop.location = "Alexandra, Johannesburg, Gauteng, South Africa"
            shop.latitude = Decimal("-26.109019")
            shop.longitude = Decimal("28.103329")
            shop.save(update_fields=[
                "address", "location", "latitude", "longitude"
            ])

            category, _ = Category.objects.get_or_create(
                shop=shop,
                name="African Meals",
                defaults={"display_order": 1, "is_active": True},
            )
            category.display_order = 1
            category.is_active = True
            category.save(update_fields=["display_order", "is_active"])

            for position, (name, filename) in enumerate(MENU, start=1):
                item, was_created = MenuItem.objects.update_or_create(
                    shop=shop,
                    category=category,
                    name=name,
                    defaults={
                        "description": (
                            "Complete meal served with a choice of "
                            "Pap, Samp or Dumpling."
                        ),
                        "pricing_type": "fixed",
                        "price": Decimal("90.00"),
                        "image": (
                            f"menu_items/ntimas_menu_images/{filename}"
                        ),
                        "display_order": position,
                        "is_available": True,
                    },
                )

                if was_created:
                    created += 1
                else:
                    updated += 1

        self.stdout.write(self.style.SUCCESS(
            f"Ntimas sync complete: {created} created, "
            f"{updated} updated, {copied} images copied."
        ))
        self.stdout.write(
            f"Ntimas now has {MenuItem.objects.filter(shop=shop).count()} menu items."
        )

