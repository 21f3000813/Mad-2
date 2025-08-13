#!/usr/bin/env python3
"""
Test script for Daily Reminders functionality
This script will manually trigger the daily reminders task for testing
"""

import os
import sys
from datetime import datetime, timedelta

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from models.db import db
from models.user import User
from models.reservation import Reservation
from models.lot import ParkingLot
from models.spot import ParkingSpot
from celery_tasks.reminders import send_daily_reminders

def setup_test_environment():
    """Setup Flask app context for testing"""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///parking_app.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # Create all tables including updated User model
        db.create_all()
    
    return app

def test_daily_reminders():
    """Test the daily reminders functionality"""
    print("🧪 Testing Daily Reminders Functionality")
    print("=" * 50)
    
    app = setup_test_environment()
    
    with app.app_context():
        # Check current users
        total_users = User.query.filter_by(role='user', is_active=True).count()
        print(f"📊 Total active users: {total_users}")
        
        # Find inactive users (no reservations in last 7 days)
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        inactive_users = db.session.query(User).filter(
            User.role == 'user',
            User.is_active == True,
            ~User.id.in_(
                db.session.query(Reservation.user_id).filter(
                    Reservation.created_at >= seven_days_ago
                )
            )
        ).all()
        
        print(f"📧 Users eligible for reminders: {len(inactive_users)}")
        
        if inactive_users:
            print("\n👥 Users who will receive reminders:")
            for user in inactive_users[:5]:  # Show first 5
                last_reservation = Reservation.query.filter_by(user_id=user.id).order_by(
                    Reservation.created_at.desc()
                ).first()
                
                last_activity = "Never" if not last_reservation else last_reservation.created_at.strftime('%Y-%m-%d')
                print(f"  • {user.full_name} ({user.email}) - Last activity: {last_activity}")
        
        print("\n🚀 Triggering daily reminders task...")
        
        # Call the task directly (synchronously for testing)
        try:
            result = send_daily_reminders()
            print(f"✅ Task completed: {result}")
        except Exception as e:
            print(f"❌ Task failed: {str(e)}")
            import traceback
            traceback.print_exc()

def check_email_configuration():
    """Check if email configuration is properly set"""
    print("\n📧 Checking Email Configuration")
    print("-" * 30)
    
    required_vars = ['MAIL_SERVER', 'MAIL_PORT', 'MAIL_USERNAME', 'MAIL_PASSWORD']
    missing_vars = []
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            if var == 'MAIL_PASSWORD':
                print(f"✅ {var}: {'*' * len(value)}")
            else:
                print(f"✅ {var}: {value}")
        else:
            missing_vars.append(var)
            print(f"❌ {var}: Not set")
    
    if missing_vars:
        print(f"\n⚠️  Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these in your .env file or environment")
        return False
    else:
        print("\n✅ All email configuration variables are set!")
        return True

def check_google_chat_webhook():
    """Check Google Chat webhook configuration"""
    print("\n💬 Checking Google Chat Configuration")
    print("-" * 35)
    
    webhook_url = os.getenv('GOOGLE_CHAT_WEBHOOK_URL')
    if webhook_url:
        print(f"✅ GOOGLE_CHAT_WEBHOOK_URL: {webhook_url[:50]}...")
        return True
    else:
        print("❌ GOOGLE_CHAT_WEBHOOK_URL: Not set")
        print("This is optional - reminders will still work via email")
        return False

if __name__ == "__main__":
    print("🧪 Daily Reminders Test Suite")
    print("="*50)
    
    # Check configurations first
    email_configured = check_email_configuration()
    chat_configured = check_google_chat_webhook()
    
    if not email_configured:
        print("\n❌ Cannot test reminders without email configuration")
        print("\nTo configure email, add these to your .env file:")
        print("MAIL_SERVER=smtp.gmail.com")
        print("MAIL_PORT=587")
        print("MAIL_USERNAME=your-email@gmail.com")
        print("MAIL_PASSWORD=your-app-password")
        sys.exit(1)
    
    # Run the test
    test_daily_reminders()
    
    print("\n🎉 Test completed!")
    print("\nNext steps:")
    print("1. Check your email for reminder messages")
    print("2. Check Google Chat if webhook is configured")
    print("3. Monitor the logs for any errors")
