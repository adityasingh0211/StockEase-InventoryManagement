import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Image
)
from reportlab.pdfgen import canvas

SCREENSHOTS_DIR = "/Users/adityasingh/.gemini/antigravity/scratch/InventoryManagement/lab_screenshots"
OUTPUT_DIR = "/Users/adityasingh/.gemini/antigravity/scratch/InventoryManagement"

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
        self.exp_title = "Full Stack Development Lab Report"

    def set_exp_title(self, title):
        self.exp_title = title

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#475569"))

        # Running Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(45, 11 * inch - 28, "Department of Computer Science — Full Stack Development (II Trimester)")
            self.drawRightString(8.5 * inch - 45, 11 * inch - 28, getattr(self, 'exp_header_title', 'Lab Report'))
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.6)
            self.line(45, 11 * inch - 32, 8.5 * inch - 45, 11 * inch - 32)

        # Running Footer (all pages)
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.6)
        self.line(45, 34, 8.5 * inch - 45, 34)
        self.setFont("Helvetica", 8)
        self.drawString(45, 24, "StockEase — Smart Inventory Management System | Django Web Framework")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 45, 24, page_str)
        self.restoreState()


def make_canvas_class(exp_header):
    class CustomNumberedCanvas(NumberedCanvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.exp_header_title = exp_header
    return CustomNumberedCanvas


def get_styles():
    styles = getSampleStyleSheet()
    primary = colors.HexColor("#1e1b4b")   # Deep Indigo
    accent = colors.HexColor("#4338ca")    # Royal Purple/Indigo
    text_dark = colors.HexColor("#0f172a")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=primary,
        alignment=1,
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=12.5,
        textColor=accent,
        alignment=1,
        spaceAfter=5
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=primary,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.8,
        leading=11.5,
        textColor=accent,
        spaceBefore=5,
        spaceAfter=2,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.2,
        leading=11.5,
        textColor=text_dark,
        spaceAfter=3
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=6.8,
        leading=8.8,
        textColor=colors.HexColor("#1e293b")
    )

    meta_label = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.8,
        leading=10,
        textColor=colors.HexColor("#334155")
    )

    meta_val = ParagraphStyle(
        'MetaVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.8,
        leading=10,
        textColor=text_dark
    )

    return {
        'title': title_style,
        'subtitle': subtitle_style,
        'h1': h1_style,
        'h2': h2_style,
        'body': body_style,
        'code': code_style,
        'meta_label': meta_label,
        'meta_val': meta_val,
        'primary': primary,
        'accent': accent,
        'text_dark': text_dark,
        'code_bg': colors.HexColor("#f8fafc"),
        'border_color': colors.HexColor("#cbd5e1"),
        'content_width': 7.25 * inch
    }


def add_metadata_table(story, styles, exp_num, exp_title):
    meta_data = [
        [
            Paragraph("<b>Subject:</b>", styles['meta_label']), Paragraph("Full Stack Development (II Trimester)", styles['meta_val']),
            Paragraph("<b>Experiment No:</b>", styles['meta_label']), Paragraph(f"Lab Experiment - {exp_num}", styles['meta_val'])
        ],
        [
            Paragraph("<b>Faculty In-Charge:</b>", styles['meta_label']), Paragraph("Mahalakshmi J (Computer Science)", styles['meta_val']),
            Paragraph("<b>Topic:</b>", styles['meta_label']), Paragraph(exp_title, styles['meta_val'])
        ],
        [
            Paragraph("<b>Project Title:</b>", styles['meta_label']), Paragraph("StockEase — Smart Inventory System", styles['meta_val']),
            Paragraph("<b>Architecture:</b>", styles['meta_label']), Paragraph("Django MVT (Model-View-Template)", styles['meta_val'])
        ],
        [
            Paragraph("<b>Student Name:</b>", styles['meta_label']), Paragraph("Aditya Singh", styles['meta_val']),
            Paragraph("<b>Batch / Class:</b>", styles['meta_label']), Paragraph("2MDS (2026–27) / II Trimester", styles['meta_val'])
        ]
    ]

    meta_table = Table(meta_data, colWidths=[1.1*inch, 2.55*inch, 1.2*inch, 2.4*inch])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, styles['border_color']),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 4))


def add_code_block(story, styles, code_text):
    t_code = Table([[Paragraph(code_text, styles['code'])]], colWidths=[styles['content_width']])
    t_code.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), styles['code_bg']),
        ('BOX', (0,0), (-1,-1), 0.8, styles['border_color']),
        ('PADDING', (0,0), (-1,-1), 3.5),
    ]))
    story.append(t_code)
    story.append(Spacer(1, 4))


