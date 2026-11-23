import os
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from PIL import Image
from .models import Product, Profile


class SignUpForm(UserCreationForm):
    """
    Form for registering a new user in StockEase.
    Extends Django's secure UserCreationForm with email, names, and styled Bootstrap inputs.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'name@example.com',
            'autocomplete': 'email',
        })
    )
    first_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'First Name',
            'autocomplete': 'given-name',
        })
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'Last Name',
            'autocomplete': 'family-name',
        })
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'Choose a unique username',
                'autocomplete': 'username',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({
                'class': 'form-control custom-input',
                'placeholder': 'Create strong password',
                'autocomplete': 'new-password',
            })
            self.fields['password1'].help_text = (
                "At least 8 characters. Must not be too common or entirely numeric."
            )
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({
                'class': 'form-control custom-input',
                'placeholder': 'Confirm your password',
                'autocomplete': 'new-password',
            })
            self.fields['password2'].help_text = "Re-enter the exact password to confirm."

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email


class LoginForm(AuthenticationForm):
    """
    Form for authenticating existing users into StockEase.
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'Enter your username',
            'autocomplete': 'username',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
        })
    )


# ==============================================================================
# EXPERIMENT 5: DJANGO ORM CRUD FORM
# ==============================================================================

class ProductForm(forms.ModelForm):
    """
    Form for Creating and Updating Products using Django ORM (Experiment 5).
    Bound directly to the Product model.
    """
    class Meta:
        model = Product
        fields = [
            'product_id',
            'product_name',
            'category',
            'quantity',
            'price',
            'supplier_email',
            'contact_number',
        ]
        widgets = {
            'product_id': forms.TextInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'e.g. ELEC-001 (Unique SKU)',
            }),
            'product_name': forms.TextInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'e.g. Wireless Ergonomic Mouse',
            }),
            'category': forms.Select(attrs={
                'class': 'form-select custom-select',
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'e.g. 25',
                'min': '0',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'e.g. 1499.00',
                'step': '0.01',
                'min': '0',
            }),
            'supplier_email': forms.EmailInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'supplier@vendor.com',
            }),
            'contact_number': forms.TextInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': '10-digit phone number',
                'maxlength': '10',
            }),
        }

    def clean_contact_number(self):
        contact = self.cleaned_data.get('contact_number', '').strip()
        if not contact.isdigit() or len(contact) != 10:
            raise forms.ValidationError("Contact number must be exactly 10 numeric digits.")
        return contact


# ==============================================================================
# EXPERIMENT 7: USER PROFILE & IMAGE UPLOAD FORMS WITH VALIDATIONS
# ==============================================================================

class UserUpdateForm(forms.ModelForm):
    """
    Form for updating basic user account information (Username, Names, Email).
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'name@example.com',
        })
    )
    first_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'First Name',
        })
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control custom-input',
            'placeholder': 'Last Name',
        })
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'Username',
            }),
        }

    def __init__(self, *args, **kwargs):
        self.current_user = kwargs.get('instance')
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        existing = User.objects.filter(email__iexact=email)
        if self.current_user:
            existing = existing.exclude(pk=self.current_user.pk)
        if existing.exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email


class ProfileUpdateForm(forms.ModelForm):
    """
    Form for uploading and managing user profile avatar and additional fields (Exp 7).
    Applies strict file validations: size <= 2MB, format in [JPG, PNG, WEBP, GIF].
    """
    class Meta:
        model = Profile
        fields = ['avatar', 'role', 'phone_number', 'bio']
        widgets = {
            'avatar': forms.FileInput(attrs={
                'class': 'form-control custom-input',
                'accept': 'image/jpeg,image/png,image/webp,image/gif',
                'id': 'avatarFileInput',
            }),
            'role': forms.Select(attrs={
                'class': 'form-select custom-select',
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'e.g. 9876543210',
                'maxlength': '15',
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control custom-input',
                'placeholder': 'Brief professional bio or responsibilities in inventory...',
                'rows': 3,
                'maxlength': '300',
            }),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'size'):
            # 1. Size Validation (Max 2MB)
            max_size_mb = 2
            if avatar.size > max_size_mb * 1024 * 1024:
                raise forms.ValidationError(
                    f"Profile image size exceeds {max_size_mb}MB ({avatar.size / (1024 * 1024):.2f}MB). Please select a smaller photo."
                )

            # 2. File extension check
            ext = os.path.splitext(avatar.name)[1].lower()
            valid_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
            if ext not in valid_extensions:
                raise forms.ValidationError(
                    f"Unsupported image format '{ext}'. Allowed formats: JPG, JPEG, PNG, WEBP, GIF."
                )

            # 3. Image integrity check using Pillow
            try:
                img = Image.open(avatar)
                img.verify()
            except Exception:
                raise forms.ValidationError("The selected file is not a valid image or is damaged.")

        return avatar
