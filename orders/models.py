from decimal import Decimal
import uuid

from django.contrib.auth.models import User
from django.db import models


# =========================================================
# SHOP / TENANT
# =========================================================

class Shop(models.Model):

    name = models.CharField(
        max_length=150
    )

    logo = models.ImageField(
        upload_to="shop_logos/",
        blank=True,
        null=True,
    )

    # Unique tenant identifier used in URLs.
    # Example:
    # Example shop URL pattern
    slug = models.SlugField(
        max_length=160,
        unique=True,
        null=True,
        blank=True,
    )

    phone_number = models.CharField(
        max_length=20
    )
    whatsapp_number = models.CharField(
        max_length=20
    )

    address = models.TextField(
        blank=True
    )

    location = models.CharField(
        max_length=150,
        blank=True
    )

    
    # Exact map coordinates used for delivery routing.
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(
        default=True
    )

    # Enable automatic restaurant operating-hours enforcement.
    operating_hours_enabled = models.BooleanField(default=False)
    online_ordering_paused = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    # Shop banking details for verified weekly payouts.
    bank_name = models.CharField(max_length=100, blank=True)
    account_holder_name = models.CharField(max_length=150, blank=True)
    account_number = models.CharField(max_length=50, blank=True)
    account_type = models.CharField(max_length=30, blank=True)
    branch_code = models.CharField(max_length=20, blank=True)

    banking_status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending Verification"),
            ("verified", "Verified"),
            ("rejected", "Rejected"),
        ],
        default="pending",
    )

    def get_ordering_status(self, at=None):
        """
        Check whether this shop may accept orders.
        Special-date hours override weekly hours.
        All times use the configured South African local timezone.
        """
        from django.utils import timezone

        if self.online_ordering_paused:
            return False, "This restaurant has temporarily paused online ordering."

        if not self.operating_hours_enabled:
            return True, ""

        local_now = timezone.localtime(at) if at else timezone.localtime()
        current_date = local_now.date()
        current_time = local_now.time().replace(tzinfo=None, microsecond=0)

        special = self.special_operating_hours.filter(
            date=current_date
        ).first()

        if special:
            if special.is_closed:
                return False, "This restaurant is closed today."

            opening = special.opening_time
            last_order = special.last_order_time
            closing = special.closing_time
        else:
            schedule = self.operating_hours.filter(
                weekday=current_date.weekday()
            ).first()

            if not schedule:
                return False, "This restaurant has not configured its hours for today."

            if schedule.is_closed:
                return False, "This restaurant is closed today."

            opening = schedule.opening_time
            last_order = schedule.last_order_time
            closing = schedule.closing_time

        if not opening or not last_order or not closing:
            return False, "This restaurant's opening, last-order and closing times are not fully configured."

        if not (opening < last_order <= closing):
            return False, "This restaurant's operating hours need to be corrected by its manager."

        if current_time < opening:
            return False, f"This restaurant starts accepting orders at {opening.strftime('%H:%M')}."

        if current_time >= last_order:
            return False, f"This restaurant stopped accepting orders at {last_order.strftime('%H:%M')}."

        if current_time >= closing:
            return False, f"This restaurant closed at {closing.strftime('%H:%M')}."

        return True, "This restaurant is accepting orders."

    def __str__(self):
        return self.name


# =========================================================
# STAFF PROFILE
# =========================================================

class StaffProfile(models.Model):

    ROLE_CHOICES = [
        (
            "owner",
            "Owner",
        ),
        (
            "manager",
            "Manager",
        ),
        (
            "staff",
            "Staff",
        ),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )

    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="staff_profiles",
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="staff",
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"{self.shop.name} - "
            f"{self.get_role_display()}"
        )


# =========================================================`r`n# DRIVER`r`n# =========================================================
# =========================================================
# DRIVER
# =========================================================

