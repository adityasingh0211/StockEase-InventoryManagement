# STOCKEASE — Smart Inventory Management System

**StockEase** is a web-based Inventory Management System built with Python, Django (MVT Architecture), Bootstrap 5.3.3, and SQLite. It provides centralized control over stock levels, pricing, category classification, supplier details, automated inventory health validation, and admin management.

---

## 1. Project Directory Structure

```text
InventoryManagement/
│
├── manage.py
├── db.sqlite3
│
├── inventory/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   │
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── __init__.py
│   │
│   ├── static/
│   │   └── inventory/
│   │       ├── style.css
│   │       └── script.js
│   │
│   └── templates/
│       ├── index.html
│       ├── product.html
│       └── validation.html
│
└── stockease/
    ├── __init__.py
    ├── asgi.py
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

---

## 2. Technology Stack

- **Backend**: Python 3.13, Django 6.1
- **Database**: SQLite (`db.sqlite3`)
- **Frontend**: HTML5, CSS3, JavaScript (ES6)
- **UI Framework**: Bootstrap 5.3.3 & Bootstrap Icons 1.11.3
- **Typography**: Google Fonts Inter

---

## 3. How the Django MVT Architecture Works

```
Browser Request
     │
     ▼
URL Configuration (stockease/urls.py & inventory/urls.py)
     │
     ▼
View Logic (inventory/views.py)
     │  ◄── Queries / ORM
     ▼
Model Layer (inventory/models.py) ──► Database (db.sqlite3)
     │
     ▼
Template Rendering (inventory/templates/*.html)
     │  ◄── Loads CSS / JS ({% load static %})
     ▼
Rendered HTML & Assets to Browser
```

1. **Model (`inventory/models.py`)**: Defines the data structure (`Product`) with fields such as `product_id`, `product_name`, `category`, `quantity`, `price`, `supplier_email`, and `contact_number`.
2. **View (`inventory/views.py`)**: Interacts with the `Product` model via Django ORM (`Product.objects.all()`, `.filter()`), prepares the context dictionary, and renders the requested template.
3. **Template (`inventory/templates/`)**: Receives dynamic data from the views and renders clean responsive UI using Django template tags (`{% for product in products %}`, `{% if %}`, `{% url %}`, `{% static %}`).
4. **URL Conf (`stockease/urls.py`)**: Maps client URL requests to the corresponding views using Django's named routing system (`name='home'`, `name='product_list'`, `name='validation'`).

---

## 4. Default Available URLs

| URL Route | View Name | Description |
| :--- | :--- | :--- |
| `http://127.0.0.1:8000/` | `home` | Modern Dark SaaS Landing Page with hero and dashboard preview |
| `http://127.0.0.1:8000/products/` | `product_list` | Dynamic Product Management page with live search & category filter |
| `http://127.0.0.1:8000/validation/` | `validation` | Real-time Inventory Health Validation with summary statistics |
| `http://127.0.0.1:8000/admin/` | `admin:index` | Django Administrative Panel for full CRUD operations |

---

## 5. Django Admin Credentials

- **Username**: `admin`
- **Password**: `admin123`
- **Email**: `admin@stockease.com`

---

## 6. Setup & Execution Commands

### Step 1: Activate Virtual Environment
```bash
source ../venv/bin/activate
```

### Step 2: Run Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 3: Run System Checks & Automated Tests
```bash
python manage.py check
python manage.py test
```

### Step 4: Run the Development Server
```bash
python manage.py runserver 127.0.0.1:8000
```
