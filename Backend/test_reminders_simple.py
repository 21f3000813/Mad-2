#!/usr/bin/env python3
"""
Simple test for Daily Reminders functionality that creates its own database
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

def test_daily_reminders_simple():
    """Simple test for daily reminders"""
    print("🧪 Testing Daily Reminders - Simple Version")
    print("=" * 50)
    
    # Setup Flask app with test database
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_reminders.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # Drop and recreate all tables
        db.drop_all()
        db.create_all()
        
        # Create test data
        print("📝 Creating test data...")
        
        # Create test users with reminder preferences
        test_users = [
            {
                'username': 'testuser1',
                'email': 'user1@test.com',
                'password_hash': 'hashed_password',
                'full_name': 'Test User 1',
                'phone': '+1234567890',
                'role': 'user',
                'is_active': True,
                'reminder_enabled': True,
                'reminder_email': True,
                'reminder_sms': False,
                'reminder_chat': False,
                'reminder_time': '18:00'
            },
            {
                'username': 'testuser2',
                'email': 'user2@test.com',
                'password_hash': 'hashed_password',
                'full_name': 'Test User 2',
                'phone': '+1234567891',
                'role': 'user',
                'is_active': True,
                'reminder_enabled': False,  # Disabled reminders
                'reminder_email': True,
                'reminder_sms': True,
                'reminder_chat': False,
                'reminder_time': '19:00'
            }
        ]
        
        for user_data in test_users:
            user = User(**user_data)
            db.session.add(user)
        
        # Create test parking lots
        test_lot = ParkingLot(
            name="Test Parking Lot",
            prime_location_name="Test Location",
            address="123 Test Street, Test City, Test State",
            pin_code="12345",
            number_of_spots=20,
            price_per_hour=10.0,
            latitude=40.7128,
            longitude=-74.0060,
            is_active=True
        )
        db.session.add(test_lot)
        db.session.commit()
        
        # Create parking spots
        for i in range(1, 21):
            spot = ParkingSpot(
                lot_id=test_lot.id,
                spot_number=f"A{i:02d}",
                status='A',  # Available
                floor_level=1
            )
            db.session.add(spot)
        
        db.session.commit()
        
        print(f"✅ Created {len(test_users)} test users")
        print(f"✅ Created 1 test parking lot with 20 spots")
        
        # Test the daily reminders function
        print("\n🔄 Testing daily reminders functionality...")
        try:
            result = send_daily_reminders()
            print(f"✅ Daily reminders result: {result}")
            
            # Check user statistics
            total_users = User.query.filter_by(role='user', is_active=True).count()
            enabled_users = User.query.filter_by(
                role='user', 
                is_active=True, 
                reminder_enabled=True
            ).count()
            
            print(f"📊 Statistics:")
            print(f"   Total active users: {total_users}")
            print(f"   Users with reminders enabled: {enabled_users}")
            print(f"   Available parking lots: {ParkingLot.query.filter_by(is_active=True).count()}")
            
            # Show user reminder preferences
            print(f"\n👥 User Reminder Preferences:")
            users = User.query.filter_by(role='user').all()
            for user in users:
                prefs = user.to_dict()['reminder_preferences']
                print(f"   {user.full_name} ({user.email}):")
                print(f"     Enabled: {prefs['enabled']}")
                print(f"     Time: {prefs['time']}")
                print(f"     Channels: Email={prefs['email']}, SMS={prefs['sms']}, Chat={prefs['chat']}")
            
            print(f"\n🎉 Daily Reminders test completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Error during daily reminders test: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        
        finally:
            # Clean up test database
            print(f"\n🧹 Cleaning up test database...")
            try:
                os.remove('test_reminders.db')
                print("✅ Test database removed")
            except:
                pass

if __name__ == "__main__":
    success = test_daily_reminders_simple()
    print(f"\n{'✅ TEST PASSED' if success else '❌ TEST FAILED'}")
    sys.exit(0 if success else 1)