class Driver(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="driver_profile",
    )

    name = models.CharField(
        max_length=100
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
        default="",
    )
    photo = models.ImageField(
        upload_to="drivers/",
        blank=True,
        null=True,
    )

    driver_license = models.FileField(
        upload_to="driver_licenses/",
        blank=True,
        null=True,
    )

    license_verification_status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending Verification"),
            ("verified", "Verified"),
            ("rejected", "Rejected"),
        ],
        default="pending",
    )

    airxpress_verified = models.BooleanField(
        default=False,
    )
    vehicle_make_model = models.CharField(
        max_length=100,
        blank=True,
    )

    vehicle_colour = models.CharField(
        max_length=50,
        blank=True,
    )

    vehicle_registration = models.CharField(
        max_length=20,
        blank=True,
    )

    bank_name = models.CharField(
        max_length=100,
        blank=True,
    )

    account_holder_name = models.CharField(
        max_length=150,
        blank=True,
    )

    account_number = models.CharField(
        max_length=50,
        blank=True,
    )

    account_type = models.CharField(
        max_length=50,
        blank=True,
    )

    physical_address = models.TextField(
        blank=True,
        default="",
        help_text="Driver physical address obtained from banking information.",
    )
    branch_code = models.CharField(
        max_length=20,
        blank=True,
    )

    banking_status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending Verification"),
            ("verified", "Verified"),
        ],
        default="pending",
    )
    profile_details_locked = models.BooleanField(
        default=False,
        help_text="Locks personal and vehicle details after driver submission.",
    )

    banking_details_locked = models.BooleanField(
        default=False,
        help_text="Locks banking details after driver submission or owner verification.",
    )


    is_available = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name


# =========================================================
# CUSTOMER PROFILE
# =========================================================

class CustomerProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="customer_profile",
    )

    must_change_password = models.BooleanField(
        default=False,
        help_text="Require the customer to change their temporary password at next login.",
    )
    whatsapp_number = models.CharField(
        max_length=20,
        blank=True,
    )

    last_delivery_address = models.TextField(
        blank=True,
        default="",
        help_text="Customer's most recently verified delivery address.",
    )

    bank_name = models.CharField(
        max_length=100,
        blank=True,
    )

    account_holder_name = models.CharField(
        max_length=150,
        blank=True,
    )

    account_number = models.CharField(
        max_length=50,
        blank=True,
    )

    account_type = models.CharField(
        max_length=30,
        blank=True,
    )

    physical_address = models.TextField(
        blank=True,
        default="",
        help_text="Driver physical address obtained from banking information.",
    )
    branch_code = models.CharField(
        max_length=20,
        blank=True,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.user.username

# =========================================================
# CUSTOMER SAVED CART
# =========================================================

class CustomerCart(models.Model):
    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="saved_carts",
    )
    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="saved_customer_carts",
    )
    items = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reminder_1_sent_at = models.DateTimeField(null=True, blank=True)
    reminder_2_sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "shop"],
                condition=models.Q(is_active=True),
                name="unique_active_customer_shop_cart",
            ),
        ]

    def __str__(self):
        return f"Cart - {self.customer.username} - {self.shop.name}"

# =========================================================
# MENU CATEGORY
# =========================================================

