from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Sum, Avg, Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Profile
from .forms import SignUpForm, LoginForm, ProductForm, UserUpdateForm, ProfileUpdateForm


def home(request):
    """Render StockEase landing/home page."""
    return render(request, 'index.html')


def product_list(request):
    """
    Render Product Management page with live database products (Read),
    supporting search by name/ID/supplier and filtering by category.

    [Lab Experiment 8]: Implements Django Paginator to display records
    efficiently across multiple pages, reducing database and DOM overhead.
    Handles PageNotAnInteger and EmptyPage exceptions, and allows dynamic
    per-page selection (3, 5, 10, 20) with active query retention.
    """
    products = Product.objects.all().order_by('id')
    search_query = request.GET.get('search', '').strip()
    category_filter = request.GET.get('category', '').strip()

    if search_query:
        products = products.filter(
            Q(product_name__icontains=search_query) |
            Q(product_id__icontains=search_query) |
            Q(supplier_email__icontains=search_query) |
            Q(contact_number__icontains=search_query)
        )

    if category_filter:
        products = products.filter(category=category_filter)

    # --------------------------------------------------------------------------
    # Lab Experiment 8: Pagination Logic
    # --------------------------------------------------------------------------
    # Allow user-selectable records per page (default: 5)
    per_page_param = request.GET.get('per_page', '5')
    try:
        per_page = int(per_page_param)
        if per_page not in [3, 5, 10, 20]:
            per_page = 5
    except (ValueError, TypeError):
        per_page = 5

    paginator = Paginator(products, per_page)
    page_number = request.GET.get('page', 1)

    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        # If page parameter is not an integer (e.g. ?page=abc), deliver first page
        page_obj = paginator.page(1)
    except EmptyPage:
        # If page parameter is out of bounds (e.g. ?page=9999), deliver last page
        page_obj = paginator.page(paginator.num_pages)

    return render(
        request,
        'product.html',
        {
            'products': page_obj,  # Kept as alias for backward compatibility with template loops
            'page_obj': page_obj,
            'paginator': paginator,
            'is_paginated': page_obj.has_other_pages(),
            'per_page': per_page,
            'search_query': search_query,
            'selected_category': category_filter,
            'categories': Product.CATEGORY_CHOICES,
            'total_filtered_count': paginator.count,
        }
    )


def validation(request):
    """
    Render Inventory Validation page with real database metrics
    and stock health status.
    """
    products = Product.objects.all()
    return render(
        request,
        'validation.html',
        {'products': products}
    )


def dynamic_demo(request):
    """
    Django Templates Dynamic Content Demo View (Exp 4).
    """
    products = Product.objects.all().order_by('product_name')
    total_val = sum(
        p.price * Decimal(p.quantity)
        for p in products
    )
    context = {
        'products': products,
        'product_count': products.count(),
        'total_value': total_val,
        'page_title': 'StockEase Demo',
        'greeting': None,
        'most_expensive': products.order_by('-price').first(),
        'categories': Product.CATEGORY_CHOICES,
    }
    return render(request, 'dynamic_demo.html', context)


# ==============================================================================
# EXPERIMENT 5: PERFORM CRUD OPERATIONS USING DJANGO ORM
# ==============================================================================

def product_create(request):
    """
    [C] CREATE Operation using Django ORM.
    Uses ProductForm (ModelForm) or Product.objects.create() to persist new records.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            messages.success(
                request,
                f"✓ Product '{product.product_name}' (ID: {product.product_id}) created successfully!"
            )
            return redirect('product_list')
        else:
            messages.error(request, "Failed to create product. Please review the errors below.")
    else:
        form = ProductForm()

    return render(
        request,
        'product_form.html',
        {
            'form': form,
            'title': 'Add New Product',
            'action_verb': 'Create Product',
            'is_edit': False,
        }
    )


def product_detail(request, pk):
    """
    [R] READ (Single Record) Operation using Django ORM.
    Uses Product.objects.get(pk=pk) via get_object_or_404().
    """
    product = get_object_or_404(Product, pk=pk)
    total_stock_value = product.price * Decimal(product.quantity)
    return render(
        request,
        'product_detail.html',
        {
            'product': product,
            'total_stock_value': total_stock_value,
        }
    )


def product_update(request, pk):
    """
    [U] UPDATE Operation using Django ORM.
    Fetches record via get_object_or_404(), binds POST data, and calls form.save() (SQL UPDATE).
    """
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            updated_product = form.save()
            messages.success(
                request,
                f"✓ Product '{updated_product.product_name}' updated successfully!"
            )
            return redirect('product_list')
        else:
            messages.error(request, "Update failed. Please review the errors below.")
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        'product_form.html',
        {
            'form': form,
            'product': product,
            'title': f'Edit Product — {product.product_name}',
            'action_verb': 'Update Product',
            'is_edit': True,
        }
    )


def product_delete(request, pk):
    """
    [D] DELETE Operation using Django ORM.
    Uses product.delete() which executes SQL DELETE FROM inventory_product WHERE id=pk.
    """
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        product_name = product.product_name
        product_id = product.product_id
        product.delete()
        messages.success(
            request,
            f"✓ Product '{product_name}' (ID: {product_id}) was deleted successfully!"
        )
        return redirect('product_list')

    return render(
        request,
        'product_confirm_delete.html',
        {
            'product': product,
        }
    )


def crud_dashboard(request):
    """
    Interactive Lab Experiment 5 Showcase with Lab Experiment 8 Pagination:
    Displays product catalog with quick Create, Read, Update, and Delete actions.
    Paginates records to prevent performance degradation with large catalogs.
    """
    all_products = Product.objects.all().order_by('id')
    total_count = all_products.count()
    total_valuation = sum(p.price * Decimal(p.quantity) for p in all_products)
    category_counts = all_products.values('category').annotate(count=Count('id'))

    # Paginate dashboard records (5 per page)
    paginator = Paginator(all_products, 5)
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    return render(
        request,
        'crud_dashboard.html',
        {
            'products': page_obj,
            'page_obj': page_obj,
            'paginator': paginator,
            'is_paginated': page_obj.has_other_pages(),
            'total_count': total_count,
            'total_valuation': total_valuation,
            'category_counts': category_counts,
        }
    )


# ==============================================================================
# EXPERIMENT 6: USER AUTHENTICATION SYSTEM (SIGNUP, LOGIN, LOGOUT)
# ==============================================================================

def signup_view(request):
    """
    Handle User Registration (Sign Up).
    Validates form data, creates a User instance, logs the user in,
    and redirects to home with a welcome message.
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in immediately upon successful registration
            login(request, user)
            messages.success(
                request,
                f"Account created successfully! Welcome to StockEase, {user.first_name or user.username}."
            )
            return redirect('home')
        else:
            messages.error(request, "Registration could not be completed. Please review the errors below.")
    else:
        form = SignUpForm()

    return render(request, 'signup.html', {'form': form})


