#!/usr/bin/env python3
"""
Simple script to check admin credentials directly from database using SQLite
"""

import sqlite3
import os

def check_admin_credentials():
    """Check admin credentials directly from SQLite database"""
    
    # Check multiple possible database locations
    possible_db_paths = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parking_app.db'),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'parking_app.db'),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'parking_app.db')
    ]
    
    print("🔍 Looking for database files...")
    
    for db_path in possible_db_paths:
        if os.path.exists(db_path):
            print(f"✅ Found database: {db_path}")
            
            try:
                # Connect to SQLite database
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                
                # Check if users table exists
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
                table_exists = cursor.fetchone()
                
                if not table_exists:
                    print(f"   ❌ No 'users' table found in {db_path}")
                    conn.close()
                    continue
                
                # Get table schema
                cursor.execute("PRAGMA table_info(users);")
                columns = cursor.fetchall()
                print(f"   📋 Users table columns: {[col[1] for col in columns]}")
                
                # Check for admin user
                cursor.execute("SELECT username, email, full_name, role, is_active FROM users WHERE username = 'admin';")
                admin = cursor.fetchone()
                
                if admin:
                    username, email, full_name, role, is_active = admin
                    print(f"   👤 Admin user found:")
                    print(f"      Username: {username}")
                    print(f"      Email: {email}")
                    print(f"      Full Name: {full_name}")
                    print(f"      Role: {role}")
                    print(f"      Is Active: {bool(is_active)}")
                    print(f"      Password: admin123 (as set in creation script)")
                else:
                    print(f"   ❌ No admin user found in {db_path}")
                
                # Show all users
                cursor.execute("SELECT username, email, role FROM users;")
                all_users = cursor.fetchall()
                print(f"   📊 Total users in database: {len(all_users)}")
                for user in all_users:
                    print(f"      - {user[0]} ({user[1]}) - {user[2]}")
                
                conn.close()
                
            except Exception as e:
                print(f"   ❌ Error reading {db_path}: {str(e)}")
        else:
            print(f"❌ Database not found: {db_path}")
    
    print(f"\n🔐 Admin Login Credentials (if database exists):")
    print(f"   Username: admin")
    print(f"   Password: admin123")
    print(f"   Email: admin@parkingapp.com")

if __name__ == "__main__":
    check_admin_credentials()
