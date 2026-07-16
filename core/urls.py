from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("about/", views.about_view, name="about"),
    path("services/", views.services_view, name="services"),
    path("subsidies/", views.subsidies_view, name="subsidies"),
    path("calculator/", views.calculator_view, name="calculator"),
    path("projects/", views.projects_view, name="projects"),
    path("contact/", views.contact_view, name="contact"),
]