class Category(models.Model):

    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="categories"
    )

    name = models.CharField(
        max_length=100
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    is_active = models.BooleanField(
        default=True
    )

    def __str__(self):
        return f"{self.name} - {self.shop.name}"

    class Meta:
        ordering = [
            "display_order",
            "name",
        ]

        verbose_name_plural = "Categories"


# =========================================================
# MENU ITEM
# =========================================================

class MenuItem(models.Model):

    PRICING_TYPES = [
        (
            "amount",
            "Customer Enters Amount",
        ),
        (
            "fixed",
            "Fixed Price",
        ),
    ]

    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="menu_items"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="menu_items"
    )

    HOMEPAGE_CATEGORY_CHOICES = [
        ("popular", "Popular Picks"),
        ("main_meals", "Main Meals"),
        ("burgers", "Burgers"),
        ("chicken", "Chicken"),
        ("meat_braai", "Meat & Braai"),
        ("sides", "Sides"),
        ("drinks", "Drinks"),
        ("desserts", "Desserts"),
        ("groceries", "Groceries"),
    ]

    is_homepage_featured = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Show this item in the Popular Picks section on the public homepage.",
    )

    homepage_category = models.CharField(
        max_length=30,
        choices=HOMEPAGE_CATEGORY_CHOICES,
        blank=True,
        default="",
        db_index=True,
        help_text="Optional shared category used to group this item on the public homepage.",
    )

    name = models.CharField(
        max_length=150
    )

    description = models.TextField(
        blank=True
    )

    pricing_type = models.CharField(
        max_length=20,
        choices=PRICING_TYPES,
        default="amount"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    image = models.ImageField(
        upload_to="menu_items/",
        blank=True,
        null=True
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    is_available = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.name} - {self.shop.name}"

    class Meta:
        ordering = [
            "display_order",
            "name",
        ]


# =========================================================
# CUSTOMER ORDER
# =========================================================

class Order(models.Model):

    ORDER_TYPES = [
        (
            "delivery",
            "Delivery",
        ),
    ]

    # How the order entered the system.
    ORDER_SOURCE_CHOICES = [
        (
            "online",
            "Online",
        ),
    ]

    PRICING_VERSION_CHOICES = [
        ("legacy", "Legacy pricing"),
        ("markup_25_v1", "25% markup; shop receives original price"),
    ]
    STATUS_CHOICES = [
        (
            "new",
            "Order Received",
        ),
        (
            "preparing",
            "Preparing Order",
        ),
        (
            "ready",
            "Ready for Delivery",
        ),
        (
            "driver_assigned",
            "Driver Assigned",
        ),
        (
            "picked_up",
            "Picked Up",
        ),
        (
            "delivered",
            "Delivered",
        ),
        (
            "collected",
            "Completed",
        ),
        (
            "cancelled",
            "Cancelled",
        ),
    ]

    PAYMENT_STATUS = [
        (
            "pending",
            "Payment Pending",
        ),
        (
            "paid",
            "Paid",
        ),
        (
            "failed",
            "Payment Failed",
        ),
        (
            "refunded",
            "Refunded",
        ),
    ]

    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="orders"
    )
    driver = models.ForeignKey(
        Driver,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders"
    )

    
    driver_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    driver_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    driver_location_updated_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    customer_account = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="airxpress_orders",
    )

    customer_name = models.CharField(
        max_length=150
    )

    
    # Secure delivery QR token; valid until used or the order is cancelled.
    delivery_qr_token = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        db_index=True,
    )
    tracking_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
    )
    whatsapp_number = models.CharField(
        max_length=20,
        blank=True
    )

    # Timestamp for single-use customer QR verification.
    delivery_qr_verified_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )
    # Customer delivery OTP verification.
    delivery_otp_hash = models.CharField(
        max_length=64,
        blank=True,
        default="",
    )

    delivery_otp_expires_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    delivery_otp_attempts = models.PositiveSmallIntegerField(
        default=0,
    )

    delivery_otp_verified_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    delivery_address = models.TextField(
        blank=True
    )

    # Merchant pickup details captured when the order is created.
    pickup_address = models.TextField(
        blank=True,
        default=""
    )

    pickup_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    pickup_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )
    
    customer_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    customer_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )
    # Where the customer is ordering from.
    order_type = models.CharField(
        max_length=20,
        choices=ORDER_TYPES
    )

    # How the order entered the system.
    order_source = models.CharField(
        max_length=20,
        choices=ORDER_SOURCE_CHOICES,
        default="online"
    )

    pricing_version = models.CharField(
        max_length=24,
        choices=PRICING_VERSION_CHOICES,
        default="legacy",
    )

    # Current progress of the order.
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="new"
    )

    # Total amount requested by the customer.
    estimated_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    # Delivery fee activated when the order is picked up.
    delivery_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    # Delivery distance recorded when the order is picked up.
    delivery_distance_km = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=Decimal("0.00")
    )

    # Final amount confirmed by the tenant/shop.
    final_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Legacy internal service-charge field retained for compatibility.
    # Current checkout sets this to zero; the 25% food markup is included
    # in customer-facing item prices.
    platform_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    # Driver payout snapshot calculated when the order is created.
    # Current delivery settings use a 50% share; historical order values
    # remain unchanged.
    driver_payout = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    # Whether the tenant has settled the
    # AirXpress service charge.
    platform_fee_paid = models.BooleanField(
        default=False
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="pending"
    )

    # Payment provider used for this order.
    payment_provider = models.CharField(
        max_length=30,
        default="yoco",
        blank=True
    )

    # Unique payment reference from the payment provider.
    payment_reference = models.CharField(
        max_length=100,
        blank=True
    )

    # Recorded only after the provider confirms payment.
    payment_paid_at = models.DateTimeField(
        null=True,
        blank=True
    )

    notes = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"Order #{self.id} - "
            f"{self.customer_name} - "
            f"{self.shop.name}"
        )


# =========================================================
# ORDER ITEM
# =========================================================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.PROTECT
    )

    # Original food amount belonging to the shop,
    # excluding the AirXpress markup.
    shop_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # Amount the customer wants to spend
    # on this specific product.
    requested_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    # Amount confirmed by the tenant/shop
    # after the product has been prepared/weighed.
    final_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Used for fixed-price items.
    quantity = models.PositiveIntegerField(
        default=1
    )

    # Price per fixed-price item at the time
    # the customer placed the order.
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Snapshot of extras selected when the customer ordered.
    extras = models.JSONField(
        default=list,
        blank=True,
    )

    def __str__(self):
        return (
            f"{self.menu_item.name} - "
            f"R{self.requested_amount} - "
            f"Order #{self.order.id}"
        )


