#!/usr/bin/env python3
"""
Database migration script to add reminder preference columns to User table
"""

import os
import sys
from flask import Flask
from models.db import db
from models.user import User
from sqlalchemy import text

def setup_app():
    """Setup Flask app and database"""
    app = Flask(__name__)
    
    # Database configuration - use same path as Flask app
    # Flask creates instance folder by default
    instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
    os.makedirs(instance_dir, exist_ok=True)
    database_path = os.path.join(instance_dir, 'parking_app.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    return app

def create_tables_if_not_exist():
    """Create all database tables if they don't exist"""
    print("🔄 Creating database tables if they don't exist...")
    
    try:
        # Import all models to ensure they're registered
        from models.user import User
        from models.lot import ParkingLot
        from models.spot import ParkingSpot
        from models.reservation import Reservation
        
        # Create all tables
        db.create_all()
        print("✅ Database tables created/verified successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error creating tables: {str(e)}")
        return False

def add_reminder_columns():
    """Add reminder preference columns to users table"""
    print("🔄 Adding reminder preference columns to users table...")
    
    # List of columns to add
    columns_to_add = [
        "ALTER TABLE users ADD COLUMN reminder_enabled BOOLEAN DEFAULT 1",
        "ALTER TABLE users ADD COLUMN reminder_time VARCHAR(5) DEFAULT '18:00'",  
        "ALTER TABLE users ADD COLUMN reminder_email BOOLEAN DEFAULT 1",
        "ALTER TABLE users ADD COLUMN reminder_sms BOOLEAN DEFAULT 0",
        "ALTER TABLE users ADD COLUMN reminder_chat BOOLEAN DEFAULT 0",
        "ALTER TABLE users ADD COLUMN last_reminder_sent DATETIME"
    ]
    
    for sql_command in columns_to_add:
        try:
            db.session.execute(text(sql_command))
            print(f"✅ Successfully executed: {sql_command}")
        except Exception as e:
            # Column might already exist
            if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                print(f"⚠️  Column already exists: {sql_command}")
            else:
                print(f"❌ Error executing {sql_command}: {str(e)}")
                raise e
    
    # Commit the changes
    db.session.commit()
    print("✅ All reminder columns added successfully!")

def verify_columns():
    """Verify that all columns have been added"""
    print("\n🔍 Verifying columns were added...")
    
    try:
        # Get table info to check if columns exist
        result = db.session.execute(text("PRAGMA table_info(users)"))
        columns = [row[1] for row in result.fetchall()]  # row[1] contains column name
        
        print(f"📋 Current columns in users table: {columns}")
        
        expected_columns = [
            'reminder_enabled', 'reminder_time', 'reminder_email', 
            'reminder_sms', 'reminder_chat', 'last_reminder_sent'
        ]
        
        missing_columns = [col for col in expected_columns if col not in columns]
        
        if missing_columns:
            print(f"❌ Missing columns: {missing_columns}")
            return False
        else:
            print("✅ All reminder columns are present!")
            return True
            
    except Exception as e:
        print(f"❌ Error verifying columns: {str(e)}")
        return False

def update_existing_users():
    """Update existing users with default reminder preferences"""
    print("\n🔄 Updating existing users with default reminder preferences...")
    
    try:
        # Update all existing users with default preferences
        update_sql = text("""
            UPDATE users 
            SET 
                reminder_enabled = 1,
                reminder_time = '18:00',
                reminder_email = 1,
                reminder_sms = 0,
                reminder_chat = 0
            WHERE 
                reminder_enabled IS NULL 
                OR reminder_time IS NULL 
                OR reminder_email IS NULL
        """)
        
        result = db.session.execute(update_sql)
        db.session.commit()
        
        print(f"✅ Updated {result.rowcount} users with default reminder preferences")
        
        # Show some sample users
        users = db.session.execute(text("""
            SELECT username, email, reminder_enabled, reminder_time, reminder_email, reminder_sms, reminder_chat 
            FROM users 
            WHERE role = 'user' 
            LIMIT 5
        """)).fetchall()
        
        print("\n📋 Sample users with reminder preferences:")
        for user in users:
            print(f"  {user[0]} ({user[1]}): enabled={user[2]}, time={user[3]}, email={user[4]}, sms={user[5]}, chat={user[6]}")
            
    except Exception as e:
        print(f"❌ Error updating users: {str(e)}")
        db.session.rollback()
        raise e

def main():
    """Main migration function"""
    print("🚀 Starting User Reminder Preferences Migration")
    print("=" * 60)
    
    app = setup_app()
    
    with app.app_context():
        try:
            # First create tables if they don't exist
            if not create_tables_if_not_exist():
                print("\n❌ Failed to create database tables")
                return False
            
            # Add the columns
            add_reminder_columns()
            
            # Verify columns were added
            if verify_columns():
                # Update existing users
                update_existing_users()
                print("\n🎉 Migration completed successfully!")
                print("\nUsers can now:")
                print("  • Enable/disable daily reminders")
                print("  • Set preferred reminder time")
                print("  • Choose notification channels (email, SMS, chat)")
                print("  • Track when they last received reminders")
            else:
                print("\n❌ Migration failed during verification")
                return False
                
        except Exception as e:
            print(f"\n💥 Migration failed: {str(e)}")
            return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
