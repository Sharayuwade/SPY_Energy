from django.contrib import admin
from .models import (
    Brand, Category, Service, AvailableSlot, GovernmentSubsidy,
    Project, Booking, ContactMessage, SystemSetting
)

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "website", "is_active", "is_deleted")
    search_fields = ("name",)
    list_filter = ("is_active", "is_deleted")

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_deleted")
    search_fields = ("name",)
    list_filter = ("is_deleted",)
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "capacity_kw", "estimated_cost", "is_deleted")
    search_fields = ("name", "category__name")
    list_filter = ("category", "is_deleted")

@admin.register(AvailableSlot)
class AvailableSlotAdmin(admin.ModelAdmin):
    list_display = ("date", "time_slot", "is_booked", "is_deleted")
    search_fields = ("date", "time_slot")
    list_filter = ("date", "is_booked", "is_deleted")

@admin.register(GovernmentSubsidy)
class GovernmentSubsidyAdmin(admin.ModelAdmin):
    list_display = ("scheme_name", "state", "percentage", "is_deleted")
    search_fields = ("scheme_name", "state")
    list_filter = ("state", "is_deleted")

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "customer", "status", "is_deleted")
    search_fields = ("title", "customer__username")
    list_filter = ("status", "is_deleted")

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("booking_id", "customer", "service", "status", "created_at", "is_deleted")
    search_fields = ("booking_id", "customer__username", "engineer_name")
    list_filter = ("status", "category", "is_deleted")

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "is_deleted")
    search_fields = ("name", "email", "subject")
    list_filter = ("created_at", "is_deleted")

@admin.register(SystemSetting)
class SystemSettingAdmin(admin.ModelAdmin):
    list_display = ("__str__", "email_enabled", "sms_enabled")
