import json
from pathlib import Path
from datetime import time

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orders.models import Shop, ShopOperatingHours


# Local export slug -> exact production restaurant name.
SHOP_MATCHES = {
    "21st-sass-foodie": "21st-Sass-Foodie",
    "food-zone": "Food-Zone",
    "goodhope-restaurant": "Goodhope Restaurant",
    "ko-djyong": "Ko Dijong",
    "mama-lebza": "Mama-Lebza",
    "masuku-inc-catering-services": "Masuku Inc. Catering Services",
    "mozeka-sons-catering-services": "Mozeka & Sons Catering Services",
    "munchie-fellas": "Munchie Fellas",
    "ntimas-african-cuisine": "NTIMAS African Cuisine",
    "naledis-slay-takeaway": "Naledi's Slay & Takeaway",
    "pandora": "Pandora",
    "porangi-world": "Porangi World",
    "skop-sunday": "Skop-Sunday",
    "the-love-of-alex": "The Love of Alex",
    "vele-ns-catering": "Vele N'S Catering",
}


class Command(BaseCommand):
    help = "Safely sync verified restaurant operating hours."

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Apply changes. Without this option, only previews changes.",
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]

        data_file = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "restaurant_hours_transfer.json"
        )

        if not data_file.exists():
            raise CommandError(f"Schedule export not found: {data_file}")

        with data_file.open("r", encoding="utf-8-sig") as file:
            data = json.load(file)

        source_data = {item["slug"]: item for item in data}

        if len(source_data) != len(data):
            raise CommandError("Duplicate source slugs found in export.")

        if len(data) != 16 or sum(len(x["hours"]) for x in data) != 112:
            raise CommandError(
                "Export verification failed. Expected 16 restaurants and 112 records."
            )

        targets = []

        for source_slug, production_name in SHOP_MATCHES.items():
            source = source_data.get(source_slug)

            if source is None:
                raise CommandError(f"Missing source schedule: {source_slug}")

            matches = list(Shop.objects.filter(name=production_name))

            if len(matches) != 1:
                raise CommandError(
                    f"Expected one production shop named {production_name}; "
                    f"found {len(matches)}. No changes made."
                )

            shop = matches[0]
            existing_count = shop.operating_hours.count()

            if existing_count:
                raise CommandError(
                    f"{shop.name} already has {existing_count} schedule records. "
                    "No changes made; existing schedules will not be overwritten."
                )

            hours = source["hours"]

            if len(hours) != 7:
                raise CommandError(
                    f"{source['name']} must have exactly seven weekday records."
                )

            weekdays = [item["weekday"] for item in hours]

            if sorted(weekdays) != list(range(7)):
                raise CommandError(
                    f"{source['name']} has missing or duplicate weekdays."
                )

            for item in hours:
                closed = item["is_closed"]

                if closed:
                    if any(item[field] is not None for field in (
                        "opening_time", "last_order_time", "closing_time"
                    )):
                        raise CommandError(
                            f"Closed-day times are invalid for {source['name']}."
                        )
                else:
                    opening = time.fromisoformat(item["opening_time"])
                    last_order = time.fromisoformat(item["last_order_time"])
                    closing = time.fromisoformat(item["closing_time"])

                    if not opening < last_order <= closing:
                        raise CommandError(
                            f"Invalid times for {source['name']}, "
                            f"weekday {item['weekday']}."
                        )

            targets.append((shop, source))

        self.stdout.write(self.style.WARNING(
            "PRODUCTION HOURS SYNC — "
            + ("APPLY MODE" if apply_changes else "DRY RUN")
        ))

        self.stdout.write(
            f"Restaurants matched: {len(targets)}"
        )
        self.stdout.write(
            "Schedule records to create: "
            f"{sum(len(source['hours']) for _, source in targets)}"
        )
        self.stdout.write("Kota-in: protected")
        self.stdout.write("Mike-kitchen: protected")
        self.stdout.write("KhomboKate Kota Inn: skipped (not in production)")

        for shop, source in targets:
            self.stdout.write(f"  {shop.name}: 7 records, currently empty")

        if not apply_changes:
            self.stdout.write(self.style.SUCCESS(
                "\nDry run complete. No database changes were made. "
                "Use --apply only after reviewing this report."
            ))
            return

        with transaction.atomic():
            for shop, source in targets:
                # Recheck inside the transaction before creating records.
                if shop.operating_hours.exists():
                    raise CommandError(
                        f"{shop.name} gained schedule records during the sync. "
                        "Transaction cancelled."
                    )

                records = []

                for item in source["hours"]:
                    records.append(
                        ShopOperatingHours(
                            shop=shop,
                            weekday=item["weekday"],
                            is_closed=item["is_closed"],
                            opening_time=(
                                time.fromisoformat(item["opening_time"])
                                if item["opening_time"] else None
                            ),
                            last_order_time=(
                                time.fromisoformat(item["last_order_time"])
                                if item["last_order_time"] else None
                            ),
                            closing_time=(
                                time.fromisoformat(item["closing_time"])
                                if item["closing_time"] else None
                            ),
                        )
                    )

                ShopOperatingHours.objects.bulk_create(records)

                if not shop.operating_hours_enabled:
                    shop.operating_hours_enabled = True
                    shop.save(update_fields=["operating_hours_enabled"])

        self.stdout.write(self.style.SUCCESS(
            "\nSync complete. 15 restaurants and 105 schedule records applied."
        ))
