from pathlib import Path
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from orders.models import Shop, Category, MenuItem

SHOP_NAME = "KhomboKate Kota Inn"
SLUG = "khombokate-kota-inn"
LOGO = "shop_logos/IMG-20261124-WA0010.jpg"

categories = ["Kota Burger", "Kota Mince", "Burger Roll"]

items = [
    ("Kota Burger", "Burger, Cheese, Egg, Lettuce & Tomato", "29.00", "IMG-20261124-WA0009_edit_97426545481374.jpg"),
    ("Kota Burger", "Burger with Chips", "35.00", "IMG-20261124-WA0009_edit_97426545481374.jpg"),
    ("Kota Burger", "Double Burger, 2 Cheese & 2 Eggs", "50.00", "IMG-20261124-WA0012_edit_97400237692582.jpg"),
    ("Kota Burger", "Double Burger, 2 Cheese, 2 Eggs & Chips", "60.00", "IMG-20261124-WA0012_edit_97400237692582.jpg"),
    ("Kota Mince", "Kota Mince Plain", "25.00", "IMG-20261124-WA0013_edit_97412915765338.jpg"),
    ("Kota Mince", "Kota Mince with Cheese", "28.00", "IMG-20261124-WA0013_edit_97412915765338.jpg"),
    ("Kota Mince", "Kota Mince with Cheese & Eggs", "34.00", "IMG-20261124-WA0013_edit_97412915765338.jpg"),
    ("Kota Mince", "Kota Mince with 2 Cheese & 2 Eggs", "39.00", "IMG-20261124-WA0013_edit_97412915765338.jpg"),
    ("Kota Mince", "Kota Mince, Burger, Cheese & Egg", "42.00", "IMG-20261124-WA0013_edit_97412915765338.jpg"),
    ("Burger Roll", "Burger Roll with Side Chips", "70.00", "IMG-20261124-WA0012_edit_97400237692582.jpg"),
]

with transaction.atomic():
    shop, created = Shop.objects.get_or_create(
        slug=SLUG,
        defaults={
            "name": SHOP_NAME,
            "phone_number": "+27 60 179 3473",
            "whatsapp_number": "+27 60 179 3473",
            "address": "32 16th Ave, Alexandra, Johannesburg, 2090",
            "logo": LOGO,
            "is_active": True,
            "operating_hours_enabled": False,
            "online_ordering_paused": False,
        },
    )

    if not created:
        raise RuntimeError(
            f"Shop already exists: {shop.name} (ID {shop.id}). "
            "No menu changes were made."
        )

    category_map = {}
    for index, name in enumerate(categories, start=1):
        category, _ = Category.objects.get_or_create(
            shop=shop,
            name=name,
            defaults={"display_order": index, "is_active": True},
        )
        category_map[name] = category

    for index, (category_name, name, price, image_name) in enumerate(items, start=1):
        image_path = f"menu_items/khombokate_kota_inn/{image_name}"
        full_path = Path(settings.MEDIA_ROOT) / image_path

        if not full_path.is_file():
            raise FileNotFoundError(f"Missing menu image: {full_path}")

        MenuItem.objects.create(
            shop=shop,
            category=category_map[category_name],
            name=name,
            price=Decimal(price),
            pricing_type="fixed",
            image=image_path,
            is_available=True,
            display_order=index,
        )

print("SHOP CREATED:", shop.name, "ID:", shop.id)
print("SLUG:", shop.slug)
print("MENU ITEMS:", shop.menu_items.count())
print("CATEGORIES:", len(category_map))
