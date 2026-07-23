from django import forms
from .models import Category, Service, AvailableSlot, GovernmentSubsidy, Project, Booking, ContactMessage, SystemSetting

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "slug", "description", "image"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "slug": forms.TextInput(attrs={"class": "form-control", "placeholder": "url-friendly-name"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ["category", "name", "description", "capacity_kw", "estimated_cost", "image"]
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "capacity_kw": forms.NumberInput(attrs={"class": "form-control", "step": "0.1"}),
            "estimated_cost": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class AvailableSlotForm(forms.ModelForm):
    class Meta:
        model = AvailableSlot
        fields = ["date", "time_slot", "is_booked"]
        widgets = {
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "time_slot": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Morning (9 AM - 12 PM)"}),
            "is_booked": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class GovernmentSubsidyForm(forms.ModelForm):
    class Meta:
        model = GovernmentSubsidy
        fields = ["scheme_name", "state", "percentage", "eligibility", "documents_required"]
        widgets = {
            "scheme_name": forms.TextInput(attrs={"class": "form-control"}),
            "state": forms.TextInput(attrs={"class": "form-control"}),
            "percentage": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "eligibility": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "documents_required": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["title", "description", "capacity_kw", "customer", "location", "image", "status", "system_type", "customer_type", "completion_date"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "capacity_kw": forms.NumberInput(attrs={"class": "form-control", "step": "0.1"}),
            "customer": forms.Select(attrs={"class": "form-select"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "system_type": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. On-Grid, Off-Grid, Hybrid, Solar Pump"}),
            "customer_type": forms.Select(attrs={"class": "form-select"}),
            "completion_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class BookingCreateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["category", "service", "available_slot", "address"]
        widgets = {
            "category": forms.Select(attrs={"class": "form-select", "id": "id_category"}),
            "service": forms.Select(attrs={"class": "form-select", "id": "id_service"}),
            "available_slot": forms.Select(attrs={"class": "form-select"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Enter complete installation address"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show available slots that are NOT booked yet
        self.fields["available_slot"].queryset = AvailableSlot.objects.filter(is_booked=False)


class BookingAdminUpdateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["status", "engineer_name", "engineer_phone"]
        widgets = {
            "status": forms.Select(attrs={"class": "form-select"}),
            "engineer_name": forms.TextInput(attrs={"class": "form-control"}),
            "engineer_phone": forms.TextInput(attrs={"class": "form-control"}),
        }


class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your Name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Your Email"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your Phone (Optional)"}),
            "subject": forms.TextInput(attrs={"class": "form-control", "placeholder": "Subject"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Your Message"}),
        }


class SystemSettingForm(forms.ModelForm):
    class Meta:
        model = SystemSetting
        fields = [
            "email_host", "email_port", "email_user", "email_pass", "email_enabled",
            "twilio_sid", "twilio_token", "twilio_phone", "sms_enabled"
        ]
        widgets = {
            "email_host": forms.TextInput(attrs={"class": "form-control"}),
            "email_port": forms.NumberInput(attrs={"class": "form-control"}),
            "email_user": forms.TextInput(attrs={"class": "form-control"}),
            "email_pass": forms.PasswordInput(attrs={"class": "form-control"}, render_value=True),
            "email_enabled": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "twilio_sid": forms.TextInput(attrs={"class": "form-control"}),
            "twilio_token": forms.PasswordInput(attrs={"class": "form-control"}, render_value=True),
            "twilio_phone": forms.TextInput(attrs={"class": "form-control"}),
            "sms_enabled": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
