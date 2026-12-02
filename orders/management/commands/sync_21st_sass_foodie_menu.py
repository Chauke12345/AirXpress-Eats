from decimal import Decimal
from pathlib import Path
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orders.models import Shop, Category, MenuItem


# Prices below are the restaurant's original menu prices.
# AirXpress Eats applies its existing customer markup separately.
MENU = {
    "Weekly Meals": [
        ("Monday - Malana Mix", "80.00",
         "Malana mix served with pap, spinach, salsa and cabbage.", "sass_monday_malana.webp"),
        ("Tuesday - Beef Stew", "90.00",
         "Beef stew served with rice or pap, green salad and potato salad.", "sass_tuesday_beef_stew.webp"),
        ("Wednesday - Ox Liver", "80.00",
         "Ox liver with pap, salsa, chakalaka and coleslaw.", "sass_wednesday_ox_liver.webp"),
        ("Thursday - Chicken Stew", "85.00",
         "Chicken stew served with steam bread, beet salad and chakalaka.", "sass_thursday_chicken_stew.webp"),
        ("Friday - Mix Grill", "120.00",
         "Mix grill with steak, wors and a wing, served with rice or pap, potato salad, salsa and chakalaka.",
         "sass_mixed_meat_platter.webp"),
    ],
    "Wraps & Dagwood": [
        ("Chicken Wrap", "110.00",
         "Chicken breast, lettuce, cheese, coleslaw and avo (seasonal).",
         "sass_wrap.webp"),
        ("Beef Wrap", "120.00",
         "Beef strips with cheese, lettuce and stir-fry vegetables; avo (seasonal).",
         "sass_wrap.webp"),
        ("Sass Foodie Dagwood", "130.00",
         "Steak, chicken breast, cheese, polony, Russian, lettuce.",
         "sass_dagwood.webp"),
    ],
    "Wings & Seafood": [
        ("Deep Fried or Fried Wings", "70.00",
         "Served with chips.", "sass_chicken_wings_chips.webp"),
        ("Silver Fish", "200.00",
         "Served with corn and chips.", "sass_wings_platter.webp"),
    ],
    "Kota / Sly Menu": [
        ("Sass 1", "30.00", "Russian, polony, egg and chips.", "sass_kota_1.webp"),
        ("Sass 2", "35.00", "Russian, polony, egg, cheese and chips.", "sass_kota_2.webp"),
        ("Sass 3", "60.00",
         "Russian, polony, egg, cheese, special Vienna and chips.", "sass_kota_3.webp"),
        ("Sass 4", "75.00",
         "Russian, polony, egg, cheese, special Vienna, chicken breast and chips.", "sass_kota_4.webp"),
    ],
}


class Command(BaseCommand):
    help = "Sync 21st Sass Foodie categories, menu items and supplied food images."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        project_root = Path(settings.BASE_DIR)
        asset_root = (
            project_root
            / "21st_sass_foodie_railway_assets"
            / "menu_items"
            / "21st_sass_foodie_images"
        )
        media_root = Path(settings.MEDIA_ROOT)

        total = sum(len(items) for items in MENU.values())
        if len(MENU) != 4 or total != 14:
            raise CommandError(
                f"Expected 4 categories and 14 items; found {len(MENU)} and {total}."
            )

        required_images = sorted({
            image for items in MENU.values()
            for _, _, _, image in items if image
        })
        missing = [
            str(asset_root / filename)
            for filename in required_images
            if not (asset_root / filename).is_file()
        ]
        if missing:
            raise CommandError(
                "Missing 21st Sass Foodie images:\n" + "\n".join(missing)
            )

        try:
            shop = Shop.objects.get(slug="21st-sass-foodie")
        except Shop.DoesNotExist:
            raise CommandError("21st Sass Foodie shop was not found.")

        if options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(
                f"DRY RUN OK: {shop.name} (ID {shop.id}), "
                f"{len(MENU)} categories, {total} products and "
                f"all {len(required_images)} supplied food images found. "
                "No changes made."
            ))
            return

        destination = (
            media_root / "menu_items" / "21st_sass_foodie_images"
        )
        destination.mkdir(parents=True, exist_ok=True)

        copied = 0
        for filename in required_images:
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

                for position, (name, price, description, filename) in enumerate(
                    items, start=1
                ):
                    image_path = (
                        f"menu_items/21st_sass_foodie_images/{filename}"
                        if filename else ""
                    )
                    item, was_created = MenuItem.objects.update_or_create(
                        shop=shop,
                        category=category,
                        name=name,
                        defaults={
                            "description": description,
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
            f"21st Sass Foodie sync complete: {created} created, "
            f"{updated} updated, {copied} food images copied."
        ))
        self.stdout.write(
            f"21st Sass Foodie now has "
            f"{MenuItem.objects.filter(shop=shop).count()} menu items."
        )
