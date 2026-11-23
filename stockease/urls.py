from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from inventory import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    
    # Product Catalog & CRUD Operations (Exp 5)
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_create, name='product_create'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/<int:pk>/edit/', views.product_update, name='product_update'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('crud/', views.crud_dashboard, name='crud_dashboard'),

    # Validation & Dynamic Templates (Exp 3 & 4)
    path('validation/', views.validation, name='validation'),
    path('dynamic/', views.dynamic_demo, name='dynamic_demo'),

    # User Authentication System (Exp 6)
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # User Profile & Image Uploads (Exp 7)
    path('profile/', views.profile_view, name='profile'),

    # Production Deployment Hub (Exp 9)
    path('deploy/', views.deploy_hub, name='deploy_hub'),

    # Git Version Control & Final Project (Exp 10)
    path('git-workflow/', views.git_workflow, name='git_workflow'),
]

# Serve user uploaded media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
