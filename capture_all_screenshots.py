import subprocess
import os
import time

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT_DIR = "/Users/adityasingh/.gemini/antigravity/scratch/InventoryManagement/lab_screenshots"
os.makedirs(OUT_DIR, exist_ok=True)

targets = [
    ("exp3_home.png", "http://127.0.0.1:8000/"),
    ("exp3_products.png", "http://127.0.0.1:8000/products/"),
    ("exp3_validation.png", "http://127.0.0.1:8000/validation/"),
    ("exp4_dynamic_demo.png", "http://127.0.0.1:8000/dynamic/"),
    ("exp5_crud_dashboard.png", "http://127.0.0.1:8000/crud/"),
    ("exp5_add_product.png", "http://127.0.0.1:8000/products/add/"),
    ("exp6_signup.png", "http://127.0.0.1:8000/signup/"),
    ("exp6_login.png", "http://127.0.0.1:8000/login/"),
    ("exp7_profile.png", "http://127.0.0.1:8000/profile/?preview=1"),
    ("exp8_pagination_page1.png", "http://127.0.0.1:8000/products/?page=1"),
    ("exp8_pagination_page2.png", "http://127.0.0.1:8000/products/?page=2"),
    ("exp9_deploy_hub.png", "http://127.0.0.1:8000/deploy/"),
    ("exp10_git_workflow.png", "http://127.0.0.1:8000/git-workflow/"),
    ("exp10_crud_dashboard.png", "http://127.0.0.1:8000/crud/"),
]

for filename, url in targets:
    out_path = os.path.join(OUT_DIR, filename)
    cmd = [
        CHROME_BIN,
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        "--force-device-scale-factor=2",
        "--virtual-time-budget=2000",
        "--user-data-dir=/tmp/chrome-capture-profile",
        f"--screenshot={out_path}",
        "--window-size=1280,820",
        url
    ]
    print(f"Capturing {filename} from {url}...")
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if os.path.exists(out_path):
        size_kb = os.path.getsize(out_path) / 1024
        print(f"  ✓ Saved {filename} ({size_kb:.1f} KB)")
    else:
        print(f"  ✗ Failed {filename}: {res.stderr[:200]}")
    time.sleep(0.5)

print("All captures completed.")
