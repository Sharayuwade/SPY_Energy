import random
from django.db import models
from django.utils import timezone
from django.conf import settings

# --- Soft Delete Framework ---

class SoftDeleteQuerySet(models.QuerySet):
    def delete(self):
        return super().update(is_deleted=True, deleted_at=timezone.now())

    def hard_delete(self):
        return super().delete()

    def restore(self):
        return super().update(is_deleted=False, deleted_at=None)

class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=False)

    def deleted_records(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=True)

    def all_with_deleted(self):
        return SoftDeleteQuerySet(self.model, using=self._db)

class SoftDeleteModel(models.Model):
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    def hard_delete(self):
        super().delete()

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save()


# --- Domain Models ---

class Brand(SoftDeleteModel):
    name = models.CharField(max_length=150, unique=True)
    logo = models.ImageField(upload_to="brands/", blank=True, null=True)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Category(SoftDeleteModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField()
    image = models.ImageField(upload_to="categories/", blank=True, null=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Service(SoftDeleteModel):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="services")
    name = models.CharField(max_length=150)
    description = models.TextField()
    capacity_kw = models.DecimalField(max_digits=5, decimal_places=2, help_text="Capacity in kW")
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="services/", blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.category.name})"


class AvailableSlot(SoftDeleteModel):
    date = models.DateField()
    time_slot = models.CharField(max_length=100, help_text="e.g. Morning (9 AM - 12 PM)")
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        status = "Booked" if self.is_booked else "Available"
        return f"{self.date} - {self.time_slot} ({status})"


class GovernmentSubsidy(SoftDeleteModel):
    scheme_name = models.CharField(max_length=200)
    state = models.CharField(max_length=100, default="National")
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, help_text="Subsidy percentage e.g. 40.00")
    eligibility = models.TextField()
    documents_required = models.TextField()
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Government Subsidies"

    def __str__(self):
        return f"{self.scheme_name} ({self.state})"


class Project(SoftDeleteModel):
    STATUS_CHOICES = (
        ("planning", "Planning"),
        ("installation", "Installation"),
        ("completed", "Completed"),
    )
    CUSTOMER_TYPE_CHOICES = (
        ("residential", "Residential"),
        ("commercial", "Commercial"),
        ("agriculture", "Agriculture"),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    capacity_kw = models.DecimalField(max_digits=6, decimal_places=2)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True, related_name="projects")
    location = models.CharField(max_length=255)
    image = models.ImageField(upload_to="projects/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="planning")
    system_type = models.CharField(max_length=100, blank=True, default="", help_text="e.g. On-Grid, Off-Grid, Hybrid, Solar Pump")
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPE_CHOICES, blank=True, default="residential")
    completion_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return self.title


class Booking(SoftDeleteModel):
    STATUS_CHOICES = (
        ("pending", "Pending Verification"),
        ("verified", "Verified"),
        ("assigned", "Engineer Assigned"),
        ("site_visit", "Site Visit Scheduled"),
        ("installation", "Installation in Progress"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    )

    booking_id = models.CharField(max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    available_slot = models.ForeignKey(AvailableSlot, on_delete=models.PROTECT)
    address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    engineer_name = models.CharField(max_length=150, blank=True, null=True)
    engineer_phone = models.CharField(max_length=15, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.booking_id:
            # Generate custom Booking ID like SPY1025
            last_booking = Booking.all_objects.all().order_by("id").last()
            if last_booking:
                last_num = int(last_booking.booking_id.replace("SPY", ""))
                self.booking_id = f"SPY{last_num + 1}"
            else:
                self.booking_id = "SPY1001"
            
            # Auto mark slot as booked
            if self.available_slot:
                self.available_slot.is_booked = True
                self.available_slot.save()
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.booking_id} - {self.customer.username} ({self.get_status_display()})"


class ContactMessage(SoftDeleteModel):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name} - {self.subject}"


class SystemSetting(models.Model):
    # Email SMTP Settings
    email_host = models.CharField(max_length=255, default="smtp.gmail.com")
    email_port = models.IntegerField(default=587)
    email_user = models.CharField(max_length=255, blank=True)
    email_pass = models.CharField(max_length=255, blank=True)
    email_enabled = models.BooleanField(default=False)

    # Twilio SMS Settings
    twilio_sid = models.CharField(max_length=255, blank=True)
    twilio_token = models.CharField(max_length=255, blank=True)
    twilio_phone = models.CharField(max_length=50, blank=True)
    sms_enabled = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return "System Settings"
