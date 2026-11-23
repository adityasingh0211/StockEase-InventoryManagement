"""
Custom Template Tags and Filters for StockEase Inventory System
================================================================
Demonstrates:
    - @register.simple_tag   : A tag that returns a value
    - @register.inclusion_tag : A tag that renders a sub-template
    - @register.filter        : A custom filter applied with pipe (|)
    - @register.filter (with arg): A filter that accepts an argument
"""

from django import template
from inventory.models import Product

register = template.Library()


# ─────────────────────────────────────────────
# CUSTOM SIMPLE TAGS
# ─────────────────────────────────────────────

@register.simple_tag
def total_products():
    """
    Usage in template:  {% total_products %}
    Returns the total number of products in the database.
    """
    return Product.objects.count()


@register.simple_tag
def in_stock_count():
    """
    Usage in template:  {% in_stock_count %}
    Returns the count of products with quantity > 0.
    """
    return Product.objects.filter(quantity__gt=0).count()


@register.simple_tag
def out_of_stock_count():
    """
    Usage in template:  {% out_of_stock_count %}
    Returns the count of products with quantity == 0.
    """
    return Product.objects.filter(quantity=0).count()


@register.simple_tag
def most_expensive_product():
    """
    Usage in template:  {% most_expensive_product as prod %} then {{ prod.product_name }}
    Returns the Product object with the highest price.
    """
    return Product.objects.order_by('-price').first()


# ─────────────────────────────────────────────
# CUSTOM INCLUSION TAGS (render a sub-template)
# ─────────────────────────────────────────────

@register.inclusion_tag('partials/_stock_summary_badge.html')
def stock_summary_badge():
    """
    Usage in template:  {% stock_summary_badge %}
    Renders a mini badge showing in-stock and out-of-stock counts.
    """
    return {
        'in_stock': Product.objects.filter(quantity__gt=0).count(),
        'out_of_stock': Product.objects.filter(quantity=0).count(),
        'total': Product.objects.count(),
    }


@register.inclusion_tag('partials/_low_stock_alert.html')
def low_stock_alert(threshold=5):
    """
    Usage in template:  {% low_stock_alert %}  or  {% low_stock_alert 10 %}
    Renders an alert listing products whose quantity is below the threshold.
    """
    low = Product.objects.filter(quantity__gt=0, quantity__lte=threshold).order_by('quantity')
    return {
        'low_stock_products': low,
        'threshold': threshold,
    }


# ─────────────────────────────────────────────
# CUSTOM FILTERS
# ─────────────────────────────────────────────

@register.filter(name='rupees')
def rupees(value):
    """
    Usage in template:  {{ product.price | rupees }}
    Formats a decimal as an Indian Rupee string.  Example: 1499.00 → ₹1,499.00
    """
    try:
        val = float(value)
        # Simple Indian number formatting
        s = f"{val:,.2f}"
        return f"₹{s}"
    except (TypeError, ValueError):
        return value


@register.filter(name='stock_status')
def stock_status(quantity):
    """
    Usage in template:  {{ product.quantity | stock_status }}
    Returns a human-readable stock status string.
    """
    try:
        qty = int(quantity)
        if qty == 0:
            return "⚠ Out of Stock"
        elif qty <= 5:
            return "⚡ Low Stock"
        else:
            return "✓ In Stock"
    except (TypeError, ValueError):
        return "Unknown"


@register.filter(name='status_class')
def status_class(quantity):
    """
    Usage in template:  {{ product.quantity | status_class }}
    Returns a CSS class name based on stock quantity.
    """
    try:
        qty = int(quantity)
        if qty == 0:
            return "status-badge-outofstock"
        elif qty <= 5:
            return "status-badge-lowstock"
        else:
            return "status-badge-instock"
    except (TypeError, ValueError):
        return "status-badge-outofstock"


@register.filter(name='category_icon')
def category_icon(category_key):
    """
    Usage in template:  {{ product.category | category_icon }}
    Returns a Bootstrap Icon class for a product category key.
    """
    icons = {
        'electronics': 'bi-cpu-fill',
        'food':        'bi-basket2-fill',
        'clothing':    'bi-bag-fill',
        'stationery':  'bi-pencil-fill',
        'other':       'bi-box-seam-fill',
    }
    return icons.get(category_key, 'bi-box-seam-fill')


@register.filter(name='multiply')
def multiply(value, arg):
    """
    Usage in template:  {{ product.quantity | multiply:product.price }}
    Multiplies two numeric values — useful for total stock value calculation.
    """
    try:
        return float(value) * float(arg)
    except (TypeError, ValueError):
        return 0


@register.filter(name='truncate_email')
def truncate_email(email, max_len=22):
    """
    Usage in template:  {{ product.supplier_email | truncate_email }}
    Truncates a long email for display in compact table cells.
    """
    email = str(email)
    if len(email) <= max_len:
        return email
    user, _, domain = email.partition('@')
    short = f"{user[:6]}...@{domain}"
    return short


# ─────────────────────────────────────────────
# LAB EXPERIMENT 8: PAGINATION HELPER TAGS
# ─────────────────────────────────────────────

@register.simple_tag(takes_context=True)
def url_replace(context, **kwargs):
    """
    Lab Experiment 8: URL Query String Builder
    Preserves active search queries and category filters when switching pages.
    Usage: {% url_replace page=page_obj.next_page_number %}
    """
    request = context.get('request')
    if not request:
        # Fallback if request is not in context
        query = kwargs
        return '?' + '&'.join(f'{k}={v}' for k, v in query.items() if v is not None)

    query = request.GET.copy()
    for key, value in kwargs.items():
        if value is not None and value != '':
            query[key] = value
        else:
            query.pop(key, None)

    encoded = query.urlencode()
    return f"?{encoded}" if encoded else "?"

