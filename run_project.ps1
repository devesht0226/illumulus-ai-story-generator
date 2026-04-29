# Illumulus Project - Single Command Runner
# This script starts both the DeepFace API service and the Streamlit frontend

Write-Host "🚀 Starting Illumulus Project..." -ForegroundColor Green
Write-Host ""

# Get the script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = $scriptDir

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python first." -ForegroundColor Red
    exit 1
}

# Function to check if a port is in use
function Test-Port {
    param([int]$Port)
    $connection = Test-NetConnection -ComputerName localhost -Port $Port -InformationLevel Quiet -WarningAction SilentlyContinue
    return $connection
}

# Check if port 8000 is already in use
if (Test-Port -Port 8000) {
    Write-Host "⚠️  Port 8000 is already in use. DeepFace API might already be running." -ForegroundColor Yellow
} else {
    Write-Host "📡 Starting DeepFace API service on port 8000..." -ForegroundColor Cyan
    
    # Start DeepFace API in a new window
    $deepfacePath = Join-Path $projectRoot "frontend\deepface-service"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$deepfacePath'; Write-Host '🔍 DeepFace API Service' -ForegroundColor Cyan; python deepface_api_server.py" -WindowStyle Normal
    
    # Wait a bit for the API to start
    Start-Sleep -Seconds 3
}

# Check if port 8501 is already in use (default Streamlit port)
if (Test-Port -Port 8501) {
    Write-Host "⚠️  Port 8501 is already in use. Streamlit might already be running." -ForegroundColor Yellow
} else {
    Write-Host "🎨 Starting Streamlit frontend..." -ForegroundColor Cyan
    
    # Start Streamlit in a new window
    $streamlitPath = Join-Path $projectRoot "frontend\ai_story_ui"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$streamlitPath'; Write-Host '🎨 Streamlit Frontend' -ForegroundColor Cyan; streamlit run app.py" -WindowStyle Normal
}

Write-Host ""
Write-Host "✅ Project started!" -ForegroundColor Green
Write-Host ""
Write-Host "Services running:" -ForegroundColor Yellow
Write-Host "  • DeepFace API: http://localhost:8000" -ForegroundColor White
Write-Host "  • Streamlit UI: http://localhost:8501" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop all services (close the windows manually)" -ForegroundColor Gray

