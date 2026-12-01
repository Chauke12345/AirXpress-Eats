from decimal import Decimal
from pathlib import Path
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orders.models import Shop, Category, MenuItem


MENU = {
    "Classic Beef Burger": [
        ("Cheese Beef Burger + Chips", "65.00", "menu_items/pandora_menu_images/food/burger-and-chips-1.jpg"),
        ("Burger with Pineapple & Bacon + Chips", "90.00", "menu_items/pandora_generated_menu_images_plain/burger_pineapple_bacon.jpg"),
        ("Cheddar Melt Beef Burger", "80.00", "menu_items/pandora_generated_menu_images_plain/beef_burger_cheddar_melt.jpg"),
        ("Rib Burger", "65.00", "menu_items/pandora_generated_menu_images_plain/rib_burger.jpg"),
        ("Vegetarian Burger with Cheese", "50.00", "menu_items/pandora_generated_menu_images_plain/vegetarian_burger.jpg"),
    ],
    "Classic Chicken Burger": [
        ("Chicken Burger with Cheese + Chips", "59.90", "menu_items/pandora_menu_images/food/burger-and-chips-2.jpg"),
        ("Chicken Burger with Pineapple & Bacon + Chips", "79.90", "menu_items/pandora_generated_menu_images_plain/chicken_burger_pineapple_bacon.jpg"),
        ("Chicken Burger Cheddar Melt + Chips", "65.90", "menu_items/pandora_generated_menu_images_plain/chicken_burger_cheddar_melt.jpg"),
    ],
    "Dagwood": [
        ("Beef Dagwood", "90.00", "menu_items/pandora_menu_images/food/dagwood-style-sandwich.jpg"),
    ],
    "Shawarma": [
        ("Chicken Shawarma with Chips", "70.00", "menu_items/pandora_generated_menu_images_plain/chicken_shawarma.jpg"),
        ("Beef Shawarma with Chips", "80.00", "menu_items/pandora_generated_menu_images_plain/beef_shawarma.jpg"),
    ],
    "Tramezzini": [
        ("Chicken Tramezzini with Chips", "75.00", "menu_items/pandora_menu_images/food/toasted-triangle-sandwiches.jpg"),
    ],
    "Wraps": [
        ("Chicken Wrap with Chips", "79.90", "menu_items/pandora_menu_images/food/chicken-wrap-and-chips.jpg"),
    ],
    "Slices": [
        ("3 Slices - Lettuce, Polony, Cheese & Egg", "30.00", "menu_items/pandora_menu_images/food/sandwich-slices-and-chips.jpg"),
        ("3 Slices - Lettuce, Ham, Cheese, Egg, Vienna & Russian", "60.00", "menu_items/pandora_menu_images/food/sandwich-slices-and-chips.jpg"),
        ("3 Slices - Lettuce, Ham, Cheese, Egg, Vienna, Russian & Beef Patty/Rib", "80.00", "menu_items/pandora_menu_images/food/sandwich-slices-and-chips.jpg"),
        ("3 Slices - Lettuce, Bacon, Cheese, Egg, Vienna, Russian, Rib & Beef Patty", "120.00", "menu_items/pandora_menu_images/food/sandwich-slices-and-chips.jpg"),
    ],
    "Drinks": [
        ("All Sir Juice 350ml", "30.00", "menu_items/pandora_generated_menu_images_plain/all_sir_juice_350ml.jpg"),
        ("Soft Drink 440ml", "16.00", "menu_items/pandora_generated_menu_images_plain/soft_drink_440ml.jpg"),
        ("Still Water", "12.00", "menu_items/pandora_generated_menu_images_plain/still_water.jpg"),
        ("Sparkling Water", "12.00", "menu_items/pandora_generated_menu_images_plain/sparkling_water.jpg"),
    ],
    "Extras": [
        ("Egg", "8.00", "menu_items/pandora_generated_menu_images_plain/extra_egg.jpg"),
        ("Bacon", "18.00", "menu_items/pandora_generated_menu_images_plain/extras_toppings.jpg"),
        ("Beef Patty", "30.00", "menu_items/pandora_generated_menu_images_plain/extras_toppings.jpg"),
        ("Chicken Patty", "30.00", "menu_items/pandora_generated_menu_images_plain/extras_toppings.jpg"),
        ("Rib Patty", "30.00", "menu_items/pandora_generated_menu_images_plain/rib_patty.jpg"),
        ("Cheese", "10.00", "menu_items/pandora_generated_menu_images_plain/extras_toppings.jpg"),
        ("Large Chips", "50.00", "menu_items/pandora_generated_menu_images_plain/large_chips.jpg"),
        ("Small Chips", "30.00", "menu_items/pandora_generated_menu_images_plain/small_chips.jpg"),
        ("Extra Russian", "28.00", "menu_items/pandora_generated_menu_images_plain/extra_russian.jpg"),
        ("Extra Vienna", "8.00", "menu_items/pandora_generated_menu_images_plain/extra_vienna.jpg"),
        ("Jalapeno", "6.00", "menu_items/pandora_generated_menu_images_plain/extra_jalapeno.jpg"),
        ("Extra Mushroom Sauce", "8.00", "menu_items/pandora_generated_menu_images_plain/extra_mushroom_sauce.jpg"),
    ],
}


class Command(BaseCommand):
    help = "Sync Pandora menu products and images only."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        project_root = Path(settings.BASE_DIR)
        asset_root = project_root / "pandora_railway_assets"
        media_root = Path(settings.MEDIA_ROOT)

        source_folders = [
            "menu_items/pandora_menu_images",
            "menu_items/pandora_generated_menu_images_plain",
        ]

        missing = []
        for folder in source_folders:
            source = asset_root / folder
            if not source.is_dir():
                missing.append(str(source))

        for items in MENU.values():
            for name, price, image_path in items:
                if not (asset_root / image_path).is_file():
                    missing.append(str(asset_root / image_path))

        if missing:
            raise CommandError("Missing Pandora assets:\n" + "\n".join(missing))

        try:
            shop = Shop.objects.get(slug="pandora")
        except Shop.DoesNotExist:
            raise CommandError("Shop with slug 'pandora' was not found.")

        categories = {}
        for category_name in MENU:
            try:
                categories[category_name] = Category.objects.get(
                    shop=shop, name=category_name
                )
            except Category.DoesNotExist:
                raise CommandError(
                    f"Pandora category is missing: {category_name}"
                )

        total = sum(len(items) for items in MENU.values())
        if total != 33:
            raise CommandError(f"Expected 33 products, found {total} in sync data.")

        if options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(
                f"DRY RUN OK: Pandora, {total} products, all image files and categories found. No changes made."
            ))
            return

        copied = 0
        for folder in source_folders:
            source = asset_root / folder
            destination = media_root / folder
            destination.mkdir(parents=True, exist_ok=True)
            for source_file in source.rglob("*"):
                if source_file.is_file():
                    relative = source_file.relative_to(source)
                    target = destination / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source_file, target)
                    copied += 1

        created = 0
        updated = 0
        with transaction.atomic():
            for category_order, (category_name, items) in enumerate(MENU.items(), start=1):
                category = categories[category_name]
                if category.display_order != category_order:
                    category.display_order = category_order
                    category.save(update_fields=["display_order"])

                for position, (name, price, image_path) in enumerate(items, start=1):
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
            f"Pandora sync complete: {created} created, {updated} updated, {copied} image files copied."
        ))
        self.stdout.write(
            f"Pandora now has {MenuItem.objects.filter(shop=shop).count()} menu items."
        )
