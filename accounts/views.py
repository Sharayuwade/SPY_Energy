from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.utils import timezone
from .forms import CustomerRegistrationForm, UserProfileForm, AdminUserForm
from django.contrib.auth import get_user_model

User = get_user_model()

# Helper decorators
def customer_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role == "customer" and not request.user.is_deleted:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Customer account required.")
        return redirect("login")
    return _wrapped_view

def admin_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role in ["admin", "super_admin"] and not request.user.is_deleted:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Administrative privileges required.")
        return redirect("login")
    return _wrapped_view

def super_admin_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role == "super_admin" and not request.user.is_deleted:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Super Admin privileges required.")
        return redirect("login")
    return _wrapped_view

# Authentication views
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f"Registration successful! Welcome {user.username}.")
            return redirect("dashboard")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomerRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                if user.is_deleted:
                    messages.error(request, "This account has been deleted.")
                else:
                    auth_login(request, user)
                    messages.success(request, f"Welcome back, {user.username}!")
                    return redirect("dashboard")
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, "accounts/login.html", {"form": form})

def logout_view(request):
    auth_logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("home")

# Dashboard Redirector
@login_required
def dashboard_view(request):
    if request.user.role == "super_admin":
        return redirect("super_admin_dashboard")
    elif request.user.role == "admin":
        return redirect("admin_dashboard")
    else:
        return redirect("customer_dashboard")

# Customer Dashboard
@customer_required
def customer_dashboard(request):
    from management.models import Booking, GovernmentSubsidy, Brand
    
    # Get user's bookings
    bookings = Booking.objects.filter(customer=request.user).order_by("-created_at")
    current_booking = bookings.first()
    
    # Savings calculation
    estimated_savings = 0
    if current_booking and current_booking.service:
        # Simple savings simulation: capacity * 4 units/day * 30 days * Rs 8/unit
        capacity = current_booking.service.capacity_kw or 3
        estimated_savings = float(capacity) * 4 * 30 * 8

    # Mock notifications
    notifications = [
        {"title": "Welcome to SPY ENERGY", "message": "Get started by booking your solar panel installation slot.", "created_at": timezone.now()},
    ]
    if current_booking:
        notifications.append({
            "title": f"Booking {current_booking.booking_id} status: {current_booking.get_status_display()}",
            "message": f"Your installation booking is currently marked as {current_booking.get_status_display()}.",
            "created_at": current_booking.created_at
        })

    # Trusted Brands
    brands = Brand.objects.filter(is_active=True).order_by("name")

    context = {
        "bookings": bookings,
        "current_booking": current_booking,
        "estimated_savings": estimated_savings,
        "notifications": notifications,
        "brands": brands,
    }
    return render(request, "dashboards/customer.html", context)

# Admin Dashboard
@admin_required
def admin_dashboard(request):
    from management.models import Booking, Project, ContactMessage, Service, GovernmentSubsidy, Brand
    
    today = timezone.localdate()
    bookings_today = Booking.objects.filter(created_at__date=today)
    pending_bookings = Booking.objects.filter(status="pending")
    completed_bookings = Booking.objects.filter(status="completed")
    new_customers = User.objects.filter(role="customer", date_joined__date=today)
    projects = Project.objects.all()
    messages_count = ContactMessage.objects.count()
    services_count = Service.objects.count()
    subsidies_count = GovernmentSubsidy.objects.count()
    brands_count = Brand.objects.count()
    total_customers = User.objects.filter(role="customer").count()

    context = {
        "bookings_today_count": bookings_today.count(),
        "pending_bookings_count": pending_bookings.count(),
        "completed_bookings_count": completed_bookings.count(),
        "new_customers_count": new_customers.count(),
        "total_customers_count": total_customers,
        "projects_count": projects.count(),
        "messages_count": messages_count,
        "services_count": services_count,
        "subsidies_count": subsidies_count,
        "brands_count": brands_count,
        "recent_bookings": Booking.objects.all().order_by("-created_at")[:5],
        "recent_customers": User.objects.filter(role="customer").order_by("-date_joined")[:5],
    }
    return render(request, "dashboards/admin.html", context)

# Super Admin Dashboard
@super_admin_required
def super_admin_dashboard(request):
    from management.models import Booking, Project, ContactMessage, Service, GovernmentSubsidy, Brand
    from django.db.models import Sum

    total_customers = User.objects.filter(role="customer").count()
    total_bookings = Booking.objects.count()
    pending_bookings = Booking.objects.filter(status="pending").count()
    completed_bookings = Booking.objects.filter(status="completed")

    # Estimate revenue from completed bookings
    revenue = 0
    for b in completed_bookings:
        if b.service:
            revenue += float(b.service.estimated_cost)

    # Status counts for bar chart
    status_counts = {
        "pending": Booking.objects.filter(status="pending").count(),
        "verified": Booking.objects.filter(status="verified").count(),
        "assigned": Booking.objects.filter(status="assigned").count(),
        "installation": Booking.objects.filter(status="installation").count(),
        "completed": completed_bookings.count(),
    }

    recent_bookings = Booking.objects.all().order_by("-created_at")[:5]

    context = {
        "total_customers": total_customers,
        "total_bookings": total_bookings,
        "pending_bookings": pending_bookings,
        "revenue": revenue,
        "status_counts": status_counts,
        "recent_bookings": recent_bookings,
    }
    return render(request, "dashboards/super_admin.html", context)

# Profile Edit View
@login_required
def profile_view(request):
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("dashboard")
        else:
            messages.error(request, "Error updating profile.")
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, "accounts/profile.html", {"form": form})
