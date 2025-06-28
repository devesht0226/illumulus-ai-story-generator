# Simple Setup Guide

## Step 1: Install DeepFace API Dependencies

```bash
cd frontend/deepface-service
pip install -r requirements.txt
```

## Step 2: Start DeepFace API Server

```bash
cd frontend/deepface-service
python deepface_api_server.py
```

You should see:
```
🚀 Starting DeepFace API Server...
📡 Server will be available at: http://localhost:8000
🔍 Analysis endpoint: http://localhost:8000/analyze
```

## Step 3: Install Streamlit UI Dependencies

Open a **new terminal** and run:
```bash
cd frontend/ai_story_ui
pip install -r requirements.txt
```

## Step 4: Start Streamlit App

```bash
cd frontend/ai_story_ui
streamlit run app.py
```

You should see:
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

## Step 5: Test the Integration

1. Open http://localhost:8501 in your browser
2. Navigate to "Camera & Character" page
3. Take a photo
4. Click "🔍 Analyze with DeepFace API"

## Troubleshooting

### If DeepFace API fails to start:
- Check if TensorFlow is installed correctly
- Try: `pip install tensorflow==2.12.0`
- Make sure you have enough RAM (4GB+ recommended)

### If Streamlit fails to start:
- Check if all dependencies are installed
- Try: `pip install streamlit requests pillow`

### If API connection fails:
- Make sure DeepFace API is running on port 8000
- Check if port 8000 is not used by another application

## Test Script

Run this to check if everything is working:
```bash
cd frontend
python test_setup.py
``` 