#!/usr/bin/env python3
"""
Setup script for Role Research Agent
Handles installation, configuration, and initial setup
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import argparse
from typing import List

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

def print_colored(message: str, color: str = Colors.OKGREEN):
    """Print colored message to terminal"""
    print(f"{color}{message}{Colors.ENDC}")

def run_command(command: List[str], description: str = "") -> bool:
    """Run shell command and return success status"""
    try:
        print_colored(f"Running: {' '.join(command)}", Colors.OKBLUE)
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print_colored(f"Error {description}: {e}", Colors.FAIL)
        if e.stderr:
            print_colored(f"Error output: {e.stderr}", Colors.FAIL)
        return False

def check_python_version():
    """Check if Python version is compatible"""
    print_colored("🐍 Checking Python version...", Colors.HEADER)
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print_colored("❌ Python 3.8+ is required", Colors.FAIL)
        return False
    
    print_colored(f"✅ Python {version.major}.{version.minor}.{version.micro} detected", Colors.OKGREEN)
    return True

def check_system_dependencies():
    """Check for required system dependencies"""
    print_colored("🔧 Checking system dependencies...", Colors.HEADER)
    
    dependencies = ['git', 'curl']
    missing = []
    
    for dep in dependencies:
        if not shutil.which(dep):
            missing.append(dep)
    
    if missing:
        print_colored(f"❌ Missing dependencies: {', '.join(missing)}", Colors.FAIL)
        print_colored("Please install them using your system package manager:", Colors.WARNING)
        print_colored("Ubuntu/Debian: sudo apt-get install " + " ".join(missing), Colors.WARNING)
        print_colored("macOS: brew install " + " ".join(missing), Colors.WARNING)
        return False
    
    print_colored("✅ All system dependencies found", Colors.OKGREEN)
    return True

def create_virtual_environment():
    """Create Python virtual environment"""
    print_colored("🏗️  Creating virtual environment...", Colors.HEADER)
    
    if Path("venv").exists():
        print_colored("Virtual environment already exists, skipping...", Colors.WARNING)
        return True
    
    return run_command([
        sys.executable, "-m", "venv", "venv"
    ], "creating virtual environment")

def get_pip_command():
    """Get the correct pip command for the virtual environment"""
    if sys.platform == "win32":
        return ["venv\\Scripts\\pip"]
    else:
        return ["venv/bin/pip"]

def install_python_dependencies():
    """Install Python dependencies"""
    print_colored("📦 Installing Python dependencies...", Colors.HEADER)
    
    pip_cmd = get_pip_command()
    
    # Upgrade pip
    if not run_command(pip_cmd + ["install", "--upgrade", "pip"], "upgrading pip"):
        return False
    
    # Install requirements
    return run_command(pip_cmd + ["install", "-r", "requirements.txt"], "installing requirements")

def install_playwright():
    """Install Playwright browsers"""
    print_colored("🎭 Installing Playwright browsers...", Colors.HEADER)
    
    if sys.platform == "win32":
        python_cmd = ["venv\\Scripts\\python"]
    else:
        python_cmd = ["venv/bin/python"]
    
    return run_command(python_cmd + ["-m", "playwright", "install"], "installing Playwright browsers")

def create_env_file():
    """Create .env file from template"""
    print_colored("⚙️  Setting up environment configuration...", Colors.HEADER)
    
    if Path(".env").exists():
        print_colored(".env file already exists, skipping...", Colors.WARNING)
        return True
    
    if not Path(".env.example").exists():
        print_colored("❌ .env.example not found", Colors.FAIL)
        return False
    
    try:
        shutil.copy(".env.example", ".env")
        print_colored("✅ Created .env file from template", Colors.OKGREEN)
        print_colored("🔑 Please edit .env file and add your API keys:", Colors.WARNING)
        print_colored("   - OPENAI_API_KEY=your_key_here", Colors.WARNING)
        return True
    except Exception as e:
        print_colored(f"❌ Error creating .env file: {e}", Colors.FAIL)
        return False

def create_directories():
    """Create necessary directories"""
    print_colored("📁 Creating project directories...", Colors.HEADER)
    
    directories = ["data", "logs", "tests", "docs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print_colored(f"Created {directory}/ directory", Colors.OKGREEN)
    
    return True

def initialize_database():
    """Initialize the database"""
    print_colored("🗄️  Initializing database...", Colors.HEADER)
    
    if sys.platform == "win32":
        python_cmd = ["venv\\Scripts\\python"]
    else:
        python_cmd = ["venv/bin/python"]
    
    # Just import the main module to trigger database creation
    test_code = """
