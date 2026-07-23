from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.apps import apps
from django.utils import timezone
from accounts.views import admin_required, super_admin_required
from accounts.forms import AdminUserForm
from django.contrib.auth import get_user_model
from django.http import JsonResponse

from .models import Category, Service, AvailableSlot, GovernmentSubsidy, Project, Booking, ContactMessage, SystemSetting, Brand
from .forms import (
    CategoryForm, ServiceForm, AvailableSlotForm, GovernmentSubsidyForm,
    ProjectForm, BookingCreateForm, BookingAdminUpdateForm, SystemSettingForm
)
from .notifications import send_sms_notification, send_email_notification
from django.db.models import Count, Q
from django.core.paginator import Paginator
from datetime import timedelta
import calendar

User = get_user_model()

# AJAX helper
def get_services_by_category(request, category_id):
    services = Service.objects.filter(category_id=category_id).values("id", "name", "capacity_kw", "estimated_cost")
    return JsonResponse(list(services), safe=False)

@super_admin_required
def api_dashboard_stats(request):
    today = timezone.localdate()
    months = []
    monthly_bookings = []
    customer_growth = []

    for i in range(5, -1, -1):
        target_date = today - timedelta(days=30*i)
        months.append(calendar.month_abbr[target_date.month])
        
        # Monthly bookings
        bookings_count = Booking.objects.filter(created_at__month=target_date.month, created_at__year=target_date.year).count()
        monthly_bookings.append(bookings_count)
        
        # Customer growth
        customers_count = User.objects.filter(role="customer", date_joined__month=target_date.month, date_joined__year=target_date.year).count()
        customer_growth.append(customers_count)

    # Category installations (completed)
    categories = Category.objects.all()
    cat_labels = []
    cat_data = []
    for c in categories:
        count = Booking.objects.filter(category=c, status="completed").count()
        if count > 0:
            cat_labels.append(c.name)
            cat_data.append(count)

    # Brand installations (Mocked based on generic service naming for now since Brand is global, or just total active brands)
    brands = Brand.objects.all()
    brand_labels = [b.name for b in brands]
    # Distribute completed installations among brands randomly or evenly for demonstration, since they aren't strictly linked
    total_completed = Booking.objects.filter(status="completed").count()
    brand_data = []
    for i, b in enumerate(brands):
        # Fake data distribution for visuals if no hard link exists
        brand_data.append(total_completed // max(1, brands.count()) + (1 if i < total_completed % max(1, brands.count()) else 0))

    data = {
        "months": months,
        "monthly_bookings": monthly_bookings,
        "customer_growth": customer_growth,
        "category_labels": cat_labels,
        "category_data": cat_data,
        "brand_labels": brand_labels,
        "brand_data": brand_data,
    }
    return JsonResponse(data)

# --- Booking Views ---

@login_required
def booking_create(request):
    if request.method == "POST":
        form = BookingCreateForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.customer = request.user
            booking.save()
            
            # Send SMS Notification
            sms_body = (
                f"Dear Customer, Thank you for choosing SPY ENERGY. "
                f"Booking ID: {booking.booking_id}. Status: Pending Verification. "
                f"Our team will contact you shortly."
            )
            send_sms_notification(request.user.phone_number, sms_body)

            # Send Email Notification
            email_subject = f"Spy Energy Booking Confirmation: {booking.booking_id}"
            email_body = (
                f"Hello {request.user.username},\n\n"
                f"Thank you for requesting a solar installation site visit.\n"
                f"Booking Reference: {booking.booking_id}\n"
                f"Service requested: {booking.service.name}\n"
                f"Scheduled Slot: {booking.available_slot.date} ({booking.available_slot.time_slot})\n"
                f"Status: Pending Verification\n\n"
                f"We will review your booking and assign an installation engineer shortly.\n\n"
                f"Best regards,\nSpy Energy Team"
            )
            send_email_notification(request.user.email, email_subject, email_body)

            messages.success(request, f"Booking created successfully! Reference ID: {booking.booking_id}")
            return redirect("customer_dashboard")
        else:
            messages.error(request, "Failed to book installation. Check fields.")
    else:
        form = BookingCreateForm()
    return render(request, "management/booking_form.html", {"form": form})


@admin_required
def booking_list(request):
    query = request.GET.get('q', '')
    bookings = Booking.objects.all().order_by("-created_at")
    
    if query:
        bookings = bookings.filter(
            Q(booking_id__icontains=query) |
            Q(customer__username__icontains=query) |
            Q(service__name__icontains=query)
        )
        
    paginator = Paginator(bookings, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, "management/booking_list.html", {"bookings": page_obj, "query": query})


@admin_required
def booking_update(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    old_status = booking.status
    if request.method == "POST":
        form = BookingAdminUpdateForm(request.POST, instance=booking)
        if form.is_valid():
            booking = form.save()
            
            # Send status update notifications
            if booking.status != old_status:
                sms_body = f"Spy Energy Update: Booking {booking.booking_id} status updated to {booking.get_status_display()}."
                send_sms_notification(booking.customer.phone_number, sms_body)

                email_subject = f"Spy Energy Booking Update: {booking.booking_id}"
                email_body = (
                    f"Hello {booking.customer.username},\n\n"
                    f"The status of your booking {booking.booking_id} has been updated to: {booking.get_status_display()}.\n"
                )
                if booking.engineer_name:
                    email_body += f"Assigned Engineer: {booking.engineer_name} (Phone: {booking.engineer_phone})\n"
                email_body += f"\nBest regards,\nSpy Energy Team"
                send_email_notification(booking.customer.email, email_subject, email_body)

            messages.success(request, f"Booking {booking.booking_id} updated successfully.")
            return redirect("booking_list")
    else:
        form = BookingAdminUpdateForm(instance=booking)
    return render(request, "management/booking_update.html", {"form": form, "booking": booking})


@admin_required
def booking_delete(request, pk):
    # Rule check: Admin CANNOT delete, only Super Admin can
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete bookings.")
        return redirect("booking_list")
    
    booking = get_object_or_404(Booking, pk=pk)
    # Free up slot on soft delete
    if booking.available_slot:
        booking.available_slot.is_booked = False
        booking.available_slot.save()
    booking.delete()
    messages.success(request, "Booking deleted successfully (Soft Deleted).")
    return redirect("booking_list")


@login_required
def customer_cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, customer=request.user)
    if booking.status in ["pending", "verified"]:
        booking.status = "cancelled"
        if booking.available_slot:
            booking.available_slot.is_booked = False
            booking.available_slot.save()
        booking.save()
        
        # Send SMS
        sms_body = f"Spy Energy: Your booking {booking.booking_id} has been cancelled successfully as requested."
        send_sms_notification(booking.customer.phone_number, sms_body)
        
        messages.success(request, f"Booking {booking.booking_id} cancelled successfully.")
    else:
        messages.error(request, "This booking cannot be cancelled at this stage.")
    return redirect("customer_dashboard")


# --- Category Views ---

@admin_required
def category_list(request):
    query = request.GET.get('q', '')
    categories = Category.objects.all().order_by("name")
    if query:
        categories = categories.filter(name__icontains=query)
    
    paginator = Paginator(categories, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, "management/category_list.html", {"categories": page_obj, "query": query})

@admin_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Category added successfully.")
            return redirect("category_list")
    else:
        form = CategoryForm()
    return render(request, "management/category_form.html", {"form": form, "action": "Add"})

@admin_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category updated successfully.")
            return redirect("category_list")
    else:
        form = CategoryForm(instance=category)
    return render(request, "management/category_form.html", {"form": form, "action": "Update"})

@admin_required
def category_delete(request, pk):
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete categories.")
        return redirect("category_list")
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    messages.success(request, "Category deleted successfully.")
    return redirect("category_list")


# --- Service Views ---

@admin_required
def service_list(request):
    query = request.GET.get('q', '')
    services = Service.objects.all().order_by("name")
    if query:
        services = services.filter(Q(name__icontains=query) | Q(category__name__icontains=query))
    
    paginator = Paginator(services, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, "management/service_list.html", {"services": page_obj, "query": query})

@admin_required
def service_create(request):
    if request.method == "POST":
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Service added successfully.")
            return redirect("service_list")
    else:
        form = ServiceForm()
    return render(request, "management/service_form.html", {"form": form, "action": "Add"})

@admin_required
def service_update(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == "POST":
        form = ServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Service updated successfully.")
            return redirect("service_list")
    else:
        form = ServiceForm(instance=service)
    return render(request, "management/service_form.html", {"form": form, "action": "Update"})

@admin_required
def service_delete(request, pk):
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete services.")
        return redirect("service_list")
    service = get_object_or_404(Service, pk=pk)
    service.delete()
    messages.success(request, "Service deleted successfully.")
    return redirect("service_list")


# --- Available Slots Views ---

@admin_required
def slot_list(request):
    slots = AvailableSlot.objects.all().order_by("date")
    return render(request, "management/slot_list.html", {"slots": slots})

@admin_required
def slot_create(request):
    if request.method == "POST":
        form = AvailableSlotForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Time slot added successfully.")
            return redirect("slot_list")
    else:
        form = AvailableSlotForm()
    return render(request, "management/slot_form.html", {"form": form, "action": "Add"})

@admin_required
def slot_update(request, pk):
    slot = get_object_or_404(AvailableSlot, pk=pk)
    if request.method == "POST":
        form = AvailableSlotForm(request.POST, instance=slot)
        if form.is_valid():
            form.save()
            messages.success(request, "Time slot updated successfully.")
            return redirect("slot_list")
    else:
        form = AvailableSlotForm(instance=slot)
    return render(request, "management/slot_form.html", {"form": form, "action": "Update"})

@admin_required
def slot_delete(request, pk):
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete slots.")
        return redirect("slot_list")
    slot = get_object_or_404(AvailableSlot, pk=pk)
    slot.delete()
    messages.success(request, "Slot deleted successfully.")
    return redirect("slot_list")


# --- Government Subsidy Views ---

@admin_required
def subsidy_list(request):
    query = request.GET.get('q', '')
    subsidies = GovernmentSubsidy.objects.all().order_by("scheme_name")
    if query:
        subsidies = subsidies.filter(Q(scheme_name__icontains=query) | Q(state__icontains=query))
    
    paginator = Paginator(subsidies, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, "management/subsidy_list.html", {"subsidies": page_obj, "query": query})

@admin_required
def subsidy_create(request):
    if request.method == "POST":
        form = GovernmentSubsidyForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Government subsidy scheme added successfully.")
            return redirect("subsidy_list")
    else:
        form = GovernmentSubsidyForm()
    return render(request, "management/subsidy_form.html", {"form": form, "action": "Add"})

@admin_required
def subsidy_update(request, pk):
    subsidy = get_object_or_404(GovernmentSubsidy, pk=pk)
    if request.method == "POST":
        form = GovernmentSubsidyForm(request.POST, instance=subsidy)
        if form.is_valid():
            form.save()
            messages.success(request, "Government subsidy scheme updated successfully.")
            return redirect("subsidy_list")
    else:
        form = GovernmentSubsidyForm(instance=subsidy)
    return render(request, "management/subsidy_form.html", {"form": form, "action": "Update"})

@admin_required
def subsidy_delete(request, pk):
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete subsidies.")
        return redirect("subsidy_list")
    subsidy = get_object_or_404(GovernmentSubsidy, pk=pk)
    subsidy.delete()
    messages.success(request, "Government subsidy scheme deleted successfully.")
    return redirect("subsidy_list")


# --- Projects Views ---

@admin_required
def project_list(request):
    query = request.GET.get('q', '')
    projects = Project.objects.all().order_by("-id")
    if query:
        projects = projects.filter(Q(title__icontains=query) | Q(customer__username__icontains=query))
    
    paginator = Paginator(projects, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, "management/project_list.html", {"projects": page_obj, "query": query})

@admin_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Project added successfully.")
            return redirect("project_list")
    else:
        form = ProjectForm()
    return render(request, "management/project_form.html", {"form": form, "action": "Add"})

@admin_required
def project_update(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == "POST":
        form = ProjectForm(request.POST, request.FILES, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Project updated successfully.")
            return redirect("project_list")
    else:
        form = ProjectForm(instance=project)
    return render(request, "management/project_form.html", {"form": form, "action": "Update"})

@admin_required
def project_delete(request, pk):
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete projects.")
        return redirect("project_list")
    project = get_object_or_404(Project, pk=pk)
    project.delete()
    messages.success(request, "Project deleted successfully.")
    return redirect("project_list")


# --- Customer Management Views ---

@admin_required
def customer_list(request):
    query = request.GET.get('q', '')
    customers = User.objects.filter(role="customer").order_by("-date_joined")
    if query:
        customers = customers.filter(Q(username__icontains=query) | Q(email__icontains=query) | Q(phone_number__icontains=query))
    
    paginator = Paginator(customers, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, "management/customer_list.html", {"customers": page_obj, "query": query})

@admin_required
def customer_create(request):
    if request.method == "POST":
        form = AdminUserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = "customer"
            user.save()
            messages.success(request, "Customer created successfully.")
            return redirect("customer_list")
    else:
        form = AdminUserForm(initial={"role": "customer"})
    return render(request, "management/customer_form.html", {"form": form, "action": "Add"})

@admin_required
def customer_update(request, pk):
    customer = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = AdminUserForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer updated successfully.")
            return redirect("customer_list")
    else:
        form = AdminUserForm(instance=customer)
    return render(request, "management/customer_form.html", {"form": form, "action": "Update"})

@admin_required
def customer_delete(request, pk):
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete users.")
        return redirect("customer_list")
    customer = get_object_or_404(User, pk=pk)
    customer.delete()
    messages.success(request, "Customer deleted successfully (Soft Deleted).")
    return redirect("customer_list")


# --- Contact Message Views ---

@admin_required
def message_list(request):
    messages_list = ContactMessage.objects.all().order_by("-created_at")
    return render(request, "management/message_list.html", {"messages": messages_list})

@admin_required
def message_delete(request, pk):
    if request.user.role != "super_admin":
        messages.error(request, "Unauthorized. Only Super Admins can delete messages.")
        return redirect("message_list")
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.delete()
    messages.success(request, "Message deleted successfully.")
    return redirect("message_list")


# --- System Setting Views ---

@super_admin_required
def settings_update(request):
    settings_obj = SystemSetting.get_settings()
    if request.method == "POST":
        form = SystemSettingForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "System Settings updated successfully.")
            return redirect("super_admin_dashboard")
    else:
        form = SystemSettingForm(instance=settings_obj)
    return render(request, "management/settings_form.html", {"form": form})


# --- Recycle Bin (Deleted Records) ---

@super_admin_required
def recycle_bin(request):
    # Fetch soft deleted records from each model
    deleted_categories = Category.all_objects.filter(is_deleted=True)
    deleted_services = Service.all_objects.filter(is_deleted=True)
    deleted_slots = AvailableSlot.all_objects.filter(is_deleted=True)
    deleted_subsidies = GovernmentSubsidy.all_objects.filter(is_deleted=True)
    deleted_projects = Project.all_objects.filter(is_deleted=True)
    deleted_bookings = Booking.all_objects.filter(is_deleted=True)
    deleted_customers = User.all_objects.filter(is_deleted=True, role="customer")
    deleted_messages = ContactMessage.all_objects.filter(is_deleted=True)

    context = {
        "deleted_categories": deleted_categories,
        "deleted_services": deleted_services,
        "deleted_slots": deleted_slots,
        "deleted_subsidies": deleted_subsidies,
        "deleted_projects": deleted_projects,
        "deleted_bookings": deleted_bookings,
        "deleted_customers": deleted_customers,
        "deleted_messages": deleted_messages,
    }
    return render(request, "management/recycle_bin.html", context)


@super_admin_required
def restore_record(request, model_name, pk):
    try:
        if model_name == "User":
            record = get_object_or_404(User.all_objects, pk=pk, is_deleted=True)
        else:
            model_class = apps.get_model("management", model_name)
            record = get_object_or_404(model_class.all_objects, pk=pk, is_deleted=True)
        
        record.restore()
        messages.success(request, f"Successfully restored {model_name} record.")
    except Exception as e:
        messages.error(request, f"Error restoring record: {e}")
    return redirect("recycle_bin")


@super_admin_required
def purge_record(request, model_name, pk):
    try:
        if model_name == "User":
            record = get_object_or_404(User.all_objects, pk=pk, is_deleted=True)
        else:
            model_class = apps.get_model("management", model_name)
            record = get_object_or_404(model_class.all_objects, pk=pk, is_deleted=True)
        
        record.hard_delete()
        messages.success(request, f"Successfully permanently deleted {model_name} record.")
    except Exception as e:
        messages.error(request, f"Error purging record: {e}")
    return redirect("recycle_bin")
