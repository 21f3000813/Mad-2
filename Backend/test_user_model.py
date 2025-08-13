#!/usr/bin/env python3
"""
Simple test to verify User model with reminder preferences
"""

import os
import sys

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from models.db import db
from models.user import User
from models.reservation import Reservation
from models.lot import ParkingLot
from models.spot import ParkingSpot

def test_user_model():
    """Test User model with reminder preferences"""
    print("🧪 Testing User Model with Reminder Preferences")
    print("=" * 50)
    
    # Setup Flask app with test database
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_user_model.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # Drop and recreate all tables
        db.drop_all()
        db.create_all()
        
        print("📝 Creating test user with reminder preferences...")
        
        # Create test user
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            full_name='Test User',
            phone='+1234567890',
            role='user',
            is_active=True,
            reminder_enabled=True,
            reminder_email=True,
            reminder_sms=False,
            reminder_chat=False,
            reminder_time='18:00'
        )
        
        db.session.add(user)
        db.session.commit()
        
        print("✅ User created successfully!")
        
        # Query the user back
        retrieved_user = User.query.filter_by(username='testuser').first()
        if retrieved_user:
            print(f"✅ User retrieved: {retrieved_user.full_name}")
            print(f"📋 User data: {retrieved_user.to_dict()}")
            
            # Test reminder preferences
            prefs = retrieved_user.to_dict()['reminder_preferences']
            print(f"🔔 Reminder preferences:")
            print(f"   Enabled: {prefs['enabled']}")
            print(f"   Time: {prefs['time']}")
            print(f"   Email: {prefs['email']}")
            print(f"   SMS: {prefs['sms']}")
            print(f"   Chat: {prefs['chat']}")
            
            print(f"\n🎉 User model test completed successfully!")
            return True
        else:
            print("❌ Failed to retrieve user")
            return False
        
    return False

if __name__ == "__main__":
    try:
        success = test_user_model()
        print(f"\n{'✅ TEST PASSED' if success else '❌ TEST FAILED'}")
        
        # Clean up
        try:
            os.remove('test_user_model.db')
            print("🧹 Test database cleaned up")
        except:
            pass
            
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
