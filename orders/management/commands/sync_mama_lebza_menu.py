from decimal import Decimal
from pathlib import Path
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orders.models import Shop, Category, MenuItem


MENU = {
    "Pork": [
        ("Pork Chops", "40.00", "pork_chops.jpg"),
        ("2 Pork Chops, Pap & Salads", "65.00", "two_pork_chops_pap_salad.jpg"),
    ],
    "Wors": [
        ("Wors Full Clutch", "35.00", "wors_full_clutch.jpg"),
    ],
    "Chicken": [
        ("Full Chicken", "110.00", "full_chicken.jpg"),
        ("Half Chicken", "60.00", "half_chicken.jpg"),
        ("Chicken Fillet", "30.00", "chicken_fillet.jpg"),
    ],
    "Liver": [
        ("Liver Full Clutch", "35.00", "liver_full_clutch.jpg"),
        ("Livers Mix", "40.00", "livers_mix.jpg"),
    ],
    "Main Plates": [
        ("Quarter Leg, Pap & Salad", "40.00", "quarter_leg_pap_salad.jpg"),
        ("Beef Steak, Pap & Salad", "50.00", "beef_steak_pap_salad.jpg"),
        ("Beef Steak & Wors, Pap & Salad", "70.00", "beef_steak_wors_pap_salad.jpg"),
        ("2 Beef Steaks, Pap & Salad", "90.00", "two_beef_steaks_pap_salad.jpg"),
    ],
    "Mixed Meat Plates": [
        ("Chicken Strips, Wors, Pap & Salad", "45.00", "chicken_strips_wors_pap_salad.jpg"),
        ("Quarter Leg & 2 Wors", "70.00", "quarter_leg_two_wors.jpg"),
        ("Quarter Leg, Pork & 2 Wors", "100.00", "quarter_leg_pork_two_wors.jpg"),
        ("Quarter Leg, Steak & 2 Wors", "120.00", "quarter_leg_steak_two_wors.jpg"),
    ],
    "Platters": [
        ("BabalaZ Mix Platter", "220.00", "babalaz_mix_platter.jpg"),
        ("Full Chicken Platter", "330.00", "full_chicken_platter.jpg"),
    ],
}


class Command(BaseCommand):
    help = "Sync Mama-Lebza categories, menu items and food images."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        project_root = Path(settings.BASE_DIR)
        asset_root = (
            project_root
            / "mama_lebza_railway_assets"
            / "menu_items"
            / "mama_lebza_plain_food_images"
        )
        media_root = Path(settings.MEDIA_ROOT)

        total = sum(len(items) for items in MENU.values())
        if len(MENU) != 7 or total != 18:
            raise CommandError(
                f"Expected 7 categories and 18 items; found {len(MENU)} and {total}."
            )

        missing = [
            str(asset_root / filename)
            for items in MENU.values()
            for _, _, filename in items
            if not (asset_root / filename).is_file()
        ]

        if missing:
            raise CommandError(
                "Missing Mama-Lebza images:\n" + "\n".join(missing)
            )

        try:
            shop = Shop.objects.get(slug="mama-lebza")
        except Shop.DoesNotExist:
            raise CommandError("Mama-Lebza shop was not found.")

        if options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(
                f"DRY RUN OK: {shop.name} (ID {shop.id}), "
                f"{len(MENU)} categories, {total} products "
                "and all 18 images found. No changes made."
            ))
            return

        destination = (
            media_root / "menu_items" / "mama_lebza_plain_food_images"
        )
        destination.mkdir(parents=True, exist_ok=True)

        copied = 0
        for items in MENU.values():
            for _, _, filename in items:
                shutil.copy2(asset_root / filename, destination / filename)
                copied += 1

        created = 0
        updated = 0

        with transaction.atomic():
            for category_order, (category_name, items) in enumerate(
                MENU.items(), start=1
            ):
                category, _ = Category.objects.get_or_create(
                    shop=shop,
                    name=category_name,
                    defaults={
                        "display_order": category_order,
                        "is_active": True,
                    },
                )

                category.display_order = category_order
                category.is_active = True
                category.save(update_fields=["display_order", "is_active"])

                for position, (name, price, filename) in enumerate(
                    items, start=1
                ):
                    image_path = (
                        f"menu_items/mama_lebza_plain_food_images/{filename}"
                    )

                    item, was_created = MenuItem.objects.update_or_create(
                        shop=shop,
                        category=category,
                        name=name,
                        defaults={
                            "description": "",
                            "pricing_type": "fixed",
                            "price": Decimal(price),
                            "image": image_path,
                            "display_order": position,
                            "is_available": True,
                        },
                    )

                    if was_created:
                        created += 1
                    else:
                        updated += 1

        self.stdout.write(self.style.SUCCESS(
            f"Mama-Lebza sync complete: {created} created, "
            f"{updated} updated, {copied} images copied."
        ))
        self.stdout.write(
            f"Mama-Lebza now has "
            f"{MenuItem.objects.filter(shop=shop).count()} menu items."
        )