import sys
sys.path.append('.')
from main import DatabaseManager
db = DatabaseManager()
print("Database initialized successfully")
"""
    
    try:
        result = subprocess.run(
            python_cmd + ["-c", test_code],
            check=True, capture_output=True, text=True
        )
        print_colored("✅ Database initialized", Colors.OKGREEN)
        return True
    except subprocess.CalledProcessError as e:
        print_colored(f"❌ Database initialization failed: {e}", Colors.FAIL)
        return False

def run_tests():
    """Run the test suite"""
    print_colored("🧪 Running tests...", Colors.HEADER)
    
    if sys.platform == "win32":
        python_cmd = ["venv\\Scripts\\python"]
    else:
        python_cmd = ["venv/bin/python"]
    
    return run_command(python_cmd + ["-m", "pytest", "tests/", "-v"], "running tests")

def start_development_server():
    """Start the development server"""
    print_colored("🚀 Starting development server...", Colors.HEADER)
    
    if sys.platform == "win32":
        python_cmd = ["venv\\Scripts\\python"]
    else:
        python_cmd = ["venv/bin/python"]
    
    print_colored("Starting API server on http://localhost:8000", Colors.OKGREEN)
    print_colored("Press Ctrl+C to stop the server", Colors.WARNING)
    
    try:
        subprocess.run(python_cmd + ["main.py"], check=True)
    except KeyboardInterrupt:
        print_colored("\n✅ Server stopped", Colors.OKGREEN)
    except subprocess.CalledProcessError as e:
        print_colored(f"❌ Server failed to start: {e}", Colors.FAIL)
        return False
    
    return True

def show_usage_info():
    """Show usage information"""
    print_colored("\n🎉 Setup completed successfully!", Colors.HEADER)
    print_colored("\n📋 Next steps:", Colors.OKBLUE)
    print_colored("1. Edit .env file and add your OpenAI API key", Colors.OKGREEN)
    print_colored("2. Run the API server:", Colors.OKGREEN)
    
    if sys.platform == "win32":
        print_colored("   venv\\Scripts\\python main.py", Colors.OKCYAN)
    else:
        print_colored("   venv/bin/python main.py", Colors.OKCYAN)
    
    print_colored("3. In another terminal, start the web UI:", Colors.OKGREEN)
    
    if sys.platform == "win32":
        print_colored("   venv\\Scripts\\streamlit run streamlit_app.py", Colors.OKCYAN)
    else:
        print_colored("   venv/bin/streamlit run streamlit_app.py", Colors.OKCYAN)
    
    print_colored("\n🔗 URLs:", Colors.OKBLUE)
    print_colored("   API: http://localhost:8000", Colors.OKCYAN)
    print_colored("   Docs: http://localhost:8000/docs", Colors.OKCYAN)
    print_colored("   Web UI: http://localhost:8501", Colors.OKCYAN)
    
    print_colored("\n📚 Documentation:", Colors.OKBLUE)
    print_colored("   README.md - Main documentation", Colors.OKCYAN)
    print_colored("   docs/ - Additional guides", Colors.OKCYAN)

def main():
    """Main setup function"""
    parser = argparse.ArgumentParser(description="Setup Role Research Agent")
    parser.add_argument("--skip-deps", action="store_true", help="Skip dependency installation")
    parser.add_argument("--skip-tests", action="store_true", help="Skip running tests")
    parser.add_argument("--start-server", action="store_true", help="Start server after setup")
    parser.add_argument("--docker", action="store_true", help="Setup for Docker deployment")
    
    args = parser.parse_args()
    
    print_colored("🔍 Role Research Agent Setup", Colors.HEADER)
    print_colored("=" * 50, Colors.HEADER)
    
    setup_steps = [
        ("Python version", check_python_version),
        ("System dependencies", check_system_dependencies),
        ("Project directories", create_directories),
        ("Environment file", create_env_file),
    ]
    
    if not args.skip_deps:
        setup_steps.extend([
            ("Virtual environment", create_virtual_environment),
            ("Python dependencies", install_python_dependencies),
            ("Playwright browsers", install_playwright),
        ])
    
    setup_steps.append(("Database", initialize_database))
    
    if not args.skip_tests:
        setup_steps.append(("Tests", run_tests))
    
    # Run setup steps
    for step_name, step_function in setup_steps:
        if not step_function():
            print_colored(f"❌ Setup failed at: {step_name}", Colors.FAIL)
            sys.exit(1)
    
    show_usage_info()
    
    if args.start_server:
        start_development_server()

if __name__ == "__main__":
    main()