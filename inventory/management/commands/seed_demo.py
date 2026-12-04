from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from inventory.models import Product


class Command(BaseCommand):
    help = "Seed initial demo inventory products and admin account if missing."

    def handle(self, *args, **options):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@stockease.com", "admin123")
            self.stdout.write(self.style.SUCCESS("Created default admin superuser (admin / admin123)."))
        else:
            self.stdout.write("Admin user already exists; skipping superuser seed.")

        if Product.objects.exists():
            self.stdout.write("Products already exist; skipping demo seed.")
            return

        demo_products = [
            ("Wireless Mechanical Keyboard", "ELEC-101", "electronics", 24, Decimal("2499.00"), "supply@techgear.in", "9876543210"),
            ("USB-C Docking Hub", "ELEC-102", "electronics", 8, Decimal("1899.00"), "orders@voltcore.in", "9876543211"),
            ("Noise Cancelling Headset", "ELEC-103", "electronics", 15, Decimal("4299.00"), "support@audiopro.in", "9876543212"),
            ("Organic Assam Green Tea", "FOOD-201", "food", 42, Decimal("349.00"), "trade@assamleaf.in", "9876543213"),
            ("Artisan Roasted Coffee", "FOOD-202", "food", 6, Decimal("599.00"), "beans@coorgbrew.in", "9876543214"),
            ("Cotton Oxford Shirt", "CLTH-301", "clothing", 30, Decimal("1299.00"), "sales@loomcraft.in", "9876543215"),
            ("A4 Executive Notebook Pack", "STAT-401", "stationery", 55, Decimal("299.00"), "desk@paperline.in", "9876543216"),
            ("Ergonomic Desk Mat", "OTHR-501", "other", 18, Decimal("799.00"), "care@workspacelab.in", "9876543217"),
        ]

        for name, pid, cat, qty, price, email, phone in demo_products:
            Product.objects.create(
                product_name=name,
                product_id=pid,
                category=cat,
                quantity=qty,
                price=price,
                supplier_email=email,
                contact_number=phone,
            )

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(demo_products)} demo products."))