# =========================================================
# ORDER STATUS HISTORY
# =========================================================

class OrderStatusHistory(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="status_history"
    )

    status = models.CharField(
        max_length=20,
        choices=Order.STATUS_CHOICES
    )

    notes = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = [
            "created_at",
        ]

        verbose_name_plural = (
            "Order status histories"
        )

    def __str__(self):
        return (
            f"Order #{self.order.id} - "
            f"{self.get_status_display()}"
        )


class CustomerNotification(models.Model):
    NOTIFICATION_TYPES = [
        ("order_update", "Order Update"),
        ("payment_update", "Payment Update"),
        ("cart_reminder", "Cart Reminder"),
        ("general", "General"),
    ]

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="customer_notifications",
    )

    order = models.ForeignKey(
        "Order",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customer_notifications",
    )

    status_history = models.OneToOneField(
        "OrderStatusHistory",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customer_notification",
    )

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES,
        default="general",
    )

    title = models.CharField(max_length=150)
    message = models.TextField()
    target_url = models.CharField(max_length=500, blank=True, default="")
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["customer", "is_read"],
                name="cust_notif_unread_idx",
            ),
            models.Index(
                fields=["customer", "-created_at"],
                name="cust_notif_date_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.customer.username}"



class CustomerPushSubscription(models.Model):
    """Browser push subscriptions belonging to customer accounts."""

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="customer_push_subscriptions",
    )
    endpoint = models.TextField(unique=True)
    p256dh = models.TextField()
    auth = models.TextField()
    user_agent = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Push subscription - {self.customer.username}"

class DeliveryPricing(models.Model):

    shop = models.OneToOneField(
        Shop,
        on_delete=models.CASCADE,
        related_name="delivery_pricing",
    )

    max_radius_km = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("12.00"),
    )

    driver_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("50.00"),
    )

    service_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("15.00"),
    )

    business_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("45.00"),
    )

    def __str__(self):
        return f"{self.shop.name} - Delivery Pricing"

class DeliveryRate(models.Model):

    delivery_pricing = models.ForeignKey(
        DeliveryPricing,
        on_delete=models.CASCADE,
        related_name="rates",
    )

    max_distance_km = models.DecimalField(
        max_digits=5,
        decimal_places=2,
    )

    delivery_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    class Meta:
        ordering = ["max_distance_km"]

    def __str__(self):
        return (
            f"{self.delivery_pricing.shop.name} - "
            f"{self.max_distance_km} km - "
            f"R{self.delivery_fee}"
        )

class ShopSubscriptionPayment(models.Model):
    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="subscription_payments",
    )

    year = models.PositiveIntegerField()
    month = models.PositiveSmallIntegerField()

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("500.00"),
    )

    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["shop", "year", "month"],
                name="unique_shop_monthly_subscription",
            )
        ]
        ordering = ["-year", "-month", "shop__name"]

    def __str__(self):
        return (
            f"{self.shop.name} - "
            f"{self.year}-{self.month:02d} - "
            f"R{self.amount}"
        )















# =========================================================
# DRIVER PAYOUT
# =========================================================

class DriverPayout(models.Model):

    STATUS_CHOICES = [
        (
            "pending",
            "Pending",
        ),
        (
            "paid",
            "Paid",
        ),
    ]

    driver = models.ForeignKey(
        Driver,
        on_delete=models.CASCADE,
        related_name="payouts",
    )

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="driver_payout_record",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    payment_reference = models.CharField(
        max_length=100,
        blank=True,
    )

    payment_notes = models.TextField(
        blank=True,
    )

    statement_number = models.CharField(
        max_length=50,
        blank=True,
        unique=True,
        null=True,
    )

    batch = models.ForeignKey(
        "DriverPayoutBatch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="payouts",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def __str__(self):
        return (
            f"Driver Payout - "
            f"Order #{self.order.id} - "
            f"{self.driver.name} - "
            f"R{self.amount}"
        )


# =========================================================
# WEEKLY DRIVER PAYOUT BATCH
# =========================================================

class DriverPayoutBatch(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
    ]

    driver = models.ForeignKey(
        Driver,
        on_delete=models.PROTECT,
        related_name="payout_batches",
    )

    week_start = models.DateField()
    week_end = models.DateField()

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    payment_reference = models.CharField(
        max_length=100,
        blank=True,
    )

    payment_notes = models.TextField(
        blank=True,
    )

    statement_number = models.CharField(
        max_length=50,
        unique=True,
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-week_start", "driver__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["driver", "week_start", "week_end"],
                name="unique_driver_weekly_payout_batch",
            ),
        ]

    def __str__(self):
        return (
            f"Weekly payout - {self.driver.name} - "
            f"{self.week_start} to {self.week_end}"
        )