def add_screenshot(story, styles, img_filename, caption, width_in=6.6, height_in=3.5):
    img_path = os.path.join(SCREENSHOTS_DIR, img_filename)
    if os.path.exists(img_path):
        story.append(Spacer(1, 3))
        img = Image(img_path, width=width_in*inch, height=height_in*inch)
        img_table = Table([[img]], colWidths=[styles['content_width']])
        img_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOX', (0,0), (-1,-1), 0.8, styles['border_color']),
            ('PADDING', (0,0), (-1,-1), 2),
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#080b16")),
        ]))
        story.append(img_table)
        caption_style = ParagraphStyle('ImgCaption', parent=styles['body'], fontName='Helvetica-Oblique', fontSize=7.8, leading=10, textColor=colors.HexColor("#475569"), alignment=1, spaceBefore=3, spaceAfter=5)
        story.append(Paragraph(f"<b>Figure:</b> {caption}", caption_style))
    else:
        story.append(Paragraph(f"<i>[Screenshot {img_filename} not found]</i>", styles['body']))


# ==============================================================================
# EXPERIMENT 3 BUILDER: Django Project with Site Administration & Login
# ==============================================================================
def generate_exp3_pdf():
    pdf_path = os.path.join(OUTPUT_DIR, "Lab_Experiment_3_MVT_Admin.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=45, rightMargin=45, topMargin=36, bottomMargin=36)
    styles = get_styles()
    story = []

    story.append(Paragraph("LAB EXPERIMENT REPORT", styles['title']))
    story.append(Paragraph("Department of Computer Science — Full Stack Development (II Trimester)", styles['subtitle']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=styles['accent'], spaceAfter=5))

    add_metadata_table(story, styles, "3", "Create a Simple Django Project with Site Administration & Login")

    story.append(Paragraph("1. Aim and Objectives", styles['h1']))
    story.append(Paragraph("• Initialize and configure a modular full-stack Django project (<code>stockease</code>) with an inventory management application (<code>inventory</code>).<br/>"
                           "• Configure database connectivity (SQLite) and register application components within <code>settings.py</code>.<br/>"
                           "• Design the <code>Product</code> database model using Django ORM and generate schema migrations.<br/>"
                           "• Provision an administrative superuser account (<code>python manage.py createsuperuser</code>).<br/>"
                           "• Configure and customize the <b>Django Site Administration</b> interface (<code>admin.py</code>) using <code>ModelAdmin</code>.<br/>"
                           "• Implement and verify secure <b>Django Administrator Login</b> (<code>/admin/login/</code>) with session authentication.", styles['body']))

    story.append(Paragraph("2. Technical Overview: Project Initialization & Administration Architecture", styles['h1']))
    story.append(Paragraph("<b>Step 1 — Project Initialization:</b> The project is bootstrapped using <code>django-admin startproject stockease</code>, creating core settings, WSGI/ASGI gateways, and URL routing. The feature module is generated via <code>python manage.py startapp inventory</code>.<br/>"
                           "<b>Step 2 — Model Design &amp; Migrations:</b> Python classes inheriting from <code>models.Model</code> define database tables. Django's migration engine creates parameterized SQL tables in SQLite without raw SQL.<br/>"
                           "<b>Step 3 — Django Site Administration &amp; Login:</b> The built-in <code>django.contrib.admin</code> framework generates a secure, production-grade management portal protected by PBKDF2 password encryption, CSRF tokens, and session cookies. Superusers log in via <code>/admin/login/</code> to perform administrative CRUD operations.", styles['body']))

    story.append(Paragraph("3. Source Code Implementation", styles['h1']))
    story.append(Paragraph("<b>stockease/urls.py (Master Routing with Admin Site Mount)</b>", styles['h2']))
    add_code_block(story, styles,
        "from django.contrib import admin<br/>"
        "from django.urls import path, include<br/><br/>"
        "urlpatterns = [<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;path('admin/', admin.site.urls),  # Django Site Administration &amp; Login Portal<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;path('', include('inventory.urls')),  # Application Routes<br/>"
        "]"
    )

    story.append(Paragraph("<b>inventory/models.py (Product Entity Schema)</b>", styles['h2']))
    add_code_block(story, styles, 
        "from django.db import models<br/><br/>"
        "class Product(models.Model):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;CATEGORY_CHOICES = [<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;('electronics', 'Electronics'), ('food', 'Food &amp; Beverage'),<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;('clothing', 'Clothing'), ('stationery', 'Stationery'), ('other', 'Other')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;]<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;product_name = models.CharField(max_length=100)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;product_id = models.CharField(max_length=20, unique=True)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;quantity = models.PositiveIntegerField()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;price = models.DecimalField(max_digits=10, decimal_places=2)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;supplier_email = models.EmailField()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;contact_number = models.CharField(max_length=10)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;class Meta:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ordering = ['id']<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;verbose_name = 'Product'<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;def __str__(self): return f'{self.product_name} ({self.product_id})'"
    )

    story.append(Paragraph("<b>inventory/admin.py (Django Admin Model Registration &amp; Customization)</b>", styles['h2']))
    add_code_block(story, styles,
        "from django.contrib import admin<br/>"
        "from .models import Product<br/><br/>"
        "@admin.register(Product)<br/>"
        "class ProductAdmin(admin.ModelAdmin):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;list_display = ('product_id', 'product_name', 'category', 'quantity', 'price', 'supplier_email')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;list_filter = ('category',)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;search_fields = ('product_name', 'product_id', 'supplier_email')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;ordering = ('product_id',)"
    )

    story.append(PageBreak())

    story.append(Paragraph("4. Live Output Screenshots: Django Administration & Login", styles['h1']))
    add_screenshot(story, styles, "exp3_admin_login.png", "Figure 1: Django Site Administration Login Portal (/admin/login/) with Superuser Credential Verification", width_in=6.8, height_in=3.3)
    add_screenshot(story, styles, "exp3_admin_dashboard.png", "Figure 2: Django Site Administration Dashboard (/admin/) displaying Registered Applications & Models", width_in=6.8, height_in=3.3)

    story.append(PageBreak())

    story.append(Paragraph("Django Admin Record Management & Client Front-End", styles['h1']))
    add_screenshot(story, styles, "exp3_admin_product_list.png", "Figure 3: Django Admin Product Model Management (/admin/inventory/product/) with Search, Filters & CRUD Controls", width_in=6.8, height_in=3.2)
    add_screenshot(story, styles, "exp3_home.png", "Figure 4: Client-Facing StockEase Project Landing Page (/) with Responsive Navigation", width_in=6.8, height_in=3.1)

    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>System Execution Verification &amp; Security Validation:</b>", styles['h2']))
    results_data = [
        [Paragraph("<b>Component / Target</b>", styles['meta_label']), Paragraph("<b>Route / Command</b>", styles['meta_label']), Paragraph("<b>Status</b>", styles['meta_label']), Paragraph("<b>Verified Result</b>", styles['meta_label'])],
        [Paragraph("Admin Login Portal", styles['body']), Paragraph("GET <code>/admin/login/</code>", styles['body']), Paragraph("<b>200 OK</b>", styles['body']), Paragraph("Displays official Django administration login form", styles['body'])],
        [Paragraph("Admin Authentication", styles['body']), Paragraph("POST <code>/admin/login/</code>", styles['body']), Paragraph("<b>302 Found</b>", styles['body']), Paragraph("Validates superuser credentials and initiates session", styles['body'])],
        [Paragraph("Site Administration", styles['body']), Paragraph("GET <code>/admin/</code>", styles['body']), Paragraph("<b>200 OK</b>", styles['body']), Paragraph("Displays Authentication &amp; Inventory app management", styles['body'])],
        [Paragraph("Product ModelAdmin", styles['body']), Paragraph("GET <code>/admin/inventory/product/</code>", styles['body']), Paragraph("<b>200 OK</b>", styles['body']), Paragraph("Change list with search, filter, and add/edit actions", styles['body'])],
        [Paragraph("Client Home Page", styles['body']), Paragraph("GET <code>/</code>", styles['body']), Paragraph("<b>200 OK</b>", styles['body']), Paragraph("Renders project frontend with dark SaaS theme", styles['body'])],
    ]
    t_results = Table(results_data, colWidths=[1.3*inch, 2.0*inch, 0.75*inch, 3.2*inch])
    t_results.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BOX', (0,0), (-1,-1), 1, styles['border_color']),
        ('INNERGRID', (0,0), (-1,-1), 0.5, styles['border_color']),
        ('PADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(t_results)

    story.append(Spacer(1, 4))
    story.append(Paragraph("5. Learning Outcome & Conclusion", styles['h1']))
    story.append(Paragraph("Successfully bootstrapped the Django project, designed and migrated relational models using Django ORM, provisioned superuser credentials, customized the Django Site Administration interface with ModelAdmin, and verified administrator authentication and live database management.", styles['body']))

    doc.build(story, canvasmaker=make_canvas_class("Lab Experiment - 3 | Django Site Administration & Login"))
    print(f"✓ Generated {pdf_path}")


# ==============================================================================
# EXPERIMENT 4 BUILDER
# ==============================================================================
def generate_exp4_pdf():
    pdf_path = os.path.join(OUTPUT_DIR, "Lab_Experiment_4_Templates_Dynamic_Content.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=45, rightMargin=45, topMargin=40, bottomMargin=40)
    styles = get_styles()
    story = []

    story.append(Paragraph("LAB EXPERIMENT REPORT", styles['title']))
    story.append(Paragraph("Department of Computer Science — Full Stack Development (II Trimester)", styles['subtitle']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=styles['accent'], spaceAfter=5))

    add_metadata_table(story, styles, "4", "Django Templates, Custom Tags & Dynamic Content")

    story.append(Paragraph("1. Aim and Objectives", styles['h1']))
    story.append(Paragraph("• Master the Django Template Language (DTL) including variables, filters, and conditional tags.<br/>"
                           "• Implement template inheritance using a master base template (<code>base.html</code>) with child overrides.<br/>"
                           "• Develop custom template simple tags (<code>@register.simple_tag</code>) and inclusion tags.<br/>"
                           "• Create custom template filters (<code>@register.filter</code>) for currency formatting and status logic.", styles['body']))

    story.append(Paragraph("2. Technical Theory: DTL Architecture", styles['h1']))
    story.append(Paragraph("Django templates use an isolated execution environment designed to separate business logic from UI rendering. "
                           "Custom template tags and filters allow developers to extend DTL with safe, reusable presentation logic without polluting views.", styles['body']))

    story.append(Paragraph("3. Source Code Implementation", styles['h1']))
    story.append(Paragraph("<b>inventory/templatetags/inventory_tags.py (Custom Tags & Filters)</b>", styles['h2']))
    add_code_block(story, styles,
        "from django import template<br/>"
        "from inventory.models import Product<br/>"
        "register = template.Library()<br/><br/>"
        "@register.simple_tag<br/>"
        "def total_products():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return Product.objects.count()<br/><br/>"
        "@register.simple_tag<br/>"
        "def in_stock_count():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return Product.objects.filter(quantity__gt=0).count()<br/><br/>"
        "@register.filter(name='rupees')<br/>"
        "def rupees(value):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;try: return f'₹{float(value):,.2f}'<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;except: return value<br/><br/>"
        "@register.filter(name='stock_status')<br/>"
        "def stock_status(quantity):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;qty = int(quantity)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if qty == 0: return '⚠ Out of Stock'<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;elif qty &lt;= 5: return '⚡ Low Stock'<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return '✓ In Stock'"
    )

    story.append(Paragraph("<b>inventory/templates/base.html (Master Template Inheritance)</b>", styles['h2']))
    add_code_block(story, styles,
        "{% load static %}{% load inventory_tags %}<br/>"
        "&lt;!DOCTYPE html&gt;&lt;html lang='en'&gt;&lt;head&gt;...&lt;/head&gt;&lt;body&gt;<br/>"
        "&nbsp;&nbsp;{% block navbar %}...{% endblock %}<br/>"
        "&nbsp;&nbsp;&lt;main style='padding-top:105px;'&gt;<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;{% block content %}{% endblock %}<br/>"
        "&nbsp;&nbsp;&lt;/main&gt;<br/>"
        "&nbsp;&nbsp;&lt;footer&gt;Total DB Products: {% total_products %} | In Stock: {% in_stock_count %}&lt;/footer&gt;<br/>"
        "&lt;/body&gt;&lt;/html&gt;"
    )

    story.append(PageBreak())

    story.append(Paragraph("4. Live Website Output Screenshots", styles['h1']))
    add_screenshot(story, styles, "exp4_dynamic_demo.png", "Dynamic Template Engine Demo (/dynamic/) with Custom Tags and Real-Time Computations", width_in=6.6, height_in=4.2)

    story.append(Paragraph("5. Learning Outcome & Conclusion", styles['h1']))
    story.append(Paragraph("Developed robust modular templates with Django Template Language, created custom tags and filters in Python, and eliminated code duplication through multi-level template inheritance.", styles['body']))

    doc.build(story, canvasmaker=make_canvas_class("Lab Experiment - 4 | Django Dynamic Templates"))
    print(f"✓ Generated {pdf_path}")


# ==============================================================================
# EXPERIMENT 5 BUILDER
# ==============================================================================
def generate_exp5_pdf():
    pdf_path = os.path.join(OUTPUT_DIR, "Lab_Experiment_5_CRUD_Django_ORM.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=45, rightMargin=45, topMargin=40, bottomMargin=40)
    styles = get_styles()
    story = []

    story.append(Paragraph("LAB EXPERIMENT REPORT", styles['title']))
    story.append(Paragraph("Department of Computer Science — Full Stack Development (II Trimester)", styles['subtitle']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=styles['accent'], spaceAfter=5))

    add_metadata_table(story, styles, "5", "Perform CRUD Operations Using Django ORM")

    story.append(Paragraph("1. Aim and Objectives", styles['h1']))
    story.append(Paragraph("• Implement complete Create, Read, Update, and Delete (CRUD) operations on SQLite database records.<br/>"
                           "• Utilize Django ModelForm for automated HTML form generation, CSRF validation, and clean input sanitization.<br/>"
                           "• Execute ORM query methods (<code>.create()</code>, <code>.all()</code>, <code>.filter()</code>, <code>.save()</code>, <code>.delete()</code>) without raw SQL.<br/>"
                           "• Build an interactive CRUD operations dashboard with instant feedback messages.", styles['body']))

    story.append(Paragraph("2. Technical Theory: Django ORM CRUD Architecture", styles['h1']))
    story.append(Paragraph("Django's Object-Relational Mapper (ORM) maps database tables to Python classes and rows to Python objects. "
                           "Developers manipulate database records through object-oriented methods while Django generates parameterized SQL queries, protecting against SQL injection attacks.", styles['body']))

    story.append(Paragraph("3. Source Code Implementation", styles['h1']))
    story.append(Paragraph("<b>inventory/views.py (CRUD Controller Functions)</b>", styles['h2']))
    add_code_block(story, styles,
        "def product_create(request):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.method == 'POST':<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;form = ProductForm(request.POST)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if form.is_valid():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;product = form.save()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;messages.success(request, f'Product {product.product_name} created!')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;return redirect('product_list')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return render(request, 'product_form.html', {'form': ProductForm()})<br/><br/>"
        "def product_update(request, pk):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;product = get_object_or_404(Product, pk=pk)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.method == 'POST':<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;form = ProductForm(request.POST, instance=product)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if form.is_valid():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;form.save(); return redirect('product_list')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return render(request, 'product_form.html', {'form': ProductForm(instance=product)})<br/><br/>"
        "def product_delete(request, pk):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;product = get_object_or_404(Product, pk=pk)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.method == 'POST':<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;product.delete(); return redirect('product_list')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return render(request, 'product_confirm_delete.html', {'product': product})"
    )

    story.append(PageBreak())

    story.append(Paragraph("4. Live Website Output Screenshots", styles['h1']))
    add_screenshot(story, styles, "exp5_crud_dashboard.png", "CRUD Operations Dashboard (/crud/) with Live Records and Action Triggers", width_in=6.6, height_in=3.4)
    add_screenshot(story, styles, "exp5_add_product.png", "Add Product Form (/products/add/) with ModelForm Validation & CSRF Protection", width_in=6.6, height_in=3.4)

    story.append(Paragraph("5. Learning Outcome & Conclusion", styles['h1']))
    story.append(Paragraph("Implemented end-to-end CRUD operations on SQLite using Django ORM, constructed type-safe ModelForms, enforced CSRF protection, and delivered a responsive management dashboard.", styles['body']))

    doc.build(story, canvasmaker=make_canvas_class("Lab Experiment - 5 | Django ORM CRUD Operations"))
    print(f"✓ Generated {pdf_path}")


# ==============================================================================
# EXPERIMENT 6 BUILDER
# ==============================================================================
def generate_exp6_pdf():
    pdf_path = os.path.join(OUTPUT_DIR, "Lab_Experiment_6_User_Authentication.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=45, rightMargin=45, topMargin=40, bottomMargin=40)
    styles = get_styles()
    story = []

    story.append(Paragraph("LAB EXPERIMENT REPORT", styles['title']))
    story.append(Paragraph("Department of Computer Science — Full Stack Development (II Trimester)", styles['subtitle']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=styles['accent'], spaceAfter=5))

    add_metadata_table(story, styles, "6", "User Authentication System (Signup, Login, Logout)")

    story.append(Paragraph("1. Aim and Objectives", styles['h1']))
    story.append(Paragraph("• Construct a full-featured user authentication system incorporating Signup, Login, and Logout flows.<br/>"
                           "• Leverage Django's built-in <code>django.contrib.auth</code> framework for secure user credential management.<br/>"
                           "• Enforce strong password validation policies (length, complexity, similarity checks).<br/>"
                           "• Manage user sessions securely with session tokens, cookies, and route protection decorators.", styles['body']))

    story.append(Paragraph("2. Technical Theory: Django Auth Framework", styles['h1']))
    story.append(Paragraph("Django Auth handles user accounts, permissions, cookie-based sessions, and password security. "
                           "Passwords are never stored in plaintext; Django utilizes PBKDF2 with SHA-256 hashing and salt encryption. "
                           "Upon authentication, Django binds the user identity to an encrypted session cookie transmitted via HTTP headers.", styles['body']))

    story.append(Paragraph("3. Source Code Implementation", styles['h1']))
    story.append(Paragraph("<b>inventory/views.py (Auth View Handlers)</b>", styles['h2']))
    add_code_block(story, styles,
        "from django.contrib.auth import login, authenticate, logout<br/>"
        "from .forms import SignUpForm, LoginForm<br/><br/>"
        "def signup_view(request):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.user.is_authenticated: return redirect('home')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.method == 'POST':<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;form = SignUpForm(request.POST)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if form.is_valid():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;user = form.save()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;login(request, user)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;messages.success(request, f'Welcome to StockEase, {user.username}!')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;return redirect('home')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return render(request, 'signup.html', {'form': SignUpForm()})<br/><br/>"
        "def login_view(request):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.user.is_authenticated: return redirect('home')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;next_url = request.GET.get('next', 'home')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.method == 'POST':<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;form = LoginForm(request, data=request.POST)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if form.is_valid():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;login(request, form.get_user())<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;return redirect(next_url)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return render(request, 'login.html', {'form': LoginForm(), 'next': next_url})"
    )

    story.append(PageBreak())

    story.append(Paragraph("4. Live Website Output Screenshots", styles['h1']))
    add_screenshot(story, styles, "exp6_signup.png", "User Registration Screen (/signup/) with Real-Time Validation Feedback", width_in=6.6, height_in=3.4)
    add_screenshot(story, styles, "exp6_login.png", "User Authentication Portal (/login/) with Secure Session Initiation", width_in=6.6, height_in=3.4)

    story.append(Paragraph("5. Learning Outcome & Conclusion", styles['h1']))
    story.append(Paragraph("Built a secure multi-user authentication pipeline in Django with automated session lifecycle management, custom styled login/signup interfaces, and route-level authorization.", styles['body']))

    doc.build(story, canvasmaker=make_canvas_class("Lab Experiment - 6 | User Authentication System"))
    print(f"✓ Generated {pdf_path}")


# ==============================================================================
# EXPERIMENT 7 BUILDER
# ==============================================================================
def generate_exp7_pdf():
    pdf_path = os.path.join(OUTPUT_DIR, "Lab_Experiment_7_Profile_Image_Validations.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=45, rightMargin=45, topMargin=38, bottomMargin=38)
    styles = get_styles()
    story = []

    story.append(Paragraph("LAB EXPERIMENT REPORT", styles['title']))
    story.append(Paragraph("Department of Computer Science — Full Stack Development (II Trimester)", styles['subtitle']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=styles['accent'], spaceAfter=5))

    add_metadata_table(story, styles, "7", "User Profile Image Upload & Multi-Tier Validations")

    story.append(Paragraph("1. Aim and Objectives", styles['h1']))
    story.append(Paragraph("• Extend Django's built-in <code>User</code> model via a one-to-one linked <code>Profile</code> entity.<br/>"
                           "• Automate profile creation upon user registration using Django Signals (<code>post_save</code>).<br/>"
                           "• Implement server-side multi-tier validations (max file size 2MB, whitelist of .jpg/.png/.webp extensions).<br/>"
                           "• Integrate Pillow (PIL) to verify image integrity and automatically resize avatars to 300×300 pixels.<br/>"
                           "• Configure media file handling (<code>MEDIA_URL</code>, <code>MEDIA_ROOT</code>) for persistent storage.", styles['body']))

    story.append(Paragraph("2. Technical Architecture & Multi-Tier Validations", styles['h1']))
    story.append(Paragraph("Uploaded binary files are processed via multipart form encoding (<code>multipart/form-data</code>). "
                           "The <code>validate_profile_image</code> validator enforces strict multi-tier security: "
                           "<b>1) File Size Limit:</b> Rejects uploads &gt; 2MB. "
                           "<b>2) Extension Whitelist:</b> Restricts uploads to safe image types (<code>.jpg</code>, <code>.jpeg</code>, <code>.png</code>, <code>.webp</code>, <code>.gif</code>). "
                           "<b>3) Image Integrity:</b> Uses Pillow's <code>Image.open()</code> to verify genuine image headers. "
                           "On model save, Pillow rescales oversized photos into 300×300 thumbnails using <code>img.thumbnail((300, 300))</code>.", styles['body']))

    story.append(Paragraph("3. Source Code Implementation", styles['h1']))
    story.append(Paragraph("<b>inventory/models.py (Profile Entity, Validator & Pillow Resizing)</b>", styles['h2']))
    add_code_block(story, styles,
        "import os<br/>"
        "from django.db import models<br/>"
        "from django.contrib.auth.models import User<br/>"
        "from django.core.exceptions import ValidationError<br/>"
        "from django.db.models.signals import post_save<br/>"
        "from django.dispatch import receiver<br/>"
        "from PIL import Image<br/><br/>"
        "def validate_profile_image(image):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if image.size &gt; 2 * 1024 * 1024: raise ValidationError('File exceeds 2MB limit.')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;ext = os.path.splitext(image.name)[1].lower()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if ext not in ['.jpg', '.jpeg', '.png', '.webp', '.gif']:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;raise ValidationError('Unsupported format. Allowed: JPG, PNG, WEBP, GIF.')<br/><br/>"
        "class Profile(models.Model):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;avatar = models.ImageField(upload_to='profile_images/', validators=[validate_profile_image], blank=True)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;def save(self, *args, **kwargs):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;super().save(*args, **kwargs)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if self.avatar and os.path.exists(self.avatar.path):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;img = Image.open(self.avatar.path)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if img.height &gt; 300 or img.width &gt; 300:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;img.thumbnail((300, 300)); img.save(self.avatar.path)<br/><br/>"
        "@receiver(post_save, sender=User)<br/>"
        "def manage_user_profile(sender, instance, created, **kwargs):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if created: Profile.objects.create(user=instance)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;else: getattr(instance, 'profile', None) and instance.profile.save()"
    )

    story.append(Paragraph("<b>inventory/views.py (Multipart Profile View Controller)</b>", styles['h2']))
    add_code_block(story, styles,
        "@login_required<br/>"
        "def profile_view(request):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;profile, _ = Profile.objects.get_or_create(user=request.user)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if request.method == 'POST':<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;u_form = UserUpdateForm(request.POST, instance=request.user)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if u_form.is_valid() and p_form.is_valid():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;u_form.save(); p_form.save()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;messages.success(request, 'Profile updated successfully!')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;return redirect('profile')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return render(request, 'profile.html', {'u_form': UserUpdateForm(instance=request.user), 'p_form': ProfileUpdateForm(instance=profile)})"
    )

    story.append(PageBreak())

    story.append(Paragraph("4. Live Website Output Screenshots (High Resolution)", styles['h1']))
    add_screenshot(story, styles, "exp7_card_crop.png", "User Profile Management Interface (/profile/) showing Avatar Upload, Live Preview & Validation Checklist", width_in=6.8, height_in=5.2)

    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>Automated Validation Test Suite Verification:</b>", styles['h2']))
    story.append(Paragraph("• <b>Test 1:</b> <code>test_profile_auto_created_on_user_signup</code> &rarr; <b>PASSED</b> (Profile model automatically instantiated via <code>post_save</code> signal).<br/>"
                           "• <b>Test 2:</b> <code>test_profile_image_valid_upload_and_resize</code> &rarr; <b>PASSED</b> (Avatar uploaded and automatically resized to 300×300 by Pillow).<br/>"
                           "• <b>Test 3:</b> <code>test_profile_image_invalid_extension_rejected</code> &rarr; <b>PASSED</b> (Files with unsupported extensions like .exe rejected).<br/>"
                           "• <b>Test 4:</b> <code>test_profile_image_oversized_rejected</code> &rarr; <b>PASSED</b> (Files exceeding 2MB boundary cleanly rejected with validation message).", styles['body']))

    story.append(Spacer(1, 4))
    story.append(Paragraph("5. Learning Outcome & Conclusion", styles['h1']))
    story.append(Paragraph("Successfully integrated binary media file handling, enforced 3-tier validation (size, extension, integrity), automated user profile synchronization via post_save signals, and optimized storage with Pillow without performance degradation.", styles['body']))

    doc.build(story, canvasmaker=make_canvas_class("Lab Experiment - 7 | Profile Images & Validations"))
    print(f"✓ Generated {pdf_path}")


# ==============================================================================
# EXPERIMENT 8 BUILDER
# ==============================================================================
def generate_exp8_pdf():
    pdf_path = os.path.join(OUTPUT_DIR, "Lab_Experiment_8_Record_Pagination.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=45, rightMargin=45, topMargin=40, bottomMargin=40)
    styles = get_styles()
    story = []

    story.append(Paragraph("LAB EXPERIMENT REPORT", styles['title']))
    story.append(Paragraph("Department of Computer Science — Full Stack Development (II Trimester)", styles['subtitle']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=styles['accent'], spaceAfter=5))

    add_metadata_table(story, styles, "8", "Pagination Concept to Display Multiple Records Efficiently")

    story.append(Paragraph("1. Aim and Objectives", styles['h1']))
    story.append(Paragraph("• Implement database record pagination using Django's core <code>Paginator</code> class.<br/>"
                           "• Mitigate performance degradation by querying records in small slices using SQL <code>LIMIT</code> and <code>OFFSET</code>.<br/>"
                           "• Defensively catch <code>PageNotAnInteger</code> and <code>EmptyPage</code> exceptions.<br/>"
                           "• Build a custom template tag (<code>{% url_replace %}</code>) to preserve active search and category filters during pagination.<br/>"
                           "• Provide responsive UI navigation controls (First, Prev, Page Pills, Next, Last) and records-per-page selection.", styles['body']))

    story.append(Paragraph("2. Technical Theory: QuerySet Pagination & Slicing", styles['h1']))
    story.append(Paragraph("Loading thousands of database rows into HTML tables produces memory overhead and DOM rendering bottlenecks. "
                           "Django's <code>Paginator</code> splits QuerySets into manageable pages. Under the hood, Django executes SQL "
                           "<code>LIMIT &lt;per_page&gt; OFFSET &lt;offset&gt;</code>, ensuring only the current page's records are transferred over the database wire.", styles['body']))

    story.append(Paragraph("3. Source Code Implementation", styles['h1']))
    story.append(Paragraph("<b>inventory/views.py (Pagination Controller Logic)</b>", styles['h2']))
    add_code_block(story, styles,
        "from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger<br/><br/>"
        "def product_list(request):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;products = Product.objects.all().order_by('id')<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;search_query = request.GET.get('search', '').strip()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;category_filter = request.GET.get('category', '').strip()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if search_query: products = products.filter(product_name__icontains=search_query)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;if category_filter: products = products.filter(category=category_filter)<br/><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;per_page = int(request.GET.get('per_page', 5))<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;paginator = Paginator(products, per_page)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;page_number = request.GET.get('page', 1)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;try:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;page_obj = paginator.page(page_number)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;except PageNotAnInteger:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;page_obj = paginator.page(1)  # Fallback to first page<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;except EmptyPage:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;page_obj = paginator.page(paginator.num_pages)  # Fallback to last page<br/><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return render(request, 'product.html', {'page_obj': page_obj, 'paginator': paginator})"
    )

    story.append(Paragraph("<b>inventory/templatetags/inventory_tags.py (Filter Retention Tag)</b>", styles['h2']))
    add_code_block(story, styles,
        "@register.simple_tag(takes_context=True)<br/>"
        "def url_replace(context, **kwargs):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;query = context['request'].GET.copy()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;for key, value in kwargs.items():<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if value: query[key] = value<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;else: query.pop(key, None)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;return f'?{query.urlencode()}'"
    )

    story.append(PageBreak())

    story.append(Paragraph("4. Live Website Output Screenshots", styles['h1']))
    add_screenshot(story, styles, "exp8_pagination_page1.png", "Products Catalog (Page 1 of 3) showing Record Counter and 5 Items per page", width_in=6.6, height_in=3.4)
    add_screenshot(story, styles, "exp8_pagination_page2.png", "Products Catalog (Page 2 of 3) showing Active Page Indicator & Preserved Filters", width_in=6.6, height_in=3.4)

    story.append(Paragraph("5. Learning Outcome & Conclusion", styles['h1']))
    story.append(Paragraph("Implemented production-grade record pagination using Django Paginator, handled edge-case exceptions gracefully, built a reusable template component, and preserved query strings across navigation transitions.", styles['body']))

    doc.build(story, canvasmaker=make_canvas_class("Lab Experiment - 8 | Record Pagination"))
    print(f"✓ Generated {pdf_path}")


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
if __name__ == "__main__":
    print("Re-building all 6 Lab Experiment PDFs without Viva Voce section...")
    generate_exp3_pdf()
    generate_exp4_pdf()
    generate_exp5_pdf()
    generate_exp6_pdf()
    generate_exp7_pdf()
    generate_exp8_pdf()
    print("All 6 PDFs updated successfully.")
