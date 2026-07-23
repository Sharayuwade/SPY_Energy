from django.shortcuts import render, redirect
from django.contrib import messages
from management.models import Category, Service, GovernmentSubsidy, Project, ContactMessage
from management.forms import ContactMessageForm

def home_view(request):
    categories = Category.objects.all()[:4]
    projects = Project.objects.filter(status="completed")[:3]
    subsidies = GovernmentSubsidy.objects.all()[:3]
    
    context = {
        "categories": categories,
        "projects": projects,
        "subsidies": subsidies,
    }
    return render(request, "core/home.html", context)


def about_view(request):
    return render(request, "core/about.html")


def services_view(request):
    categories = Category.objects.prefetch_related("services").all()
    from management.models import Brand
    brands = Brand.objects.filter(is_active=True).order_by("name")
    return render(request, "core/services.html", {"categories": categories, "brands": brands})


def subsidies_view(request):
    subsidies = GovernmentSubsidy.objects.all().order_by("-last_updated")
    return render(request, "core/subsidies.html", {"subsidies": subsidies})


def calculator_view(request):
    return render(request, "core/calculator.html")


def projects_view(request):
    projects = Project.objects.all().order_by("-id")
    return render(request, "core/projects.html", {"projects": projects})


def contact_view(request):
    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent successfully. We will get back to you soon!")
            return redirect("contact")
        else:
            messages.error(request, "There was an error sending your message. Please verify your input.")
    else:
        form = ContactMessageForm()
    return render(request, "core/contact.html", {"form": form})
