# Multi LLM Chatbot - Complete Application Launcher
# This script starts both the FastAPI backend and Streamlit frontend

param(
    [switch]$SkipChecks,    # Skip port availability checks
    [switch]$NoOpen,        # Don't open browsers automatically
    [string]$BackendPort = "8000",
    [string]$FrontendPort = "8501"
)

# Color definitions for better output
$Colors = @{
    Success = "Green"
    Warning = "Yellow" 
    Error = "Red"
    Info = "Cyan"
    Header = "Magenta"
}

function Write-ColorOutput {
    param($Message, $Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Test-Port {
    param([string]$Port)
    try {
        $connection = Test-NetConnection -ComputerName localhost -Port $Port -InformationLevel Quiet -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
        return $connection
    }
    catch {
        return $false
    }
}

function Test-PythonEnvironment {
    try {
        $pythonVersion = python --version 2>$null
        if ($pythonVersion) {
            Write-ColorOutput "✓ Python found: $pythonVersion" $Colors.Success
            return $true
        } else {
            Write-ColorOutput "✗ Python not found in PATH" $Colors.Error
            return $false
        }
    }
    catch {
        Write-ColorOutput "✗ Error checking Python environment" $Colors.Error
        return $false
    }
}

function Test-Dependencies {
    Write-ColorOutput "🔍 Checking dependencies..." $Colors.Info
    
    # Check for required Python packages
    $requiredPackages = @("fastapi", "uvicorn", "streamlit", "requests", "pydantic")
    $missingPackages = @()
    
    foreach ($package in $requiredPackages) {
        $result = python -c "import $package; print('OK')" 2>$null
        if ($result -eq "OK") {
            Write-ColorOutput "  ✓ $package" $Colors.Success
        } else {
            Write-ColorOutput "  ✗ $package (missing)" $Colors.Warning
            $missingPackages += $package
        }
    }
    
    if ($missingPackages.Count -gt 0) {
        Write-ColorOutput "⚠️ Missing packages detected. Install them with:" $Colors.Warning
        Write-ColorOutput "pip install $($missingPackages -join ' ')" $Colors.Info
        
        $install = Read-Host "Install missing packages now? (y/N)"
        if ($install -eq "y" -or $install -eq "Y") {
            Write-ColorOutput "📦 Installing missing packages..." $Colors.Info
            pip install $($missingPackages -join ' ')
        } else {
            Write-ColorOutput "❌ Cannot proceed without required packages" $Colors.Error
            exit 1
        }
    }
}

function Start-Backend {
    Write-ColorOutput "🚀 Starting Backend API..." $Colors.Info
    
    # Check if already running
    if (-not $SkipChecks -and (Test-Port $BackendPort)) {
        Write-ColorOutput "✅ Backend already running on port $BackendPort" $Colors.Warning
        return $true
    }
    
    # Start backend in new PowerShell window
    $backendPath = Join-Path $PSScriptRoot "..\backend"
    $backendCommand = "cd '$backendPath'; python -m uvicorn app.main:app --host 127.0.0.1 --port $BackendPort --reload"
    
    try {
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host 'Backend API Server' -ForegroundColor Green; Write-Host 'Port: $BackendPort' -ForegroundColor Yellow; Write-Host 'Press Ctrl+C to stop' -ForegroundColor Red; Write-Host ''; $backendCommand"
        
        # Wait for backend to start
        Write-ColorOutput "⏳ Waiting for backend to initialize..." $Colors.Info
        $maxAttempts = 30
        $attempt = 0
        
        do {
            Start-Sleep -Seconds 1
            $attempt++
            $isRunning = Test-Port $BackendPort
            
            if ($attempt % 5 -eq 0) {
                Write-ColorOutput "  Still waiting... ($attempt/$maxAttempts)" $Colors.Info
            }
        } while (-not $isRunning -and $attempt -lt $maxAttempts)
        
        if ($isRunning) {
            Write-ColorOutput "✅ Backend started successfully on port $BackendPort" $Colors.Success
            return $true
        } else {
            Write-ColorOutput "❌ Backend failed to start within $maxAttempts seconds" $Colors.Error
            return $false
        }
    }
    catch {
        Write-ColorOutput "❌ Error starting backend: $($_.Exception.Message)" $Colors.Error
        return $false
    }
}

function Start-Frontend {
    Write-ColorOutput "🎨 Starting Frontend..." $Colors.Info
    
    # Check if already running
    if (-not $SkipChecks -and (Test-Port $FrontendPort)) {
        Write-ColorOutput "✅ Frontend already running on port $FrontendPort" $Colors.Warning
        return $true
    }
    
    # Start frontend in new PowerShell window
    $frontendPath = Join-Path $PSScriptRoot "..\frontend"
    $frontendCommand = "cd '$frontendPath'; streamlit run app.py --server.port $FrontendPort"
    
    try {
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host 'Streamlit Frontend' -ForegroundColor Green; Write-Host 'Port: $FrontendPort' -ForegroundColor Yellow; Write-Host 'Press Ctrl+C to stop' -ForegroundColor Red; Write-Host ''; $frontendCommand"
        
        # Wait for frontend to start
        Write-ColorOutput "⏳ Waiting for frontend to initialize..." $Colors.Info
        $maxAttempts = 20
        $attempt = 0
        
        do {
            Start-Sleep -Seconds 1
            $attempt++
            $isRunning = Test-Port $FrontendPort
            
            if ($attempt % 5 -eq 0) {
                Write-ColorOutput "  Still waiting... ($attempt/$maxAttempts)" $Colors.Info
            }
        } while (-not $isRunning -and $attempt -lt $maxAttempts)
        
        if ($isRunning) {
            Write-ColorOutput "✅ Frontend started successfully on port $FrontendPort" $Colors.Success
            return $true
        } else {
            Write-ColorOutput "❌ Frontend failed to start within $maxAttempts seconds" $Colors.Error
            return $false
        }
    }
    catch {
        Write-ColorOutput "❌ Error starting frontend: $($_.Exception.Message)" $Colors.Error
        return $false
    }
}

function Show-ApplicationInfo {
    Write-ColorOutput "`n" + "="*60 $Colors.Header
    Write-ColorOutput "🎉 Multi LLM Chatbot Application Started!" $Colors.Header
    Write-ColorOutput "="*60 $Colors.Header
    Write-ColorOutput ""
    Write-ColorOutput "📱 Application URLs:" $Colors.Info
    Write-ColorOutput "  Frontend (Streamlit): http://localhost:$FrontendPort" $Colors.Success
    Write-ColorOutput "  Backend API:          http://localhost:$BackendPort" $Colors.Success  
    Write-ColorOutput "  API Documentation:    http://localhost:$BackendPort/docs" $Colors.Success
    Write-ColorOutput ""
    Write-ColorOutput "💡 Usage Tips:" $Colors.Info
    Write-ColorOutput "  • Open the frontend URL to start chatting"
    Write-ColorOutput "  • Check API status in the sidebar"
    Write-ColorOutput "  • Select a model from the dropdown"
    Write-ColorOutput "  • Use API docs to explore endpoints programmatically"
    Write-ColorOutput ""
    Write-ColorOutput "🛑 To Stop:" $Colors.Warning
    Write-ColorOutput "  • Close the PowerShell windows that opened"
    Write-ColorOutput "  • Or press Ctrl+C in each window"
    Write-ColorOutput ""
    Write-ColorOutput "="*60 $Colors.Header
}

# Main execution
Clear-Host
Write-ColorOutput "🤖 Multi LLM Chatbot - Application Launcher" $Colors.Header
Write-ColorOutput "Starting backend and frontend services..." $Colors.Info
Write-ColorOutput ""

# Check Python environment
if (-not (Test-PythonEnvironment)) {
    Write-ColorOutput "❌ Python environment check failed" $Colors.Error
    exit 1
}

# Check dependencies
if (-not $SkipChecks) {
    Test-Dependencies
}

# Start backend
$backendStarted = Start-Backend
if (-not $backendStarted) {
    Write-ColorOutput "❌ Failed to start backend. Exiting." $Colors.Error
    exit 1
}

# Start frontend
$frontendStarted = Start-Frontend
if (-not $frontendStarted) {
    Write-ColorOutput "❌ Failed to start frontend. Backend may still be running." $Colors.Error
    exit 1
}

# Show application information
Show-ApplicationInfo

# Open browsers if not disabled
if (-not $NoOpen) {
    Write-ColorOutput "🌐 Opening applications in browser..." $Colors.Info
    Start-Sleep -Seconds 2
    
    try {
        Start-Process "http://localhost:$FrontendPort"  # Open frontend
        Start-Sleep -Seconds 1
        Start-Process "http://localhost:$BackendPort/docs"  # Open API docs
    }
    catch {
        Write-ColorOutput "⚠️ Could not auto-open browsers. Please open URLs manually." $Colors.Warning
    }
}

Write-ColorOutput "`n✨ All services started successfully!" $Colors.Success
Write-ColorOutput "Press any key to exit this launcher (services will continue running)..." $Colors.Info
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")