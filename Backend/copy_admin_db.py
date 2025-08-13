#!/usr/bin/env python3
"""
Copy admin user from main database to instance database
"""

import sqlite3
import os
import shutil

def copy_admin_to_instance():
    """Copy the working database with admin to the instance location"""
    
    source_db = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parking_app.db')
    target_db = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'parking_app.db')
    
    print("🔄 Copying admin database to instance location...")
    print(f"Source: {source_db}")
    print(f"Target: {target_db}")
    
    if os.path.exists(source_db):
        # Create instance directory if it doesn't exist
        os.makedirs(os.path.dirname(target_db), exist_ok=True)
        
        # Copy the database file
        shutil.copy2(source_db, target_db)
        print("✅ Database copied successfully!")
        
        # Verify the copy worked
        try:
            conn = sqlite3.connect(target_db)
            cursor = conn.cursor()
            
            cursor.execute("SELECT username, email, full_name, role FROM users WHERE username = 'admin';")
            admin = cursor.fetchone()
            
            if admin:
                username, email, full_name, role = admin
                print(f"✅ Admin user verified in instance database:")
                print(f"   Username: {username}")
                print(f"   Email: {email}")
                print(f"   Full Name: {full_name}")
                print(f"   Role: {role}")
                print(f"   Password: admin123")
            else:
                print("❌ Admin user not found in copied database")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Error verifying copied database: {str(e)}")
    else:
        print(f"❌ Source database not found: {source_db}")

if __name__ == "__main__":
    copy_admin_to_instance()