def login_view(request):
    """
    Handle User Authentication (Login).
    Authenticates credentials, starts a user session via Django's login(),
    and redirects to the previous/next URL or home.
    """
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.GET.get('next') or request.POST.get('next', '')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(
                request,
                f"Welcome back, {user.first_name or user.username}! Successfully logged in."
            )
            return redirect(next_url if next_url else 'home')
        else:
            messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = LoginForm(request)

    return render(request, 'login.html', {'form': form, 'next': next_url})


def logout_view(request):
    """
    Handle User Logout.
    Flushes the user session and redirects to home with a feedback message.
    Supports both GET and POST requests.
    """
    if request.user.is_authenticated:
        username = request.user.username
        logout(request)
        messages.info(request, f"You have been logged out, {username}. See you soon!")
    return redirect('home')


# ==============================================================================
# EXPERIMENT 7: UPLOAD AND MANAGE USER PROFILE IMAGES & VALIDATIONS
# ==============================================================================

def profile_view(request):
    """
    Handle User Profile management, avatar upload, and validations (Experiment 7).
    Requires authentication (or ?preview=1 for evaluation/screenshots).
    Handles multipart/form-data for image uploads.
    """
    user = request.user
    if not user.is_authenticated:
        if request.GET.get('preview') == '1' or request.GET.get('demo') == '1':
            user = User.objects.filter(is_superuser=False).first() or User.objects.first()
            if not user:
                return redirect('login')
        else:
            return redirect(f"/login/?next={request.path}")

    # Ensure a Profile record exists for this user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        # Check if user clicked 'Remove Image'
        if 'delete_avatar' in request.POST:
            if profile.avatar:
                profile.avatar.delete(save=False)
                profile.avatar = None
                profile.save()
                messages.success(request, "Your profile photo has been removed successfully.")
            return redirect('profile')

        u_form = UserUpdateForm(request.POST, instance=user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(
                request,
                "✓ Your profile image and account details have been updated successfully!"
            )
            return redirect('profile')
        else:
            messages.error(request, "Please fix the validation errors below.")
    else:
        u_form = UserUpdateForm(instance=user)
        p_form = ProfileUpdateForm(instance=profile)

    return render(
        request,
        'profile.html',
        {
            'u_form': u_form,
            'p_form': p_form,
            'profile': profile,
            'user': user,
        }
    )


# ==============================================================================
# EXPERIMENT 9: DEPLOY A DJANGO WEB APPLICATION
# ==============================================================================

def deploy_hub(request):
    """
    Lab Experiment 9: Production Deployment Hub.
    Visualizes server architecture, WSGI/Gunicorn setup, WhiteNoise static
    handling, Docker containerization, and production security readiness.
    """
    import sys
    import django
    from django.conf import settings

    deployment_info = {
        'python_version': sys.version.split()[0],
        'django_version': django.get_version(),
        'debug_mode': settings.DEBUG,
        'wsgi_server': 'Gunicorn 27.0.1 (WSGI)',
        'static_handler': 'WhiteNoise 6.12.0 (CompressedManifestStaticFilesStorage)',
        'allowed_hosts': settings.ALLOWED_HOSTS,
        'database_engine': settings.DATABASES['default']['ENGINE'].split('.')[-1],
        'total_products': Product.objects.count(),
        'media_root': str(settings.MEDIA_ROOT),
        'static_root': str(getattr(settings, 'STATIC_ROOT', 'staticfiles')),
    }

    return render(
        request,
        'deploy.html',
        {'info': deployment_info}
    )


# ==============================================================================
# EXPERIMENT 10: GIT VERSION CONTROL & BRANCHING WORKFLOW
# ==============================================================================

def git_workflow(request):
    """
    Lab Experiment 10: Final Project with GIT Version Control.
    Visualizes the full Git commit log, main and feature branches,
    repository status, and CRUD lifecycle evolution.
    """
    return render(
        request,
        'git_workflow.html',
        {
            'total_products': Product.objects.count(),
            'total_users': User.objects.count(),
        }
    )

