from django.urls import path
from . import views

urlpatterns = [
    # Bookings
    path("bookings/", views.booking_list, name="booking_list"),
    path("bookings/create/", views.booking_create, name="booking_create"),
    path("bookings/update/<int:pk>/", views.booking_update, name="booking_update"),
    path("bookings/delete/<int:pk>/", views.booking_delete, name="booking_delete"),
    path("bookings/cancel/<int:pk>/", views.customer_cancel_booking, name="customer_cancel_booking"),

    # Categories
    path("categories/", views.category_list, name="category_list"),
    path("categories/create/", views.category_create, name="category_create"),
    path("categories/update/<int:pk>/", views.category_update, name="category_update"),
    path("categories/delete/<int:pk>/", views.category_delete, name="category_delete"),

    # Services
    path("services/", views.service_list, name="service_list"),
    path("services/create/", views.service_create, name="service_create"),
    path("services/update/<int:pk>/", views.service_update, name="service_update"),
    path("services/delete/<int:pk>/", views.service_delete, name="service_delete"),

    # Slots
    path("slots/", views.slot_list, name="slot_list"),
    path("slots/create/", views.slot_create, name="slot_create"),
    path("slots/update/<int:pk>/", views.slot_update, name="slot_update"),
    path("slots/delete/<int:pk>/", views.slot_delete, name="slot_delete"),

    # Subsidies
    path("subsidies/", views.subsidy_list, name="subsidy_list"),
    path("subsidies/create/", views.subsidy_create, name="subsidy_create"),
    path("subsidies/update/<int:pk>/", views.subsidy_update, name="subsidy_update"),
    path("subsidies/delete/<int:pk>/", views.subsidy_delete, name="subsidy_delete"),

    # Projects
    path("projects/", views.project_list, name="project_list"),
    path("projects/create/", views.project_create, name="project_create"),
    path("projects/update/<int:pk>/", views.project_update, name="project_update"),
    path("projects/delete/<int:pk>/", views.project_delete, name="project_delete"),

    # Customers
    path("customers/", views.customer_list, name="customer_list"),
    path("customers/create/", views.customer_create, name="customer_create"),
    path("customers/update/<int:pk>/", views.customer_update, name="customer_update"),
    path("customers/delete/<int:pk>/", views.customer_delete, name="customer_delete"),

    # Messages
    path("messages/", views.message_list, name="message_list"),
    path("messages/delete/<int:pk>/", views.message_delete, name="message_delete"),

    # Settings
    path("settings/", views.settings_update, name="settings_update"),

    # Recycle Bin
    path("recycle-bin/", views.recycle_bin, name="recycle_bin"),
    path("recycle-bin/restore/<str:model_name>/<int:pk>/", views.restore_record, name="restore_record"),
    path("recycle-bin/purge/<str:model_name>/<int:pk>/", views.purge_record, name="purge_record"),

    # AJAX API
    path("api/services-by-category/<int:category_id>/", views.get_services_by_category, name="api_services_by_category"),
    path("api/dashboard-stats/", views.api_dashboard_stats, name="api_dashboard_stats"),
]
