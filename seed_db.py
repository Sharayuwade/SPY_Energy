import os
import django
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spy_energy.settings')
django.setup()

from django.contrib.auth import get_user_model
from management.models import Category, Service, AvailableSlot, GovernmentSubsidy, SystemSetting, Brand

User = get_user_model()

def seed():
    print("Seeding database...")

    # 1. Create Default Settings
    SystemSetting.get_settings()
    print("Initialized SystemSettings.")

    # 1.5 Create Brands
    brands = [
        {"name": "Tata Power Solar", "description": "India's leading solar energy company.", "website": "https://www.tatapowersolar.com/"},
        {"name": "Adani Solar", "description": "Top solar panel manufacturer in India.", "website": "https://www.adanisolar.com/"},
        {"name": "Waaree Energies", "description": "Largest solar panel manufacturer in India.", "website": "https://www.waaree.com/"},
        {"name": "Vikram Solar", "description": "Tier 1 solar module manufacturer.", "website": "https://www.vikramsolar.com/"},
        {"name": "Loom Solar", "description": "Premium solar brand offering latest technology.", "website": "https://www.loomsolar.com/"}
    ]
    for b in brands:
        obj, created = Brand.objects.get_or_create(
            name=b["name"],
            defaults={"description": b["description"], "website": b["website"]}
        )
        if created:
            print(f"Created Brand: {obj.name}")

    # 1. Create Default Settings
    SystemSetting.get_settings()
    print("Initialized SystemSettings.")

    # 2. Create Users
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser(
            username="admin",
            email="admin@spyenergy.com",
            password="adminpassword",
            role="super_admin",
            phone_number="+919876543210",
            city="Amravati",
            state="Maharashtra"
        )
        print("Created Super Admin user: admin / adminpassword")

    if not User.objects.filter(username="staff").exists():
        User.objects.create_user(
            username="staff",
            email="staff@spyenergy.com",
            password="staffpassword",
            role="admin",
            phone_number="+919999999999",
            city="Jaipur",
            state="Rajasthan"
        )
        print("Created Admin user: staff / staffpassword")

    if not User.objects.filter(username="customer").exists():
        User.objects.create_user(
            username="customer",
            email="customer@spyenergy.com",
            password="customerpassword",
            role="customer",
            phone_number="+918888888888",
            city="Ahmedabad",
            state="Gujarat"
        )
        print("Created Customer user: customer / customerpassword")

    # 3. Create Categories
    categories = [
        {
            "name": "On Grid",
            "slug": "on-grid",
            "description": "Grid-tied solar systems that save on bills and feed surplus energy back to the government grid."
        },
        {
            "name": "Off Grid",
            "slug": "off-grid",
            "description": "Battery backed solar installations that provide absolute power independence without any grid connection."
        },
        {
            "name": "Hybrid",
            "slug": "hybrid",
            "description": "The best of both worlds: connected to grid with battery backup to supply electricity during blackouts."
        },
        {
            "name": "Solar Pump",
            "slug": "solar-pump",
            "description": "DC/AC solar-powered agricultural pumps designed specifically for farmers to irrigate lands efficiently."
        }
    ]

    cat_objs = {}
    for c in categories:
        obj, created = Category.objects.get_or_create(
            name=c["name"],
            defaults={"slug": c["slug"], "description": c["description"]}
        )
        cat_objs[c["name"]] = obj
        if created:
            print(f"Created Category: {obj.name}")

    # 4. Create Services
    services = [
        {
            "category": cat_objs["On Grid"],
            "name": "3kW Residential On-Grid Solar",
            "description": "Perfect for average Indian families. Generates approx 360 units of electricity per month and qualifies for 40% government subsidy.",
            "capacity_kw": 3.0,
            "estimated_cost": 160000.00
        },
        {
            "category": cat_objs["On Grid"],
            "name": "5kW Residential On-Grid Solar",
            "description": "Excellent for larger families running multiple AC units. Generates approx 600 units of electricity per month.",
            "capacity_kw": 5.0,
            "estimated_cost": 240000.00
        },
        {
            "category": cat_objs["Off Grid"],
            "name": "3kW Off-Grid Battery Solar System",
            "description": "Provides total grid independence with high-performance battery banks. Recommended for areas experiencing frequent power cuts.",
            "capacity_kw": 3.0,
            "estimated_cost": 260000.00
        },
        {
            "category": cat_objs["Hybrid"],
            "name": "10kW Commercial Hybrid Solar",
            "description": "Heavy-duty commercial system. Features automatic transfer switches, grid tieback, and critical load battery backup.",
            "capacity_kw": 10.0,
            "estimated_cost": 650000.00
        },
        {
            "category": cat_objs["Solar Pump"],
            "name": "7.5 HP Agricultural Solar Pump",
            "description": "Designed for farmers. Operates completely on direct solar power with zero fuel costs. Drives high flow rates for farming fields.",
            "capacity_kw": 5.5,
            "estimated_cost": 380000.00
        }
    ]

    for s in services:
        obj, created = Service.objects.get_or_create(
            name=s["name"],
            defaults={
                "category": s["category"],
                "description": s["description"],
                "capacity_kw": s["capacity_kw"],
                "estimated_cost": s["estimated_cost"]
            }
        )
        if created:
            print(f"Created Service: {obj.name}")

    # 5. Create Subsidies
    subsidies = [
        {
            "scheme_name": "PM Surya Ghar Muft Bijli Yojana",
            "state": "National",
            "percentage": 40.00,
            "eligibility": "Resident individual homeowners with clear rooftop ownership, active utility connection, and roof size of min 200 sq. ft.",
            "documents_required": "Aadhaar Card, Copy of Latest Electricity Bill, Bank Account Passbook, Rooftop site photos."
        },
        {
            "scheme_name": "MNRE Rooftop Subsidy Phase-II",
            "state": "National",
            "percentage": 30.00,
            "eligibility": "Group Housing Societies (GHS) and Residential Welfare Associations (RWA) installing common rooftop systems up to 500 kW.",
            "documents_required": "Society registration certificate, Common electricity connection bill, society PAN, resolution document."
        },
        {
            "scheme_name": "Gujarat Solar Subsidy Scheme",
            "state": "Gujarat",
            "percentage": 45.00,
            "eligibility": "Residential consumers residing in Gujarat state with rooftop connection load up to 10kW.",
            "documents_required": "Gujarat electricity bill, Aadhaar card, bank proof"
        }
    ]

    for sub in subsidies:
        obj, created = GovernmentSubsidy.objects.get_or_create(
            scheme_name=sub["scheme_name"],
            defaults={
                "state": sub["state"],
                "percentage": sub["percentage"],
                "eligibility": sub["eligibility"],
                "documents_required": sub["documents_required"]
            }
        )
        if created:
            print(f"Created GovernmentSubsidy: {obj.scheme_name}")

    # 6. Create Available Slots (next 10 days)
    today = date.today()
    slots_created = 0
    for i in range(1, 11):
        target_date = today + timedelta(days=i)
        for ts in ["Morning (9 AM - 12 PM)", "Afternoon (1 PM - 4 PM)"]:
            obj, created = AvailableSlot.objects.get_or_create(
                date=target_date,
                time_slot=ts,
                defaults={"is_booked": False}
            )
            if created:
                slots_created += 1
    print(f"Created {slots_created} Available Slots.")
    
    print("Database seeding completed successfully.")

if __name__ == '__main__':
    seed()
