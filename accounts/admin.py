from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_deleted", "is_staff")
    search_fields = ("username", "email", "phone_number")
    list_filter = ("role", "is_deleted", "is_staff", "is_superuser", "is_active")
    
    fieldsets = UserAdmin.fieldsets + (
        ("Custom Fields", {"fields": ("role", "phone_number", "city", "state", "profile_picture", "is_deleted", "deleted_at")}),
    )
