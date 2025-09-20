#!/usr/bin/env python3
"""
Multi LLM Chatbot - Application Launcher
Cross-platform script to start both backend and frontend services
"""

import os
import sys
import subprocess
import time
import webbrowser
import socket
from pathlib import Path
import argparse

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_colored(message, color=Colors.ENDC):
    """Print colored message to terminal"""
    print(f"{color}{message}{Colors.ENDC}")

def check_port(port):
    """Check if a port is available"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            result = s.connect_ex(('localhost', port))
            return result == 0  # Port is in use if result is 0
    except Exception:
        return False

def check_python_package(package_name):
    """Check if a Python package is installed"""
    try:
        subprocess.run([sys.executable, '-c', f'import {package_name}'], 
                      check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False

def check_dependencies():
    """Check if all required dependencies are installed"""
    print_colored("🔍 Checking dependencies...", Colors.OKCYAN)
    
    required_packages = ['fastapi', 'uvicorn', 'streamlit', 'requests', 'pydantic']
    missing_packages = []
    
    for package in required_packages:
        if check_python_package(package):
            print_colored(f"  ✓ {package}", Colors.OKGREEN)
        else:
            print_colored(f"  ✗ {package} (missing)", Colors.WARNING)
            missing_packages.append(package)
    
    if missing_packages:
        print_colored("⚠️ Missing packages detected!", Colors.WARNING)
        print_colored(f"Install them with: pip install {' '.join(missing_packages)}", Colors.OKCYAN)
        
        response = input("Install missing packages now? (y/N): ").lower().strip()
        if response in ['y', 'yes']:
            print_colored("📦 Installing missing packages...", Colors.OKCYAN)
            try:
                subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing_packages, check=True)
                print_colored("✅ Packages installed successfully!", Colors.OKGREEN)
            except subprocess.CalledProcessError as e:
                print_colored(f"❌ Failed to install packages: {e}", Colors.FAIL)
                return False
        else:
            print_colored("❌ Cannot proceed without required packages", Colors.FAIL)
            return False
    
    return True

def start_backend(backend_port=8000):
    """Start the FastAPI backend"""
    print_colored("🚀 Starting Backend API...", Colors.OKCYAN)
    
    if check_port(backend_port):
        print_colored(f"✅ Backend already running on port {backend_port}", Colors.WARNING)
        return True
    
    # Get the backend directory
    script_dir = Path(__file__).parent
    backend_dir = script_dir.parent / 'backend'
    
    if not backend_dir.exists():
        print_colored(f"❌ Backend directory not found: {backend_dir}", Colors.FAIL)
        return False
    
    # Start backend process
    try:
        cmd = [
            sys.executable, '-m', 'uvicorn', 
            'app.main:app', 
            '--host', '127.0.0.1', 
            '--port', str(backend_port),
            '--reload'
        ]
        
        if os.name == 'nt':  # Windows
            subprocess.Popen(cmd, cwd=backend_dir, creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:  # Unix/Linux/Mac
            subprocess.Popen(cmd, cwd=backend_dir)
        
        # Wait for backend to start
        print_colored("⏳ Waiting for backend to initialize...", Colors.OKCYAN)
        max_attempts = 30
        for attempt in range(max_attempts):
            if check_port(backend_port):
                print_colored(f"✅ Backend started successfully on port {backend_port}", Colors.OKGREEN)
                return True
            
            time.sleep(1)
            if attempt % 5 == 4:
                print_colored(f"  Still waiting... ({attempt + 1}/{max_attempts})", Colors.OKCYAN)
        
        print_colored(f"❌ Backend failed to start within {max_attempts} seconds", Colors.FAIL)
        return False
        
    except Exception as e:
        print_colored(f"❌ Error starting backend: {e}", Colors.FAIL)
        return False

def start_frontend(frontend_port=8501):
    """Start the Streamlit frontend"""
    print_colored("🎨 Starting Frontend...", Colors.OKCYAN)
    
    if check_port(frontend_port):
        print_colored(f"✅ Frontend already running on port {frontend_port}", Colors.WARNING)
        return True
    
    # Get the frontend directory
    script_dir = Path(__file__).parent
    frontend_dir = script_dir.parent / 'frontend'
    
    if not frontend_dir.exists():
        print_colored(f"❌ Frontend directory not found: {frontend_dir}", Colors.FAIL)
        return False
    
    # Start frontend process
    try:
        cmd = [
            sys.executable, '-m', 'streamlit', 'run', 'app.py',
            '--server.port', str(frontend_port)
        ]
        
        if os.name == 'nt':  # Windows
            subprocess.Popen(cmd, cwd=frontend_dir, creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:  # Unix/Linux/Mac
            subprocess.Popen(cmd, cwd=frontend_dir)
        
        # Wait for frontend to start
        print_colored("⏳ Waiting for frontend to initialize...", Colors.OKCYAN)
        max_attempts = 20
        for attempt in range(max_attempts):
            if check_port(frontend_port):
                print_colored(f"✅ Frontend started successfully on port {frontend_port}", Colors.OKGREEN)
                return True
            
            time.sleep(1)
            if attempt % 5 == 4:
                print_colored(f"  Still waiting... ({attempt + 1}/{max_attempts})", Colors.OKCYAN)
        
        print_colored(f"❌ Frontend failed to start within {max_attempts} seconds", Colors.FAIL)
        return False
        
    except Exception as e:
        print_colored(f"❌ Error starting frontend: {e}", Colors.FAIL)
        return False

def show_application_info(backend_port, frontend_port):
    """Display application information"""
    print_colored("\n" + "="*60, Colors.HEADER)
    print_colored("🎉 Multi LLM Chatbot Application Started!", Colors.HEADER)
    print_colored("="*60, Colors.HEADER)
    print()
    print_colored("📱 Application URLs:", Colors.OKCYAN)
    print_colored(f"  Frontend (Streamlit): http://localhost:{frontend_port}", Colors.OKGREEN)
    print_colored(f"  Backend API:          http://localhost:{backend_port}", Colors.OKGREEN)
    print_colored(f"  API Documentation:    http://localhost:{backend_port}/docs", Colors.OKGREEN)
    print()
    print_colored("💡 Usage Tips:", Colors.OKCYAN)
    print_colored("  • Open the frontend URL to start chatting")
    print_colored("  • Check API status in the sidebar")
    print_colored("  • Select a model from the dropdown")
    print_colored("  • Use API docs to explore endpoints programmatically")
    print()
    print_colored("🛑 To Stop:", Colors.WARNING)
    print_colored("  • Close the terminal windows that opened")
    print_colored("  • Or press Ctrl+C in each window")
    print()
    print_colored("="*60, Colors.HEADER)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Multi LLM Chatbot Application Launcher")
    parser.add_argument("--backend-port", type=int, default=8000, help="Backend port (default: 8000)")
    parser.add_argument("--frontend-port", type=int, default=8501, help="Frontend port (default: 8501)")
    parser.add_argument("--no-browser", action="store_true", help="Don't open browser automatically")
    parser.add_argument("--skip-deps", action="store_true", help="Skip dependency check")
    
    args = parser.parse_args()
    
    print_colored("🤖 Multi LLM Chatbot - Application Launcher", Colors.HEADER)
    print_colored("Starting backend and frontend services...", Colors.OKCYAN)
    print()
    
    # Check dependencies
    if not args.skip_deps:
        if not check_dependencies():
            sys.exit(1)
    
    # Start backend
    if not start_backend(args.backend_port):
        print_colored("❌ Failed to start backend. Exiting.", Colors.FAIL)
        sys.exit(1)
    
    # Start frontend
    if not start_frontend(args.frontend_port):
        print_colored("❌ Failed to start frontend. Backend may still be running.", Colors.FAIL)
        sys.exit(1)
    
    # Show application information
    show_application_info(args.backend_port, args.frontend_port)
    
    # Open browsers if not disabled
    if not args.no_browser:
        print_colored("🌐 Opening applications in browser...", Colors.OKCYAN)
        time.sleep(2)
        
        try:
            webbrowser.open(f"http://localhost:{args.frontend_port}")
            time.sleep(1)
            webbrowser.open(f"http://localhost:{args.backend_port}/docs")
        except Exception as e:
            print_colored("⚠️ Could not auto-open browsers. Please open URLs manually.", Colors.WARNING)
    
    print_colored("\n✨ All services started successfully!", Colors.OKGREEN)
    print_colored("Press Enter to exit this launcher (services will continue running)...", Colors.OKCYAN)
    input()

if __name__ == "__main__":
    main()