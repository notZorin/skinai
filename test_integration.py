"""Quick integration test for the SkinAI platform."""
import sys
try:
    import requests
except ImportError:
    # Install requests into the venv
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "-q"])
    import requests

from PIL import Image

# Create a test image
img = Image.new("RGB", (224, 224), color=(180, 120, 90))
img.save("test_lesion.jpg")

BASE = "http://127.0.0.1:5000"
passed = 0
failed = 0

def check(name, condition):
    global passed, failed
    if condition:
        print(f"  PASS: {name}")
        passed += 1
    else:
        print(f"  FAIL: {name}")
        failed += 1

# Test 1: Home page
print("\n[1] Home Page")
r = requests.get(f"{BASE}/")
check("Status 200", r.status_code == 200)
check("Contains SkinAI", "SkinAI" in r.text)
check("Contains ABCDE", "ABCDE" in r.text)
check("Contains disclaimer", "Medical Disclaimer" in r.text)

# Test 2: Analysis page
print("\n[2] Analysis Page")
r = requests.get(f"{BASE}/analysis")
check("Status 200", r.status_code == 200)
check("Contains upload zone", "upload-zone" in r.text)
check("Contains demo mode banner", "Demo Mode" in r.text)

# Test 3: Upload and inference
print("\n[3] Upload & Inference")
with open("test_lesion.jpg", "rb") as f:
    r = requests.post(
        f"{BASE}/analysis",
        files={"image": ("test_lesion.jpg", f, "image/jpeg")},
        allow_redirects=True,
    )
check("Status 200 (after redirect)", r.status_code == 200)
check("Contains gauge chart", "gauge" in r.text)
check("Contains probability bars", "prob-bar" in r.text)
check("Contains explainability", "Explainability" in r.text)
check("Contains risk badge", "risk-badge" in r.text)
check("Contains ABCDE assessment", "ABCDE Criteria" in r.text)

# Test 4: History page
print("\n[4] History Page")
# Use same session
session = requests.Session()
with open("test_lesion.jpg", "rb") as f:
    session.post(f"{BASE}/analysis", files={"image": ("test.jpg", f, "image/jpeg")})
r = session.get(f"{BASE}/history")
check("Status 200", r.status_code == 200)
check("Contains history item", "history-item" in r.text)

# Test 5: 404 page
print("\n[5] Error Handling")
r = requests.get(f"{BASE}/nonexistent")
check("Status 404", r.status_code == 404)

print(f"\n{'='*40}")
print(f"Results: {passed} passed, {failed} failed")

import os
os.remove("test_lesion.jpg")
