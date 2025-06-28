#!/usr/bin/env python3
"""
Simple test script to check if the DeepFace API is working
"""

import requests
import json

def test_deepface_api():
    """Test if the DeepFace API is running and responding"""
    
    print("🔍 Testing DeepFace API connection...")
    
    try:
        # Test basic connectivity
        response = requests.get("http://localhost:8000/", timeout=5)
        print(f"✅ API is running! Status: {response.status_code}")
        
        # Test health endpoint if available
        try:
            health_response = requests.get("http://localhost:8000/health", timeout=5)
            print(f"✅ Health check: {health_response.status_code}")
        except:
            print("⚠️ Health endpoint not available (this is okay)")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to DeepFace API at http://localhost:8000")
        print("   Make sure the API server is running:")
        print("   cd frontend/deepface-service")
        print("   python deepface_api_server.py")
        return False
        
    except Exception as e:
        print(f"❌ Error testing API: {str(e)}")
        return False
    
    return True

def test_streamlit_dependencies():
    """Test if Streamlit dependencies are available"""
    
    print("\n🔍 Testing Streamlit dependencies...")
    
    try:
        import streamlit
        print("✅ Streamlit is available")
    except ImportError as e:
        print(f"❌ Streamlit not available: {e}")
        print("   Install with: pip install streamlit==1.25.0")
        return False
    
    try:
        import requests
        print("✅ Requests is available")
    except ImportError as e:
        print(f"❌ Requests not available: {e}")
        print("   Install with: pip install requests==2.31.0")
        return False
    
    try:
        from PIL import Image
        print("✅ Pillow is available")
    except ImportError as e:
        print(f"❌ Pillow not available: {e}")
        print("   Install with: pip install pillow==9.5.0")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 Illumulus Setup Test")
    print("=" * 40)
    
    # Test API
    api_ok = test_deepface_api()
    
    # Test Streamlit dependencies
    streamlit_ok = test_streamlit_dependencies()
    
    print("\n" + "=" * 40)
    if api_ok and streamlit_ok:
        print("✅ All tests passed! You can now run:")
        print("   cd frontend/ai_story_ui")
        print("   streamlit run app.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.") 