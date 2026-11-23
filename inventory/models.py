import os
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models.signals import post_save
from django.dispatch import receiver
from PIL import Image


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('electronics', 'Electronics'),
        ('food', 'Food & Beverage'),
        ('clothing', 'Clothing'),
        ('stationery', 'Stationery'),
        ('other', 'Other'),
    ]

    product_name = models.CharField(max_length=100)
    product_id = models.CharField(max_length=20, unique=True)
    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    supplier_email = models.EmailField()
    contact_number = models.CharField(max_length=10)

    class Meta:
        ordering = ['id']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def __str__(self):
        return self.product_name


# ==============================================================================
# EXPERIMENT 7: USER PROFILE IMAGE & VALIDATIONS
# ==============================================================================

def validate_profile_image(image):
    """
    Image validation rule for Lab Experiment 7:
    1. Size limit: Maximum 2MB.
    2. Format check: Only .jpg, .jpeg, .png, .webp, .gif allowed.
    3. Image integrity check via Pillow.
    """
    max_size_mb = 2
    if image.size > max_size_mb * 1024 * 1024:
        raise ValidationError(
            f"Image size exceeds {max_size_mb}MB limit ({image.size / (1024 * 1024):.2f}MB). Please upload a smaller image."
        )

    ext = os.path.splitext(image.name)[1].lower()
    valid_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
    if ext not in valid_extensions:
        raise ValidationError(
            f"Unsupported file format '{ext}'. Allowed formats: JPG, JPEG, PNG, WEBP, GIF."
        )

    # Verify image integrity with Pillow
    try:
        img = Image.open(image)
        img.verify()
    except Exception:
        raise ValidationError("Uploaded file is not a valid image or is corrupted.")


class Profile(models.Model):
    ROLE_CHOICES = [
        ('Inventory Manager', 'Inventory Manager'),
        ('Warehouse Supervisor', 'Warehouse Supervisor'),
        ('Procurement Officer', 'Procurement Officer'),
        ('Store Associate', 'Store Associate'),
        ('Administrator', 'Administrator'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(
        upload_to='profile_images/',
        validators=[validate_profile_image],
        blank=True,
        null=True
    )
    bio = models.TextField(max_length=300, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='Inventory Manager', blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def avatar_url(self):
        """Safe URL accessor returning uploaded avatar or None."""
        if self.avatar and hasattr(self.avatar, 'url'):
            return self.avatar.url
        return None

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Auto-resize avatar to standard square (max 400x400) if a file was uploaded
        if self.avatar:
            try:
                img_path = self.avatar.path
                if os.path.exists(img_path):
                    img = Image.open(img_path)
                    if img.height > 400 or img.width > 400:
                        output_size = (400, 400)
                        img.thumbnail(output_size, Image.Resampling.LANCZOS)
                        img.save(img_path)
            except Exception:
                pass


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Django Signal to automatically create or ensure a Profile exists
    whenever a User record is created or saved.
    """
    if created:
        Profile.objects.create(user=instance)
    else:
        Profile.objects.get_or_create(user=instance)
