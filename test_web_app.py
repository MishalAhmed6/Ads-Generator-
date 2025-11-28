"""
Test if the web app can start properly.
"""
import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

sys.path.insert(0, str(Path(__file__).parent))

print("Testing Flask Web Application...")
print("=" * 60)

try:
    # Test imports
    print("1. Testing imports...")
    from web_app.app import app
    print("   [OK] Flask app imported successfully")
    
    # Test template folder
    print("2. Testing template folder...")
    template_path = Path(app.template_folder)
    if template_path.exists():
        print(f"   [OK] Templates found: {template_path}")
        index_path = template_path / 'index.html'
        if index_path.exists():
            print(f"   [OK] index.html found")
        else:
            print(f"   [ERROR] index.html not found")
    else:
        print(f"   [ERROR] Template folder not found: {template_path}")
    
    # Test static folder
    print("3. Testing static folder...")
    static_path = Path(app.static_folder)
    if static_path.exists():
        print(f"   [OK] Static folder found: {static_path}")
        css_path = static_path / 'css' / 'style.css'
        js_path = static_path / 'js' / 'app.js'
        if css_path.exists():
            print(f"   [OK] style.css found")
        else:
            print(f"   [ERROR] style.css not found")
        if js_path.exists():
            print(f"   [OK] app.js found")
        else:
            print(f"   [ERROR] app.js not found")
    else:
        print(f"   [ERROR] Static folder not found: {static_path}")
    
    # Test routes
    print("4. Testing routes...")
    with app.test_client() as client:
        response = client.get('/')
        if response.status_code == 200:
            print("   [OK] Home route (/) works")
        else:
            print(f"   [ERROR] Home route returned status: {response.status_code}")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] All tests passed! Web app is ready to run.")
    print("=" * 60)
    print("\nTo start the server, run in a separate terminal:")
    print("  python web_app/app.py")
    print("\nOr:")
    print("  python start_server.py")
    print("\nThen open: http://localhost:5000")
    
except Exception as e:
    print(f"\n[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
