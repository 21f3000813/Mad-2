#!/usr/bin/env python3
"""
Setup script for testing Celery tasks
This script helps you set up the necessary environment variables and configurations
"""

import os
import sys

def create_env_file():
    """Create a .env file with sample configuration"""
    env_content = """# Email Configuration for Testing
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Google Chat Webhook (Optional)
GOOGLE_CHAT_WEBHOOK_URL=https://chat.googleapis.com/v1/spaces/YOUR_SPACE/messages?key=YOUR_KEY

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Database
DATABASE_URL=sqlite:///parking_app.db
"""
    
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    
    if os.path.exists(env_path):
        print(f"✅ .env file already exists at {env_path}")
        return True
    
    try:
        with open(env_path, 'w') as f:
            f.write(env_content)
        print(f"✅ Created .env file at {env_path}")
        print("📝 Please edit the .env file with your actual email credentials")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def check_redis_connection():
    """Check if Redis is running and accessible"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis is running and accessible")
        return True
    except ImportError:
        print("❌ Redis package not installed")
        print("Install with: pip install redis")
        return False
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        print("Make sure Redis is running: redis-server")
        return False

def check_required_packages():
    """Check if all required packages are installed"""
    required_packages = [
        'celery',
        'redis',
        'flask',
        'sqlalchemy',
        'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package}")
    
    if missing_packages:
        print(f"\n📦 Install missing packages:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    return True

def setup_email_instructions():
    """Provide instructions for setting up email"""
    print("\n📧 Email Setup Instructions")
    print("=" * 30)
    print("For Gmail:")
    print("1. Enable 2-factor authentication on your Google account")
    print("2. Generate an App Password:")
    print("   - Go to Google Account settings")
    print("   - Security > 2-Step Verification > App passwords")
    print("   - Generate password for 'Mail'")
    print("3. Use the generated app password (not your regular password)")
    print("\nFor other email providers:")
    print("- Update MAIL_SERVER and MAIL_PORT in .env accordingly")
    print("- Ensure SMTP is enabled for your email account")

def setup_google_chat_instructions():
    """Provide instructions for setting up Google Chat webhook"""
    print("\n💬 Google Chat Webhook Setup (Optional)")
    print("=" * 45)
    print("1. Go to Google Chat in your browser")
    print("2. Open the space where you want notifications")
    print("3. Click the space name > Apps & integrations")
    print("4. Click 'Add webhooks'")
    print("5. Name your webhook and copy the URL")
    print("6. Add the URL to your .env file as GOOGLE_CHAT_WEBHOOK_URL")

if __name__ == "__main__":
    print("🔧 Celery Tasks Setup Assistant")
    print("=" * 35)
    
    print("\n1️⃣ Checking required packages...")
    packages_ok = check_required_packages()
    
    print("\n2️⃣ Checking Redis connection...")
    redis_ok = check_redis_connection()
    
    print("\n3️⃣ Setting up environment file...")
    env_ok = create_env_file()
    
    print("\n📋 Setup Summary:")
    print(f"  Packages: {'✅' if packages_ok else '❌'}")
    print(f"  Redis: {'✅' if redis_ok else '❌'}")
    print(f"  Environment: {'✅' if env_ok else '❌'}")
    
    if packages_ok and redis_ok and env_ok:
        print("\n🎉 Setup completed!")
        print("\nNext steps:")
        print("1. Edit the .env file with your email credentials")
        print("2. Run: python test_daily_reminders.py")
        print("3. Run: python test_monthly_reports.py")
        
        setup_email_instructions()
        setup_google_chat_instructions()
    else:
        print("\n❌ Setup incomplete - please fix the issues above")
        
        if not packages_ok:
            print("\n🔧 Fix packages first, then run this script again")
        elif not redis_ok:
            print("\n🔧 Start Redis server first:")
            print("   - Windows: Download and install Redis")
            print("   - Linux/Mac: sudo service redis-server start")
            print("   - Docker: docker run -d -p 6379:6379 redis")
