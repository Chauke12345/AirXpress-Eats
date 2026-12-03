from datetime import datetime, timedelta, date, time

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orders.models import Shop, ShopOperatingHours


SCHEDULES = {
    "mozeka-sons-catering-services": ({0, 2, 4, 6}, "11:30", "19:00"),
    "masuku-inc-catering-services": (set(range(7)), "10:30", "19:00"),
    "ko-djyong": (set(range(7)), "11:30", "19:00"),
    "vele-ns-catering": (set(range(6)), "10:30", "20:00"),
    "porangi-world": (set(range(7)), "12:30", "19:00"),
    "ntimas-african-cuisine": ({0}, "11:30", "19:00"),
    "munchie-fellas": (set(range(7)), "11:30", "19:30"),
    "goodhope-restaurant": (set(range(6)), "10:30", "19:00"),
    "food-zone": (set(range(7)), "11:30", "17:00"),
    "naledis-slay-takeaway": (set(range(7)), "10:30", "19:00"),
    "skop-sunday": ({6}, "09:30", "17:00"),
    "the-love-of-alex": (set(range(7)), "11:00", "19:00"),
    "21st-sass-foodie": (set(range(6)), "10:30", "19:00"),
    "mama-lebza": (set(range(7)), "10:30", "19:00"),
}


class Command(BaseCommand):
    help = "Configure operating hours for the 14 specified AirXpress Eats shops."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview the changes without saving them.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        shops = {}
        missing = []

        for slug in SCHEDULES:
            shop = Shop.objects.filter(slug=slug).first()
            if shop is None:
                missing.append(slug)
            else:
                shops[slug] = shop

        if missing:
            raise CommandError(
                "No changes made. These shop slugs were not found: "
                + ", ".join(missing)
            )

        if len(shops) != 14:
            raise CommandError("Expected exactly 14 shops. No changes made.")

        action = "DRY RUN - no changes saved" if dry_run else "Applying schedules"
        self.stdout.write(self.style.WARNING(action))

        with transaction.atomic():
            for slug, (open_days, opening_text, closing_text) in SCHEDULES.items():
                shop = shops[slug]
                opening = time.fromisoformat(opening_text)
                closing = time.fromisoformat(closing_text)
                last_order = (
                    datetime.combine(date.today(), closing)
                    - timedelta(minutes=30)
                ).time()

                self.stdout.write(f"\n{shop.name} ({slug})")

                for weekday in range(7):
                    closed = weekday not in open_days

                    if not dry_run:
                        ShopOperatingHours.objects.update_or_create(
                            shop=shop,
                            weekday=weekday,
                            defaults={
                                "is_closed": closed,
                                "opening_time": None if closed else opening,
                                "last_order_time": None if closed else last_order,
                                "closing_time": None if closed else closing,
                            },
                        )

                    day_name = (
                        "Monday", "Tuesday", "Wednesday", "Thursday",
                        "Friday", "Saturday", "Sunday"
                    )[weekday]

                    if closed:
                        self.stdout.write(f"  {day_name}: CLOSED")
                    else:
                        self.stdout.write(
                            f"  {day_name}: {opening} - "
                            f"last order {last_order} - closes {closing}"
                        )

                if not dry_run:
                    shop.operating_hours_enabled = True
                    shop.save(update_fields=["operating_hours_enabled"])

        if dry_run:
            self.stdout.write(
                self.style.SUCCESS("\nPreview complete. No database changes made.")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("\nAll 14 restaurant schedules applied.")
            )