# =========================================================
# DELIVERY REQUEST
# =========================================================

class DeliveryRequest(models.Model):

    STATUS_CHOICES = [
        (
            "pending",
            "Pending",
        ),
        (
            "accepted",
            "Accepted",
        ),
        (
            "declined",
            "Declined",
        ),
        (
            "expired",
            "Expired",
        ),
    ]

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="delivery_requests",
    )

    driver = models.ForeignKey(
        Driver,
        on_delete=models.CASCADE,
        related_name="delivery_requests",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    responded_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    def __str__(self):
        return (
            f"Delivery Request - "
            f"Order #{self.order.id} - "
            f"{self.driver.name} - "
            f"{self.status}"
        )







# =========================================================
# DRIVER WEB PUSH SUBSCRIPTIONS
# =========================================================

class DriverPushSubscription(models.Model):
    driver = models.ForeignKey(
        Driver,
        on_delete=models.CASCADE,
        related_name="push_subscriptions",
    )
    endpoint = models.TextField(unique=True)
    p256dh = models.TextField()
    auth = models.TextField()
    user_agent = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Push subscription - {self.driver.name}"


# =========================================================
# CUSTOMER REVIEW
# =========================================================

class OrderReview(models.Model):

    RATING_CHOICES = [
        (1, "1 Star"),
        (2, "2 Stars"),
        (3, "3 Stars"),
        (4, "4 Stars"),
        (5, "5 Stars"),
    ]

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="review",
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="order_reviews",
    )

    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="reviews",
    )

    driver = models.ForeignKey(
        Driver,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
    )

    overall_rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
    )

    food_rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
    )

    delivery_rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
    )

    comment = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def __str__(self):
        return (
            f"Review - Order #{self.order.id} - "
            f"{self.overall_rating}/5"
        )



# =========================================================
# SHOP PAYOUTS AND WEEKLY BATCHES
# =========================================================

class ShopPayoutBatch(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
    ]

    shop = models.ForeignKey(
        Shop,
        on_delete=models.PROTECT,
        related_name="payout_batches",
    )
    week_start = models.DateField()
    week_end = models.DateField()
    total_food_sales = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    total_commission = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending"
    )
    payment_reference = models.CharField(max_length=100, blank=True)
    payment_notes = models.TextField(blank=True)
    statement_number = models.CharField(max_length=50, unique=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-week_start", "shop__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["shop", "week_start", "week_end"],
                name="unique_shop_weekly_payout_batch",
            ),
        ]

    def __str__(self):
        return f"{self.shop.name} - {self.week_start} to {self.week_end}"


class ShopPayout(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
    ]

    shop = models.ForeignKey(
        Shop,
        on_delete=models.PROTECT,
        related_name="payouts",
    )
    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name="shop_payout_record",
    )
    food_sales = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    commission = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending"
    )
    payment_reference = models.CharField(max_length=100, blank=True)
    payment_notes = models.TextField(blank=True)
    statement_number = models.CharField(
        max_length=50, unique=True, null=True, blank=True
    )
    batch = models.ForeignKey(
        ShopPayoutBatch,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="payouts",
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.shop.name} - Order #{self.order_id} - R{self.amount}"
from django.utils import timezone


class SupportTicket(models.Model):
    CATEGORY_CHOICES = [
        ("technical", "Technical Support"),
        ("operations", "Operations Support"),
        ("general", "General Enquiry"),
    ]

    PRIORITY_CHOICES = [
        ("normal", "Normal"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    STATUS_CHOICES = [
        ("open", "Open"),
        ("in_progress", "In Progress"),
        ("resolved", "Resolved"),
    ]

    reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )
    customer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="airxpress_support_tickets",
    )
    customer_name = models.CharField(max_length=150, blank=True)
    customer_phone = models.CharField(max_length=30, blank=True)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="general",
    )
    subject = models.CharField(max_length=200)
    description = models.TextField()
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="normal",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="open",
    )
    assigned_team = models.CharField(max_length=30, default="operations")
    requires_escalation = models.BooleanField(default=False)
    escalation_notes = models.TextField(blank=True)
    staff_notes = models.TextField(blank=True)
    customer_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.status == "resolved" and self.resolved_at is None:
            self.resolved_at = timezone.now()
        elif self.status != "resolved":
            self.resolved_at = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Support #{str(self.reference)[:8]} - {self.subject}"

