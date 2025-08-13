#!/usr/bin/env python3
"""
Script to create fresh database with updated User model
"""

import os
import sys
from flask import Flask
from models.db import db
from models.user import User
from models.lot import ParkingLot
from models.spot import ParkingSpot
from models.reservation import Reservation

def create_fresh_database():
    """Create a fresh database with all models"""
    print("🔄 Creating fresh database with updated models...")
    
    # Setup Flask app
    app = Flask(__name__)
    
    # Use the same configuration as the main app
    database_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parking_app.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ All tables created successfully!")
        
        # Create default admin user with reminder preferences
        admin = User(
            username='admin',
            email='admin@parkingapp.com',
            full_name='System Administrator',
            phone='+1234567890',
            role='admin',
            is_active=True,
            # Set default reminder preferences for admin
            reminder_enabled=False,  # Admin doesn't need parking reminders
            reminder_time=18,
            reminder_email=False,
            reminder_sms=False,
            reminder_chat=False
        )
        
        # Set password using the method
        admin.set_password('admin123')
        
        db.session.add(admin)
        db.session.commit()
        
        print("✅ Default admin user created")
        print(f"   Username: admin")
        print(f"   Email: admin@parkingapp.com")
        print(f"   Password: admin123")
        
        # Verify the user was created with reminder preferences
        created_admin = User.query.filter_by(username='admin').first()
        if created_admin:
            admin_data = created_admin.to_dict()
            print(f"\n📋 Admin user data:")
            print(f"   ID: {admin_data['id']}")
            print(f"   Username: {admin_data['username']}")
            print(f"   Role: {admin_data['role']}")
            print(f"   Reminder preferences: {admin_data['reminder_preferences']}")
            
        print(f"\n🎉 Fresh database created successfully!")
        print(f"Database location: {database_path}")
        
        return True

if __name__ == "__main__":
    try:
        success = create_fresh_database()
        print(f"\n{'✅ DATABASE CREATION SUCCESSFUL' if success else '❌ DATABASE CREATION FAILED'}")
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error creating database: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
