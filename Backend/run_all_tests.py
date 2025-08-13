#!/usr/bin/env python3
"""
Comprehensive test runner for all Celery tasks
Run this to test both Daily Reminders and Monthly Reports
"""

import os
import sys
import subprocess
from datetime import datetime

def run_test_script(script_name, description):
    """Run a test script and capture results"""
    print(f"\n🚀 Running {description}")
    print("=" * 50)
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, 
                              text=True, 
                              cwd=os.path.dirname(__file__))
        
        print(result.stdout)
        
        if result.stderr:
            print("⚠️  Stderr output:")
            print(result.stderr)
        
        return result.returncode == 0
    
    except Exception as e:
        print(f"❌ Failed to run {script_name}: {e}")
        return False

def check_prerequisites():
    """Check if all prerequisites are met"""
    print("🔧 Checking Prerequisites")
    print("=" * 25)
    
    # Check if test scripts exist
    required_scripts = [
        'setup_testing.py',
        'test_daily_reminders.py', 
        'test_monthly_reports.py'
    ]
    
    missing_scripts = []
    for script in required_scripts:
        if os.path.exists(script):
            print(f"✅ {script}")
        else:
            print(f"❌ {script}")
            missing_scripts.append(script)
    
    if missing_scripts:
        print(f"\n❌ Missing test scripts: {missing_scripts}")
        return False
    
    # Check .env file
    if os.path.exists('.env'):
        print("✅ .env file exists")
    else:
        print("⚠️  .env file not found - will be created by setup")
    
    return True

def main():
    """Main test runner"""
    print("🧪 Celery Tasks Test Suite")
    print("=" * 30)
    print(f"📅 Test run: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if not check_prerequisites():
        print("\n❌ Prerequisites not met. Please check the missing files.")
        return
    
    # Results tracking
    results = {}
    
    # 1. Run setup
    print("\n1️⃣ Running Setup Assistant...")
    results['setup'] = run_test_script('setup_testing.py', 'Setup Assistant')
    
    # 2. Test Daily Reminders  
    print("\n2️⃣ Testing Daily Reminders...")
    results['daily_reminders'] = run_test_script('test_daily_reminders.py', 'Daily Reminders Test')
    
    # 3. Test Monthly Reports
    print("\n3️⃣ Testing Monthly Reports...")
    results['monthly_reports'] = run_test_script('test_monthly_reports.py', 'Monthly Reports Test')
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST RESULTS SUMMARY")
    print("="*60)
    
    for test_name, success in results.items():
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 All tests completed successfully!")
        print("\n📧 Next Steps:")
        print("1. Check your email inbox for test messages")
        print("2. Verify email formatting and content")
        print("3. If using Google Chat, check for notifications")
        print("4. Review the logs for any warnings")
        
        print("\n🔄 To run tasks automatically:")
        print("1. Start Celery worker: celery -A celery_tasks worker --loglevel=info")
        print("2. Start Celery beat: celery -A celery_tasks beat --loglevel=info")
    else:
        print(f"\n❌ {total_tests - passed_tests} test(s) failed")
        print("Please check the error messages above and fix the issues.")
        print("\n🛠️  Common fixes:")
        print("- Configure email credentials in .env file")  
        print("- Start Redis server")
        print("- Install missing Python packages")
        print("- Create test users in the database")

if __name__ == "__main__":
    main()
