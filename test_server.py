import requests
import sys

def test_server():
    """Test if the Flask server is running"""
    try:
        response = requests.get('http://localhost:5000/', timeout=2)
        if response.status_code == 200:
            print("✅ Server is running successfully!")
            print("📍 Access the app at: http://localhost:5000")
            return True
        else:
            print(f"⚠️ Server returned status code: {response.status_code}")
            return False
    except requests.ConnectionError:
        print("❌ Server is not running!")
        print("\nTo start the server:")
        print("1. Activate virtual environment: venv\\Scripts\\activate")
        print("2. Start the server: python src/web/app.py")
        print("\nOr simply double-click: start_web.bat")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_server()