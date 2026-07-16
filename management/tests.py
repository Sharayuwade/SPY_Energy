from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Category, Service, AvailableSlot, Booking, GovernmentSubsidy

User = get_user_model()

class SpyEnergySystemTests(TestCase):
    
    def setUp(self):
        # Create different role accounts
        self.customer = User.objects.create_user(
            username="customer_user",
            email="customer@spyenergy.com",
            password="testpassword",
            role="customer",
            phone_number="+919999999999"
        )
        self.admin = User.objects.create_user(
            username="admin_user",
            email="admin@spyenergy.com",
            password="testpassword",
            role="admin"
        )
        self.super_admin = User.objects.create_superuser(
            username="super_user",
            email="super@spyenergy.com",
            password="testpassword"
        )

        # Create base master data
        self.category = Category.objects.create(
            name="On Grid Solar",
            slug="on-grid-solar",
            description="Tied to government utility grid"
        )
        self.service = Service.objects.create(
            category=self.category,
            name="3kW Rooftop System",
            description="3kW installation suitable for houses",
            capacity_kw=3.0,
            estimated_cost=180000.00
        )
        self.slot = AvailableSlot.objects.create(
            date=timezone.now().date(),
            time_slot="Morning (9 AM - 12 PM)",
            is_booked=False
        )

    def test_user_roles(self):
        """Verify user profiles and helper properties work as intended."""
        self.assertTrue(self.customer.is_customer)
        self.assertFalse(self.customer.is_admin_role)
        self.assertFalse(self.customer.is_super_admin)

        self.assertFalse(self.admin.is_customer)
        self.assertTrue(self.admin.is_admin_role)
        self.assertFalse(self.admin.is_super_admin)

        self.assertFalse(self.super_admin.is_customer)
        self.assertFalse(self.super_admin.is_admin_role)
        self.assertTrue(self.super_admin.is_super_admin)

    def test_soft_delete_and_restore(self):
        """Verify that soft-delete marks records correctly and hides them from standard managers."""
        # 1. Normal state: Category is visible
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(Category.all_objects.count(), 1)

        # 2. Soft Delete Category
        self.category.delete()
        
        # 3. Soft deleted categories should not appear in default manager, but should exist in database
        self.assertEqual(Category.objects.count(), 0)
        self.assertEqual(Category.all_objects.filter(is_deleted=True).count(), 1)
        
        # Verify specific deleted flag
        deleted_cat = Category.all_objects.get(id=self.category.id)
        self.assertTrue(deleted_cat.is_deleted)
        self.assertIsNotNone(deleted_cat.deleted_at)

        # 4. Restore Category
        deleted_cat.restore()
        self.assertEqual(Category.objects.count(), 1)
        self.assertFalse(deleted_cat.is_deleted)
        self.assertIsNone(deleted_cat.deleted_at)

    def test_booking_workflow(self):
        """Verify custom booking ID generation and automatic slot reservation."""
        # Check slot is initially open
        self.assertFalse(self.slot.is_booked)

        # Create Booking
        booking = Booking.objects.create(
            customer=self.customer,
            category=self.category,
            service=self.service,
            available_slot=self.slot,
            address="123 Test Street, New Delhi",
            status="pending"
        )

        # Check booking reference generated correctly
        self.assertEqual(booking.booking_id, "SPY1001")
        
        # Check slot is automatically marked as booked
        self.slot.refresh_from_db()
        self.assertTrue(self.slot.is_booked)

        # Create a second booking to test booking ID incremental logic
        slot2 = AvailableSlot.objects.create(
            date=timezone.now().date(),
            time_slot="Afternoon (1 PM - 4 PM)",
            is_booked=False
        )
        booking2 = Booking.objects.create(
            customer=self.customer,
            category=self.category,
            service=self.service,
            available_slot=slot2,
            address="456 Test Street, Noida"
        )
        self.assertEqual(booking2.booking_id, "SPY1002")
