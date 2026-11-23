import os
import sys
import subprocess

# Ensure project directory is in sys.path
sys.path.insert(0, '/Users/adityasingh/.gemini/antigravity/scratch/InventoryManagement')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stockease.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth.models import User

client = Client()
admin_user = User.objects.get(username='admin')
client.force_login(admin_user)

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT_DIR = "/Users/adityasingh/.gemini/antigravity/scratch/InventoryManagement/lab_screenshots"
os.makedirs(OUT_DIR, exist_ok=True)

pages = [
    ("exp3_admin_dashboard.png", "/admin/", "/tmp/admin_dashboard.html"),
    ("exp3_admin_product_list.png", "/admin/inventory/product/", "/tmp/admin_product_list.html"),
]

for img_name, url, temp_html in pages:
    resp = client.get(url)
    content = resp.content.decode('utf-8')
    content = content.replace('href="/static/', 'href="http://127.0.0.1:8000/static/')
    content = content.replace('src="/static/', 'src="http://127.0.0.1:8000/static/')
    with open(temp_html, 'w', encoding='utf-8') as f:
        f.write(content)

    out_path = os.path.join(OUT_DIR, img_name)
    cmd = [
        CHROME_BIN,
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        "--force-device-scale-factor=2",
        "--virtual-time-budget=2000",
        "--user-data-dir=/tmp/chrome-admin-hi-res",
        f"--screenshot={out_path}",
        "--window-size=1200,800",
        f"file://{temp_html}"
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if os.path.exists(out_path):
        print(f"✓ Successfully generated {img_name} ({os.path.getsize(out_path)/1024:.1f} KB)")
    else:
        print(f"✗ Failed {img_name}")

print("Admin screenshot generation complete.")
