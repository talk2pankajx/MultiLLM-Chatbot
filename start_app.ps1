# PowerShell script to start the Multi LLM Chatbot application

Write-Host "Starting Multi LLM Chatbot Application..." -ForegroundColor Green

# Function to check if a port is in use
function Test-Port {
    param($Port)
    $connection = Test-NetConnection -ComputerName localhost -Port $Port -InformationLevel Quiet -WarningAction SilentlyContinue
    return $connection
}

# Check if backend is already running
if (Test-Port 8000) {
    Write-Host "Backend API already running on port 8000" -ForegroundColor Yellow
} else {
    Write-Host "Starting Backend API..." -ForegroundColor Cyan
    Start-Process powershell -ArgumentList "-Command", "cd '$PWD\backend'; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
    Start-Sleep -Seconds 3
}

# Check if frontend is already running
if (Test-Port 8501) {
    Write-Host "Frontend already running on port 8501" -ForegroundColor Yellow
} else {
    Write-Host "Starting Frontend..." -ForegroundColor Cyan
    Start-Process powershell -ArgumentList "-Command", "cd '$PWD\frontend'; streamlit run app.py"
    Start-Sleep -Seconds 2
}

Write-Host "" 
Write-Host "Application is starting up!" -ForegroundColor Green
Write-Host "Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "Frontend: http://localhost:8501" -ForegroundColor White
Write-Host ""
Write-Host "Please wait a moment for both services to fully start..." -ForegroundColor Yellow
Write-Host "Tip: Check the API status in the frontend sidebar once it loads" -ForegroundColor Blue
