from django.test import TestCase, Client
from django.urls import reverse
from django.contrib import admin
from django.contrib.auth.models import User
from inventory.models import Product, Profile

class ProductModelTest(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            product_id='TEST001',
            product_name='Test Keyboard',
            category='electronics',
            quantity=10,
            price=999.50,
            supplier_email='keyboard@test.com',
            contact_number='9876543210'
        )

    def test_product_creation(self):
        self.assertEqual(self.product.product_name, 'Test Keyboard')
        self.assertEqual(self.product.product_id, 'TEST001')
        self.assertEqual(self.product.category, 'electronics')
        self.assertEqual(self.product.quantity, 10)
        self.assertEqual(float(self.product.price), 999.50)
        self.assertEqual(self.product.supplier_email, 'keyboard@test.com')
        self.assertEqual(self.product.contact_number, '9876543210')

    def test_str_method(self):
        self.assertEqual(str(self.product), 'Test Keyboard')


class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.p1 = Product.objects.create(
            product_id='INV001',
            product_name='Premium Milk',
            category='food',
            quantity=5,
            price=60.00,
            supplier_email='dairy@farm.com',
            contact_number='9988776655'
        )
        self.p2 = Product.objects.create(
            product_id='INV002',
            product_name='Out of Stock Bread',
            category='food',
            quantity=0,
            price=45.00,
            supplier_email='bakery@fresh.com',
            contact_number='9988776656'
        )

    def test_home_view(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')
        self.assertContains(response, 'StockEase')
        self.assertContains(response, 'Take Control of')

    def test_product_list_view(self):
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'product.html')
        self.assertContains(response, 'Premium Milk')
        self.assertContains(response, 'Out of Stock Bread')
        self.assertContains(response, '✓ In Stock')
        self.assertContains(response, '⚠ Out of Stock')

    def test_product_search_filter(self):
        response = self.client.get(reverse('product_list') + '?search=Bread')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Out of Stock Bread')
        self.assertNotContains(response, 'Premium Milk')

    def test_product_category_filter(self):
        response = self.client.get(reverse('product_list') + '?category=electronics')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Premium Milk')

    def test_validation_view(self):
        response = self.client.get(reverse('validation'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'validation.html')
        self.assertContains(response, 'SYSTEM VALIDATION')
        self.assertContains(response, 'Inventory Validation')
        self.assertContains(response, 'Total Products')
        self.assertContains(response, 'Premium Milk')
        self.assertContains(response, '₹60.00')


class AdminRegistrationTest(TestCase):
    def test_product_admin_registered(self):
        self.assertIn(Product, admin.site._registry)
        model_admin = admin.site._registry[Product]
        self.assertEqual(
            model_admin.list_display,
            (
                'product_id',
                'product_name',
                'category',
                'quantity',
                'price',
                'supplier_email',
                'contact_number',
            )
        )
        self.assertEqual(model_admin.search_fields, ('product_id', 'product_name', 'supplier_email'))
        self.assertEqual(model_admin.list_filter, ('category',))


class UserAuthenticationTest(TestCase):
    """
    Test suite for Experiment 6: User Authentication System (Signup, Login, Logout).
    """
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='johndoe',
            email='johndoe@example.com',
            password='SecretPassword123!',
            first_name='John',
            last_name='Doe'
        )

    def test_signup_page_loads(self):
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'signup.html')
        self.assertContains(response, 'Create Your Account')
        self.assertContains(response, 'Register Account')

    def test_signup_successful(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password1': 'StrongP@ss1234',
            'password2': 'StrongP@ss1234',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='newuser').exists())
        # Check that new user is logged in automatically
        self.assertEqual(response.context['user'].username, 'newuser')
        self.assertContains(response, 'Account created successfully!')

    def test_signup_password_mismatch(self):
        response = self.client.post(reverse('signup'), {
            'username': 'mismatchuser',
            'email': 'mismatch@example.com',
            'password1': 'PassOne123!',
            'password2': 'PassTwo456!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='mismatchuser').exists())
        self.assertFormError(response.context['form'], 'password2', "The two password fields didn’t match.")

    def test_signup_duplicate_username(self):
        response = self.client.post(reverse('signup'), {
            'username': 'johndoe',
            'email': 'different@example.com',
            'password1': 'StrongP@ss1234',
            'password2': 'StrongP@ss1234',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'username', 'A user with that username already exists.')

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')
        self.assertContains(response, 'Welcome Back')
        self.assertContains(response, 'Sign In to StockEase')

    def test_login_successful(self):
        response = self.client.post(reverse('login'), {
            'username': 'johndoe',
            'password': 'SecretPassword123!',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['user'].username, 'johndoe')
        self.assertContains(response, 'Welcome back')

    def test_login_invalid_password(self):
        response = self.client.post(reverse('login'), {
            'username': 'johndoe',
            'password': 'WrongPassword!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_logout(self):
        self.client.login(username='johndoe', password='SecretPassword123!')
        response = self.client.get(reverse('logout'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['user'].is_authenticated)
        self.assertContains(response, 'You have been logged out')

    def test_navbar_authenticated_user_display(self):
        self.client.login(username='johndoe', password='SecretPassword123!')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'johndoe')
        self.assertContains(response, reverse('logout'))

    def test_navbar_anonymous_user_display(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('login'))
        self.assertContains(response, reverse('signup'))


class ProductCRUDTest(TestCase):
    """
    Test suite for Experiment 5: Perform CRUD Operations Using Django ORM.
    """
    def setUp(self):
        self.client = Client()
        self.product = Product.objects.create(
            product_id='TEST-CRUD-01',
            product_name='Mechanical Keyboard',
            category='electronics',
            quantity=15,
            price=2499.00,
            supplier_email='tech@supplies.com',
            contact_number='9876543210'
        )

    def test_crud_dashboard_loads(self):
        response = self.client.get(reverse('crud_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'crud_dashboard.html')
        self.assertContains(response, 'CRUD Operations')
        self.assertContains(response, 'Mechanical Keyboard')

    def test_product_create_get(self):
        response = self.client.get(reverse('product_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'product_form.html')
        self.assertContains(response, 'Add New Product')

    def test_product_create_post_success(self):
        # [C] CREATE Operation
        response = self.client.post(reverse('product_create'), {
            'product_id': 'NEW-002',
            'product_name': 'Gaming Headset',
            'category': 'electronics',
            'quantity': 20,
            'price': '3499.50',
            'supplier_email': 'audio@gaming.com',
            'contact_number': '9123456780',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Product.objects.filter(product_id='NEW-002').exists())
        created = Product.objects.get(product_id='NEW-002')
        self.assertEqual(created.product_name, 'Gaming Headset')
        self.assertContains(response, 'Gaming Headset')

    def test_product_create_invalid_phone(self):
        response = self.client.post(reverse('product_create'), {
            'product_id': 'BAD-001',
            'product_name': 'Bad Product',
            'category': 'electronics',
            'quantity': 5,
            'price': '100.00',
            'supplier_email': 'test@bad.com',
            'contact_number': '12345',  # Invalid length (not 10 digits)
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Product.objects.filter(product_id='BAD-001').exists())
        self.assertFormError(response.context['form'], 'contact_number', 'Contact number must be exactly 10 numeric digits.')

    def test_product_detail_read(self):
        # [R] READ Single Record Operation
        response = self.client.get(reverse('product_detail', args=[self.product.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'product_detail.html')
        self.assertContains(response, 'Mechanical Keyboard')
        self.assertContains(response, 'TEST-CRUD-01')
        self.assertContains(response, 'Unit Price')

    def test_product_update_get(self):
        # [U] UPDATE GET Operation
        response = self.client.get(reverse('product_update', args=[self.product.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'product_form.html')
        self.assertContains(response, 'Edit Product')
        self.assertEqual(response.context['form'].instance, self.product)

    def test_product_update_post_success(self):
        # [U] UPDATE POST Operation
        response = self.client.post(reverse('product_update', args=[self.product.id]), {
            'product_id': 'TEST-CRUD-01',
            'product_name': 'Mechanical RGB Keyboard',
            'category': 'electronics',
            'quantity': 25,
            'price': '2999.00',
            'supplier_email': 'tech@supplies.com',
            'contact_number': '9876543210',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.product_name, 'Mechanical RGB Keyboard')
        self.assertEqual(self.product.quantity, 25)
        self.assertEqual(float(self.product.price), 2999.00)

    def test_product_delete_get(self):
        # [D] DELETE GET Operation (Confirmation page)
        response = self.client.get(reverse('product_delete', args=[self.product.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'product_confirm_delete.html')
        self.assertContains(response, 'Confirm Product Deletion')
        self.assertContains(response, 'Mechanical Keyboard')

    def test_product_delete_post_success(self):
        # [D] DELETE POST Operation
        prod_id = self.product.id
        response = self.client.post(reverse('product_delete', args=[prod_id]), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Product.objects.filter(id=prod_id).exists())
        self.assertContains(response, 'deleted successfully')


class ProfileImageAndValidationTest(TestCase):
    """
    Test suite for Experiment 7: Upload and manage user profile images and Validations.
    """
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='sarahconnor',
            email='sarah@skynet.com',
            password='TerminatorPassword123!',
            first_name='Sarah',
            last_name='Connor'
        )

    def test_profile_auto_created_signal(self):
        # Verification that post_save signal created a Profile record automatically
        self.assertTrue(Profile.objects.filter(user=self.user).exists())
        self.assertEqual(self.user.profile.role, 'Inventory Manager')

    def test_profile_requires_login(self):
        # Unauthenticated user should be redirected to login
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_profile_page_loads(self):
        self.client.login(username='sarahconnor', password='TerminatorPassword123!')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertContains(response, 'User Profile &amp; Image Management')
        self.assertContains(response, 'sarahconnor')
        self.assertContains(response, 'Max File Size:')

    def test_profile_update_info(self):
        self.client.login(username='sarahconnor', password='TerminatorPassword123!')
        response = self.client.post(reverse('profile'), {
            'username': 'sarahconnor',
            'first_name': 'Sarah',
            'last_name': 'Reese',
            'email': 'sarah.reese@skynet.com',
            'role': 'Warehouse Supervisor',
            'phone_number': '9876501234',
            'bio': 'Logistics lead for primary distribution hub.',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.last_name, 'Reese')
        self.assertEqual(self.user.email, 'sarah.reese@skynet.com')
        self.assertEqual(self.user.profile.role, 'Warehouse Supervisor')
        self.assertEqual(self.user.profile.bio, 'Logistics lead for primary distribution hub.')

    def test_profile_image_valid_upload(self):
        import io
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile

        # Create a small valid test PNG image in memory
        img_io = io.BytesIO()
        test_img = Image.new('RGB', (120, 120), color='purple')
        test_img.save(img_io, format='PNG')
        img_io.seek(0)
        uploaded_file = SimpleUploadedFile('avatar.png', img_io.read(), content_type='image/png')

        self.client.login(username='sarahconnor', password='TerminatorPassword123!')
        response = self.client.post(reverse('profile'), {
            'username': 'sarahconnor',
            'first_name': 'Sarah',
            'last_name': 'Connor',
            'email': 'sarah@skynet.com',
            'role': 'Inventory Manager',
            'phone_number': '9876543210',
            'bio': 'Active member',
            'avatar': uploaded_file,
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.user.profile.refresh_from_db()
        self.assertTrue(bool(self.user.profile.avatar))
        self.assertIn('avatar', self.user.profile.avatar.name)

    def test_profile_image_invalid_extension_rejected(self):
        import io
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        # Valid image data with an unsupported extension (.exe)
        img_io = io.BytesIO()
        test_img = Image.new('RGB', (60, 60), color='green')
        test_img.save(img_io, format='PNG')
        img_io.seek(0)
        fake_file = SimpleUploadedFile('avatar.exe', img_io.read(), content_type='image/png')

        self.client.login(username='sarahconnor', password='TerminatorPassword123!')
        response = self.client.post(reverse('profile'), {
            'username': 'sarahconnor',
            'email': 'sarah@skynet.com',
            'avatar': fake_file,
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue('avatar' in response.context['p_form'].errors)
        self.assertTrue(
            any('not allowed' in str(err).lower() or 'unsupported' in str(err).lower()
                for err in response.context['p_form'].errors['avatar'])
        )

    def test_profile_image_oversized_rejected(self):
        import io
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile

        # Create a valid image exceeding 2MB using uncompressed BMP format (2.35MB)
        img_io = io.BytesIO()
        big_img = Image.new('RGB', (900, 900), color='red')
        big_img.save(img_io, format='BMP')
        img_io.seek(0)
        large_file = SimpleUploadedFile('large_photo.png', img_io.read(), content_type='image/png')

        self.client.login(username='sarahconnor', password='TerminatorPassword123!')
        response = self.client.post(reverse('profile'), {
            'username': 'sarahconnor',
            'email': 'sarah@skynet.com',
            'avatar': large_file,
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue('avatar' in response.context['p_form'].errors)
        self.assertIn('exceeds 2MB', str(response.context['p_form'].errors['avatar']))


# ==============================================================================
# EXPERIMENT 8: PAGINATION CONCEPT TO DISPLAY MULTIPLE RECORDS EFFICIENTLY
# ==============================================================================

class ProductPaginationTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Seed 12 sample products across categories
        self.products = []
        for i in range(1, 13):
            cat = 'electronics' if i % 2 == 0 else 'stationery'
            p = Product.objects.create(
                product_id=f'PAG-SKU-{i:03d}',
                product_name=f'Paginator Item {i}',
                category=cat,
                quantity=10 + i,
                price=100.00 * i,
                supplier_email=f'supplier{i}@inventory.com',
                contact_number='9876543210'
            )
            self.products.append(p)

    def test_default_pagination_first_page(self):
        """Page 1 should serve 5 items by default and indicate 3 total pages."""
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('page_obj', response.context)
        page_obj = response.context['page_obj']
        paginator = response.context['paginator']

        self.assertEqual(paginator.count, 12)
        self.assertEqual(paginator.num_pages, 3)
        self.assertEqual(len(page_obj), 5)
        self.assertEqual(page_obj.number, 1)
        self.assertTrue(page_obj.has_next())
        self.assertFalse(page_obj.has_previous())
        self.assertEqual(page_obj.start_index(), 1)
        self.assertEqual(page_obj.end_index(), 5)

    def test_pagination_second_page(self):
        """Page 2 should serve items 6 through 10 with both prev and next available."""
        response = self.client.get(reverse('product_list'), {'page': 2})
        self.assertEqual(response.status_code, 200)
        page_obj = response.context['page_obj']

        self.assertEqual(page_obj.number, 2)
        self.assertEqual(len(page_obj), 5)
        self.assertTrue(page_obj.has_next())
        self.assertTrue(page_obj.has_previous())
        self.assertEqual(page_obj.start_index(), 6)
        self.assertEqual(page_obj.end_index(), 10)

    def test_pagination_last_page(self):
        """Page 3 should serve the remaining 2 items with no next page."""
        response = self.client.get(reverse('product_list'), {'page': 3})
        self.assertEqual(response.status_code, 200)
        page_obj = response.context['page_obj']

        self.assertEqual(page_obj.number, 3)
        self.assertEqual(len(page_obj), 2)
        self.assertFalse(page_obj.has_next())
        self.assertTrue(page_obj.has_previous())
        self.assertEqual(page_obj.start_index(), 11)
        self.assertEqual(page_obj.end_index(), 12)

    def test_page_not_an_integer_fallback(self):
        """Requesting ?page=invalid_string should deliver page 1 (PageNotAnInteger)."""
        response = self.client.get(reverse('product_list'), {'page': 'non_numeric_page'})
        self.assertEqual(response.status_code, 200)
        page_obj = response.context['page_obj']
        self.assertEqual(page_obj.number, 1)

    def test_empty_page_out_of_range_fallback(self):
        """Requesting ?page=9999 should deliver the last page (EmptyPage)."""
        response = self.client.get(reverse('product_list'), {'page': 9999})
        self.assertEqual(response.status_code, 200)
        page_obj = response.context['page_obj']
        self.assertEqual(page_obj.number, 3)

    def test_custom_per_page_selection(self):
        """Specifying ?per_page=3 should yield 4 pages with 3 items on page 1."""
        response = self.client.get(reverse('product_list'), {'per_page': 3, 'page': 1})
        self.assertEqual(response.status_code, 200)
        page_obj = response.context['page_obj']
        paginator = response.context['paginator']

        self.assertEqual(paginator.num_pages, 4)
        self.assertEqual(len(page_obj), 3)

    def test_pagination_with_search_filter(self):
        """Search query should reduce total paginated count and retain search context."""
        response = self.client.get(reverse('product_list'), {'search': 'Paginator Item 1'})
        self.assertEqual(response.status_code, 200)
        paginator = response.context['paginator']
        # Items matching: Item 1, Item 10, Item 11, Item 12 -> 4 matches
        self.assertEqual(paginator.count, 4)
        self.assertEqual(response.context['search_query'], 'Paginator Item 1')

    def test_crud_dashboard_paginated(self):
        """CRUD dashboard should also display paginated records."""
        response = self.client.get(reverse('crud_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('page_obj', response.context)
        self.assertIn('paginator', response.context)
        self.assertEqual(response.context['paginator'].count, 12)