# =========================================================
# CUSTOMER REFUND REQUEST
# =========================================================

class RefundRequest(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending Review"),
        ("under_review", "Under Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("paid", "Refund Paid"),
    ]

    reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name="refund_requests",
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="airxpress_refund_requests",
    )

    reason = models.TextField()

    requested_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        db_index=True,
    )

    staff_notes = models.TextField(blank=True)

    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_airxpress_refunds",
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    notification_sent_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    notification_sent_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_airxpress_refund_notifications",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Refund {str(self.reference)[:8]} - Order #{self.order_id}"



# =========================================================
# REFUND AUDIT LOG
# =========================================================

class RefundAuditLog(models.Model):
    EVENT_CHOICES = [
        ("status_changed", "Status Changed"),
        ("notification_recorded", "Notification Recorded"),
        ("note_updated", "Internal Notes Updated"),
    ]

    refund = models.ForeignKey(
        RefundRequest,
        on_delete=models.PROTECT,
        related_name="audit_logs",
    )

    event_type = models.CharField(
        max_length=40,
        choices=EVENT_CHOICES,
        default="status_changed",
        db_index=True,
    )

    previous_status = models.CharField(
        max_length=30,
        blank=True,
    )

    new_status = models.CharField(
        max_length=30,
        blank=True,
    )

    performed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="airxpress_refund_audit_events",
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return (
            f"Refund audit {self.refund_id}: "
            f"{self.event_type} at {self.created_at}"
        )

# =========================================================
# DEVICE & APP PERFORMANCE MONITORING
# =========================================================

class DevicePerformanceReport(models.Model):

    MODE_CHOICES = [
        ("normal", "Normal"),
        ("lite", "Lite"),
        ("basic", "Basic"),
    ]

    ISSUE_CHOICES = [
        ("slow_page", "Slow Page"),
        ("long_task", "Unresponsive Page"),
        ("javascript_error", "JavaScript Error"),
        ("slow_map", "Slow Map"),
        ("other", "Other"),
    ]

    device_category = models.CharField(
        max_length=30,
        blank=True,
        db_index=True,
    )

    browser_family = models.CharField(
        max_length=40,
        blank=True,
    )

    os_family = models.CharField(
        max_length=40,
        blank=True,
    )

    performance_mode = models.CharField(
        max_length=10,
        choices=MODE_CHOICES,
        default="normal",
        db_index=True,
    )

    lite_mode_enabled = models.BooleanField(
        default=False,
        db_index=True,
    )

    page_path = models.CharField(
        max_length=120,
        blank=True,
    )

    issue_type = models.CharField(
        max_length=30,
        choices=ISSUE_CHOICES,
        default="other",
        db_index=True,
    )

    response_time_ms = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.device_category or 'Unknown device'} - "
            f"{self.performance_mode} - {self.created_at}"
        )


# =========================================================
# SHOP OPERATING HOURS
# =========================================================

class ShopOperatingHours(models.Model):
    WEEKDAYS = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="operating_hours",
    )
    weekday = models.PositiveSmallIntegerField(choices=WEEKDAYS)
    is_closed = models.BooleanField(default=False)
    opening_time = models.TimeField(null=True, blank=True)
    last_order_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)

    class Meta:
        ordering = ["weekday"]
        constraints = [
            models.UniqueConstraint(
                fields=["shop", "weekday"],
                name="unique_shop_operating_weekday",
            )
        ]

    def __str__(self):
        return f"{self.shop.name} - {self.get_weekday_display()}"


class ShopSpecialHours(models.Model):
    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name="special_operating_hours",
    )
    date = models.DateField()
    is_closed = models.BooleanField(default=False)
    opening_time = models.TimeField(null=True, blank=True)
    last_order_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    reason = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(
                fields=["shop", "date"],
                name="unique_shop_special_date",
            )
        ]

    def __str__(self):
        return f"{self.shop.name} - {self.date}"
