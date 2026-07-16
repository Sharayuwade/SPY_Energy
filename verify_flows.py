import os, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'spy_energy.settings'
django.setup()

from django.test import Client, TestCase

c = Client()

print("=" * 60)
print(" SPY ENERGY - Authenticated Flow Verification")
print("=" * 60)

# 1. Customer login + dashboard
print("\n--- Customer Flow ---")
resp = c.post('/auth/login/', {'username': 'customer', 'password': 'customerpassword'}, follow=True)
final_url = resp.redirect_chain[-1][0] if resp.redirect_chain else 'no-redirect'
print(f"  Login POST -> followed to: {final_url} (HTTP {resp.status_code})")
assert resp.status_code == 200
assert 'Customer Dashboard' in resp.content.decode()
print("  Customer Dashboard content: VERIFIED")

# 2. Booking creation
from management.models import Category, Service, AvailableSlot
cat = Category.objects.first()
svc = Service.objects.filter(category=cat).first()
slot = AvailableSlot.objects.filter(is_booked=False).first()

resp = c.post('/management/bookings/create/', {
    'category': cat.id,
    'service': svc.id,
    'available_slot': slot.id,
    'address': '123 Solar Road, Ahmedabad, Gujarat'
}, follow=True)
final_url = resp.redirect_chain[-1][0] if resp.redirect_chain else 'no-redirect'
print(f"  Booking POST -> followed to: {final_url} (HTTP {resp.status_code})")
assert resp.status_code == 200

from management.models import Booking
booking = Booking.objects.filter(customer__username='customer').order_by('-created_at').first()
print(f"  Booking created: {booking.booking_id} | Status: {booking.get_status_display()}")
assert booking.booking_id.startswith('SPY')
print("  Booking ID format: VERIFIED")

# 3. Verify slot marked as booked
slot.refresh_from_db()
assert slot.is_booked == True
print("  Slot auto-booked: VERIFIED")

# 4. Customer dashboard now shows booking
resp = c.get('/auth/dashboard/customer/')
assert resp.status_code == 200
assert booking.booking_id in resp.content.decode()
print(f"  Customer dashboard shows {booking.booking_id}: VERIFIED")

# 5. Logout + Super Admin login
c.get('/auth/logout/')
print("\n--- Super Admin Flow ---")
resp = c.post('/auth/login/', {'username': 'admin', 'password': 'adminpassword'}, follow=True)
final_url = resp.redirect_chain[-1][0] if resp.redirect_chain else 'no-redirect'
print(f"  Login POST -> followed to: {final_url} (HTTP {resp.status_code})")
assert resp.status_code == 200
assert 'Super Admin' in resp.content.decode()
print("  Super Admin Dashboard content: VERIFIED")

# 6. Process booking - assign engineer
resp = c.post(f'/management/bookings/update/{booking.pk}/', {
    'status': 'assigned',
    'engineer_name': 'Rajesh Patel',
    'engineer_phone': '+919876500000',
}, follow=True)
print(f"  Booking update POST -> HTTP {resp.status_code}")
booking.refresh_from_db()
print(f"  Booking {booking.booking_id} status: {booking.get_status_display()}")
print(f"  Engineer: {booking.engineer_name} | Phone: {booking.engineer_phone}")
assert booking.status == 'assigned'
assert booking.engineer_name == 'Rajesh Patel'
print("  Engineer assignment: VERIFIED")

# 7. Soft delete a service
test_svc = Service.objects.last()
svc_name = test_svc.name
print(f"\n--- Soft Delete & Recycle Bin ---")
print(f"  Before delete: {Service.objects.count()} services visible")
resp = c.get(f'/management/services/delete/{test_svc.pk}/', follow=True)
print(f"  After soft-delete '{svc_name}': {Service.objects.count()} services visible")
assert Service.all_objects.filter(is_deleted=True, name=svc_name).exists()
print("  Soft delete: VERIFIED")

# 8. Restore from recycle bin
deleted_svc = Service.all_objects.get(is_deleted=True, name=svc_name)
resp = c.get(f'/management/recycle-bin/restore/Service/{deleted_svc.pk}/', follow=True)
print(f"  After restore: {Service.objects.count()} services visible")
assert Service.objects.filter(name=svc_name).exists()
print("  Recycle Bin restore: VERIFIED")

# 9. Admin role (no delete)
c.get('/auth/logout/')
print("\n--- Admin (staff) Role Check ---")
resp = c.post('/auth/login/', {'username': 'staff', 'password': 'staffpassword'}, follow=True)
final_url = resp.redirect_chain[-1][0] if resp.redirect_chain else 'no-redirect'
print(f"  Login POST -> followed to: {final_url} (HTTP {resp.status_code})")
assert resp.status_code == 200
assert 'Admin Dashboard' in resp.content.decode()
print("  Admin Dashboard content: VERIFIED")

# 10. Admin tries to delete -> should be denied
svc_to_try = Service.objects.first()
count_before = Service.objects.count()
resp = c.get(f'/management/services/delete/{svc_to_try.pk}/', follow=True)
count_after = Service.objects.count()
assert count_before == count_after  # no deletion happened
print("  Admin delete blocked: VERIFIED (service count unchanged)")

c.get('/auth/logout/')

print("\n" + "=" * 60)
print(" ALL FLOW CHECKS PASSED SUCCESSFULLY!")
print("=" * 60)
