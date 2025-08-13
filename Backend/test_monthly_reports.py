#!/usr/bin/env python3
"""
Test script for Monthly Reports functionality
This script will manually trigger the monthly reports task for testing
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
from celery_tasks.reports import send_monthly_reports

def setup_test_environment():
    """Setup Flask app context for testing"""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///parking_app.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    return app

def analyze_user_activity():
    """Analyze user activity for the last month"""
    print("📊 Analyzing User Activity for Last Month")
    print("=" * 45)
    
    app = setup_test_environment()
    
    with app.app_context():
        # Calculate date range for last month
        today = datetime.utcnow()
        first_day_this_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_day_last_month = first_day_this_month - timedelta(days=1)
        first_day_last_month = last_day_last_month.replace(day=1)
        
        month_name = last_day_last_month.strftime("%B %Y")
        print(f"📅 Report period: {month_name}")
        print(f"📅 Date range: {first_day_last_month.strftime('%Y-%m-%d')} to {last_day_last_month.strftime('%Y-%m-%d')}")
        
        # Get all active users
        users = User.query.filter_by(role='user', is_active=True).all()
        print(f"👥 Total active users: {len(users)}")
        
        users_with_activity = 0
        users_without_activity = 0
        total_reservations = 0
        
        print(f"\n📋 User Activity Analysis:")
        print("-" * 30)
        
        for user in users[:10]:  # Show first 10 users for analysis
            # Get user's reservations for last month
            user_reservations = Reservation.query.filter(
                Reservation.user_id == user.id,
                Reservation.created_at >= first_day_last_month,
                Reservation.created_at <= last_day_last_month
            ).all()
            
            if user_reservations:
                users_with_activity += 1
                total_reservations += len(user_reservations)
                
                # Calculate user stats
                completed = len([r for r in user_reservations if r.status == 'completed'])
                total_spent = sum([r.parking_cost for r in user_reservations if r.parking_cost])
                
                print(f"✅ {user.full_name} ({user.email})")
                print(f"   📊 {len(user_reservations)} reservations, {completed} completed")
                print(f"   💰 Spent: ₹{total_spent:.2f}")
            else:
                users_without_activity += 1
                print(f"❌ {user.full_name} ({user.email}) - No activity")
        
        if len(users) > 10:
            print(f"... and {len(users) - 10} more users")
        
        print(f"\n📈 Summary:")
        print(f"  • Users with activity: {users_with_activity}")
        print(f"  • Users without activity: {users_without_activity}")
        print(f"  • Total reservations: {total_reservations}")
        
        return users_with_activity > 0 or users_without_activity > 0

def test_monthly_reports():
    """Test the monthly reports functionality"""
    print("\n🧪 Testing Monthly Reports Functionality")
    print("=" * 50)
    
    print("🚀 Triggering monthly reports task...")
    
    # Call the task directly (synchronously for testing)
    try:
        result = send_monthly_reports()
        print(f"✅ Task completed: {result}")
        return True
    except Exception as e:
        print(f"❌ Task failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def check_email_configuration():
    """Check if email configuration is properly set"""
    print("📧 Checking Email Configuration")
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

def create_sample_data():
    """Create some sample reservation data for testing if none exists"""
    print("\n🔧 Checking if sample data is needed...")
    
    app = setup_test_environment()
    
    with app.app_context():
        recent_reservations = Reservation.query.filter(
            Reservation.created_at >= datetime.utcnow() - timedelta(days=60)
        ).count()
        
        if recent_reservations == 0:
            print("⚠️  No recent reservations found!")
            print("💡 For better testing, consider:")
            print("   1. Creating some test reservations through the app")
            print("   2. Manually adding reservations to the database")
            print("   3. Running the app and making some bookings")
            return False
        else:
            print(f"✅ Found {recent_reservations} recent reservations")
            return True

if __name__ == "__main__":
    print("🧪 Monthly Reports Test Suite")
    print("="*50)
    
    # Check configurations first
    email_configured = check_email_configuration()
    
    if not email_configured:
        print("\n❌ Cannot test reports without email configuration")
        print("\nTo configure email, add these to your .env file:")
        print("MAIL_SERVER=smtp.gmail.com")
        print("MAIL_PORT=587")
        print("MAIL_USERNAME=your-email@gmail.com")
        print("MAIL_PASSWORD=your-app-password")
        sys.exit(1)
    
    # Check for sample data
    has_data = create_sample_data()
    
    # Analyze current data
    has_users = analyze_user_activity()
    
    if not has_users:
        print("\n⚠️  No users found in database!")
        print("Please create some test users first.")
        sys.exit(1)
    
    # Run the test
    success = test_monthly_reports()
    
    if success:
        print("\n🎉 Test completed successfully!")
        print("\nNext steps:")
        print("1. Check your email for monthly report messages")
        print("2. Verify both 'activity' and 'no-activity' report formats")
        print("3. Check that HTML formatting is correct")
        print("4. Monitor the logs for any errors")
    else:
        print("\n❌ Test failed - check the error messages above")
