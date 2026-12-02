from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [
    path(
        "driver-push-sw.js",
        views.driver_push_service_worker,
        name="driver_push_service_worker",
    ),
    path(
        "airxpress-sw.js",
        views.airxpress_service_worker,
        name="airxpress_service_worker",
    ),
    path(
        "driver/driver-sw.js",
        views.driver_portal_service_worker,
        name="driver_portal_service_worker",
    ),
    path(
        "merchant/merchant-sw.js",
        views.merchant_portal_service_worker,
        name="merchant_portal_service_worker",
    ),
    path(
        "owner/admin-sw.js",
        views.admin_portal_service_worker,
        name="admin_portal_service_worker",
    ),

    path('login/', views.login_gateway, name='login_gateway'),

    path(
        "help/submit/",
        views.submit_support_ticket,
        name="submit_support_ticket",
    ),
    path(
        "help/",
        views.airxpress_help,
        name="airxpress_help",
    ),

    # =========================================================
    # MAPBOX ADDRESS SUGGESTIONS
    # =========================================================

    path(
        "gps-reverse-geocode/",
        views.gps_reverse_geocode,
        name="gps_reverse_geocode",
    ),

    path(
        "address-suggestions/",
        views.address_suggestions,
        name="address_suggestions",
    ),


    # =========================================================
    path("refund-policy/", views.refund_policy, name="refund_policy"),

    # PUBLIC PLATFORM HOMEPAGE
    # =========================================================

    path(
        "",
        views.home,
        name="home",
    ),

    # =========================================================
    # CUSTOMER
    path("customer/banking/", views.customer_banking_details, name="customer_banking_details"),

    # =========================================================
    path(
        "shop/<slug:shop_slug>/cart/add/<int:menu_item_id>/",
        views.add_to_cart,
        name="add_to_cart",
    ),

    path(
        "customer/register/",
        views.customer_register,
        name="customer_register",
    ),

    path(
        "customer/keep-alive/",
        views.customer_keep_alive,
        name="customer_keep_alive",
    ),

    path(
        "customer/login/",
        views.customer_login,
        name="customer_login",
    ),

    path(
        "customer/logout/",
        auth_views.LogoutView.as_view(
            next_page="home",
        ),
        name="customer_logout",
    ),

    path(
        "customer/change-password/",
        views.customer_change_password,
        name="customer_change_password",
    ),



    path(
        "shop/<slug:shop_slug>/cart/update/<str:menu_item_id>/",
        views.update_cart,
        name="update_cart",
    ),

    path(
        "shop/<slug:shop_slug>/cart/remove/<str:menu_item_id>/",
        views.remove_from_cart,
        name="remove_from_cart",
    ),
    path(
        "shop/<slug:shop_slug>/cart/",
        views.cart,
        name="cart",
    ),    path(
        "shop/<slug:shop_slug>/checkout/",
        views.checkout,
        name="checkout",
    ),

    path(
        "shop/<slug:shop_slug>/",
        views.customer_order,
        name="customer_order",
    ),

    path(
        "shop/<slug:shop_slug>/orders/",
        views.customer_order_history,
        name="customer_order_history",
    ),
    path(
        "shop/<slug:shop_slug>/order/<int:order_id>/invoice/",
        views.customer_invoice,
        name="customer_invoice",
    ),


    path(
        "shop/<slug:shop_slug>/order/<int:order_id>/success/",
        views.order_success,
        name="order_success",
    ),
    path(
        "customer/my-orders/",
        views.customer_my_orders,
        name="customer_my_orders",
    ),
    path(
        "customer/refund-enquiry/",
        views.customer_refund_enquiry,
        name="customer_refund_enquiry",
    ),
    path(
        "customer/orders/<int:order_id>/review/",
        views.order_review,
        name="order_review",
    ),
    path(
        "customer/orders/<int:order_id>/refund/",
        views.customer_refund_request,
        name="customer_refund_request",
    ),
    path(
        "track/<uuid:tracking_token>/",
        views.track_order,
        name="track_order",
    ),
    path(
        "track/<uuid:tracking_token>/status/",
        views.track_order_status,
        name="track_order_status",
    ),
    path(
        "driver/orders/<int:order_id>/location/",
        views.update_driver_location,
        name="update_driver_location",
    ),
    path(
        "driver/orders/<int:order_id>/live-route/",
        views.get_driver_live_route,
        name="get_driver_live_route",
    ),


    # =========================================================
    # PAYFAST PAYMENT
    # =========================================================

    path(
        "payment/payfast/<int:order_id>/",
        views.payfast_payment,
        name="payfast_payment",
    ),
    # =========================================================
    # =========================================================
    # PAYFAST ITN
    # =========================================================

    path(
        "payment/payfast/itn/",
        views.payfast_itn,
        name="payfast_itn",
    ),
    # YOCO PAYMENT
    # =========================================================
    path(
        "payment/yoco/<int:order_id>/<uuid:tracking_token>/",
        views.yoco_payment,
        name="yoco_payment",
    ),
    path(
        "payment/yoco/webhook/",
        views.yoco_webhook,
        name="yoco_webhook",
    ),

    # DRIVER LOGIN / LOGOUT
    # =========================================================

    path(
        "driver/register/",
        views.driver_register,
        name="driver_register",
    ),
    path(
        "driver/login/",
        views.driver_login,
        name="driver_login",
    ),

    path(
    "driver/logout/",
    auth_views.LogoutView.as_view(
        next_page="driver_login",
    ),
    name="driver_logout",
),
    path(
    "customer/login/",
    views.customer_login,
    name="customer_login",
),

    # =========================================================
    # DRIVER
    # =========================================================

    path(
        "driver/<int:driver_id>/license/",
        views.driver_view_license,
        name="driver_view_license",
    ),
    path(
        "driver/dashboard/",
        views.driver_dashboard,
        name="driver_dashboard",
    ),

    path(
        "driver/push/vapid-public-key/",
        views.driver_push_vapid_public_key,
        name="driver_push_vapid_public_key",
    ),
    path(
        "driver/push/subscribe/",
        views.driver_push_subscribe,
        name="driver_push_subscribe",
    ),
    path(
        "driver/push/unsubscribe/",
        views.driver_push_unsubscribe,
        name="driver_push_unsubscribe",
    ),
    # =========================================================
    # CUSTOMER WEB PUSH
    # =========================================================

    path(
        "customer-push-sw.js",
        views.customer_push_service_worker,
        name="customer_push_service_worker",
    ),
    path(
        "customer/push/vapid-public-key/",
        views.customer_push_vapid_public_key,
        name="customer_push_vapid_public_key",
    ),
    path(
        "customer/push/subscribe/",
        views.customer_push_subscribe,
        name="customer_push_subscribe",
    ),
    path(
        "customer/push/unsubscribe/",
        views.customer_push_unsubscribe,
        name="customer_push_unsubscribe",
    ),

    path(
        "driver/banking/update/",
        views.driver_update_banking,
        name="driver_update_banking",
    ),
    path(
        "driver/profile/update/",
        views.driver_update_profile,
        name="driver_update_profile",
    ),
    path(
        "driver/profile/license-upload/",
        views.driver_upload_license,
        name="driver_upload_license",
    ),


    path(
        "driver/request/<int:request_id>/accept/",
        views.driver_accept_request,
        name="driver_accept_request",
    ),

    path(
        "driver/request/<int:request_id>/decline/",
        views.driver_decline_request,
        name="driver_decline_request",
    ),

    path(
        "driver/order/<int:order_id>/pickup/",
        views.driver_pickup_order,
        name="driver_pickup_order",
    ),

    path(
        "driver/order/<int:order_id>/deliver/",
        views.driver_deliver_order,
        name="driver_deliver_order",
    ),

    path(
        "driver/order/<int:order_id>/complete/",
        views.driver_complete_delivery,
        name="driver_complete_delivery",
    ),

    path(
        "driver/order/<int:order_id>/scan-qr/",
        views.driver_scan_delivery_qr,
        name="driver_scan_delivery_qr",
    ),
    path(
        "driver/order/<int:order_id>/verify-qr/",
        views.driver_verify_delivery_qr,
        name="driver_verify_delivery_qr",
    ),


    # =========================================================
    # MERCHANT LOGIN / LOGOUT
    # =========================================================

    path(
        "merchant/login/",
        views.staff_login,
        name="staff_login",
    ),

    path(
        "merchant/logout/",
        auth_views.LogoutView.as_view(
            next_page="staff_login"
        ),
        name="staff_logout",
    ),

    # =========================================================
    # MERCHANT DASHBOARD
    # =========================================================

    path(
        "merchant/dashboard/",
        views.staff_dashboard,
        name="staff_dashboard",
    ),

    path(
        "merchant/banking-details/",
        views.shop_banking_details,
        name="shop_banking_details",
    ),

    path(
        "merchant/operating-hours/",
        views.merchant_operating_hours,
        name="merchant_operating_hours",
    ),

    path(
        "merchant/dashboard/updates/",
        views.staff_dashboard_updates,
        name="staff_dashboard_updates",
    ),

    path(
        "merchant/order/<int:order_id>/update/",
        views.staff_update_order,
        name="staff_update_order",
    ),

    path(
        "merchant/notify-drivers/<int:order_id>/",
        views.staff_notify_drivers,
        name="staff_notify_drivers",
    ),

    path(
        "merchant/history/",
        views.staff_order_history,
        name="staff_order_history",
    ),

    path(
        "merchant/reports/daily/",
        views.staff_daily_report,
        name="staff_daily_report",
    ),

    # =========================================================
    # LEGACY STAFF URLS - KEEP OLD LINKS WORKING
    # =========================================================

    path(
        "staff/logout/",
        auth_views.LogoutView.as_view(next_page="staff_login"),
        name="legacy_staff_logout",
    ),

    path(
        "staff/dashboard/",
        views.staff_dashboard,
        name="legacy_staff_dashboard",
    ),

    path(
        "staff/banking-details/",
        views.shop_banking_details,
        name="legacy_shop_banking_details",
    ),

    path(
        "staff/dashboard/updates/",
        views.staff_dashboard_updates,
        name="legacy_staff_dashboard_updates",
    ),

    path(
        "staff/order/<int:order_id>/update/",
        views.staff_update_order,
        name="legacy_staff_update_order",
    ),

    path(
        "staff/notify-drivers/<int:order_id>/",
        views.staff_notify_drivers,
        name="legacy_staff_notify_drivers",
    ),

    path(
        "staff/history/",
        views.staff_order_history,
        name="legacy_staff_order_history",
    ),

    path(
        "staff/reports/daily/",
        views.staff_daily_report,
        name="legacy_staff_daily_report",
    ),

    # =========================================================
    # MANAGEMENT LOGIN / LOGOUT
    # =========================================================

    path(
        "owner/login/",
        views.owner_login,
        name="owner_login",
    ),

    path(
        "owner/logout/",
        auth_views.LogoutView.as_view(
            next_page="owner_login"
        ),
        name="owner_logout",
    ),


    # =========================================================
    # MANAGEMENT / OWNER
    # =========================================================

    path(
        "owner/dashboard/",
        views.owner_dashboard,
        name="owner_dashboard",
    ),
    path(
        "owner/refund-enquiries/<int:refund_id>/update/",
        views.owner_update_refund_enquiry,
        name="owner_update_refund_enquiry",
    ),
    path(
        "owner/refund-enquiries/<int:refund_id>/notification-sent/",
        views.owner_mark_refund_notification_sent,
        name="owner_mark_refund_notification_sent",
    ),
    path(
        "owner/refund-enquiries/",
        views.owner_refund_enquiries,
        name="owner_refund_enquiries",
    ),
    path(
        "owner/refund-audit-history/",
        views.owner_refund_audit_history,
        name="owner_refund_audit_history",
    ),
    path(
        "owner/refund-audit-history/export.csv",
        views.owner_export_refund_audit_csv,
        name="owner_export_refund_audit_csv",
    ),
    path(
        "owner/support/",
        views.owner_support_dashboard,
        name="owner_support_dashboard",
    ),

    path(
        "owner/support/<int:ticket_id>/update/",
        views.owner_update_support_ticket,
        name="owner_update_support_ticket",
    ),
    path(
        "owner/driver/add/",
        views.owner_add_driver,
        name="owner_add_driver",
    ),
    path(
        "owner/driver/<int:driver_id>/verify/",
        views.owner_verify_driver,
        name="owner_verify_driver",
    ),

    path(
        "owner/driver/<int:driver_id>/reset-password/",
        views.owner_reset_driver_password,
        name="owner_reset_driver_password",
    ),

    path(
        "owner/staff/<int:staff_id>/reset-password/",
        views.owner_reset_staff_password,
        name="owner_reset_staff_password",
    ),

    path(
        "owner/mark-fees-paid/",
        views.mark_platform_fees_paid,
        name="mark_platform_fees_paid",
    ),


    path(
        "owner/customer/<int:customer_id>/reset-password/",
        views.owner_reset_customer_password,
        name="owner_reset_customer_password",
    ),

    path(
        "owner/driver-payouts/create-weekly-batches/",
        views.create_weekly_driver_payout_batches,
        name="create_weekly_driver_payout_batches",
    ),

    path(
        "owner/driver-payouts/",
        views.owner_driver_payouts,
        name="owner_driver_payouts",
    ),

    path(
        "owner/driver-payout/<int:payout_id>/statement/",
        views.download_driver_payout_statement,
        name="download_driver_payout_statement",
    ),

    path(
        "owner/driver-payout/<int:payout_id>/mark-paid/",
        views.mark_driver_payout_paid,
        name="mark_driver_payout_paid",
    ),

    path(
        "owner/driver-payout-batch/<int:batch_id>/simulate/",
        views.simulate_driver_payout_batch,
        name="simulate_driver_payout_batch",
    ),

    path(
        "owner/driver-payout-batch/<int:batch_id>/mark-paid/",
        views.mark_driver_payout_batch_paid,
        name="mark_driver_payout_batch_paid",
    ),

    path(
        "owner/driver-payout-batch/<int:batch_id>/statement/",
        views.download_driver_payout_batch_statement,
        name="download_driver_payout_batch_statement",
    ),



    path(
        "owner/shop-payouts/",
        views.owner_shop_payouts,
        name="owner_shop_payouts",
    ),
    path(
        "owner/shop-payouts/simulate/",
        views.simulate_shop_payouts,
        name="simulate_shop_payouts",
    ),
    path(
        "owner/shop-payout-batch/<int:batch_id>/statement/",
        views.download_shop_payout_batch_statement,
        name="download_shop_payout_batch_statement",
    ),
    # CUSTOMER NOTIFICATIONS
    path(
        "customer/notifications/",
        views.customer_notifications,
        name="customer_notifications",
    ),
    path(
        "customer/notifications/<int:notification_id>/read/",
        views.customer_notification_mark_read,
        name="customer_notification_mark_read",
    ),
    path(
        "customer/notifications/read-all/",
        views.customer_notifications_mark_all_read,
        name="customer_notifications_mark_all_read",
    ),

    # CUSTOMER DEVICE PERFORMANCE REPORTING
    path(
        "customer/device-performance/report/",
        views.customer_device_performance_report,
        name="customer_device_performance_report",
    ),
]
