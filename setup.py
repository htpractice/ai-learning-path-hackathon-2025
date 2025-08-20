#!/usr/bin/env python3
"""
Setup script for AI Learning Management System
This script helps set up the application environment and dependencies.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    print("🔍 Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version} is compatible")
    return True

def setup_virtual_environment():
    """Set up virtual environment if it doesn't exist."""
    venv_path = Path("hackathon")
    if venv_path.exists():
        print("✅ Virtual environment already exists")
        return True
    
    return run_command(
        "python3 -m venv hackathon",
        "Creating virtual environment"
    )

def install_dependencies():
    """Install Python dependencies."""
    # Check if we're in the virtual environment
    if "hackathon" not in sys.executable:
        print("⚠️  Please activate the virtual environment first:")
        print("   source hackathon/bin/activate  (Linux/Mac)")
        print("   hackathon\\Scripts\\activate     (Windows)")
        return False
    
    return run_command(
        "pip install -r requirements.txt",
        "Installing Python dependencies"
    )

def create_env_file():
    """Create .env file from template if it doesn't exist."""
    env_file = Path(".env")
    template_file = Path("env_template.txt")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if template_file.exists():
        shutil.copy(template_file, env_file)
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file with your actual configuration values")
        return True
    else:
        print("❌ env_template.txt not found")
        return False

def check_database_connection():
    """Check if database connection parameters are configured."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        required_vars = [
            'POSTGRES_HOST', 'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var) or os.getenv(var) == f'your_{var.lower()}_here':
                missing_vars.append(var)
        
        if missing_vars:
            print("⚠️  Please configure the following environment variables in .env:")
            for var in missing_vars:
                print(f"   - {var}")
            return False
        
        print("✅ Database configuration variables are set")
        return True
    except ImportError:
        print("⚠️  python-dotenv not installed yet")
        return True

def main():
    """Main setup function."""
    print("🚀 Setting up AI Learning Management System")
    print("=" * 50)
    
    steps = [
        ("Check Python version", check_python_version),
        ("Setup virtual environment", setup_virtual_environment),
        ("Create .env file", create_env_file),
    ]
    
    for step_name, step_func in steps:
        if not step_func():
            print(f"\n❌ Setup failed at: {step_name}")
            return False
        print()
    
    print("🎉 Basic setup completed!")
    print("\nNext steps:")
    print("1. Activate the virtual environment:")
    print("   source hackathon/bin/activate")
    print("\n2. Install dependencies:")
    print("   pip install -r requirements.txt")
    print("\n3. Configure your .env file with actual values")
    print("\n4. Set up your databases (PostgreSQL + pgvector)")
    print("   psql -f database_setup.sql")
    print("\n5. Test Bedrock API connection:")
    print("   python test_bedrock_api.py")
    print("\n6. Run the application:")
    print("   python app.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
