# 🧪 Testing Guide: Daily Reminders & Monthly Reports

This guide will help you test the **Daily Reminders** and **Monthly Reports** backend jobs functionality.

## 📋 Prerequisites

### 1. Required Services
- ✅ **Redis Server** (for Celery broker)
- ✅ **Email Account** (Gmail recommended)
- ✅ **Python packages** (see requirements)

### 2. Environment Setup
Make sure you have these environment variables configured:

```bash
# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Optional: Google Chat Webhook
GOOGLE_CHAT_WEBHOOK_URL=https://chat.googleapis.com/v1/spaces/.../messages?key=...

# Celery & Database
CELERY_BROKER_URL=redis://localhost:6379/0
DATABASE_URL=sqlite:///parking_app.db
```

## 🚀 Quick Setup

### Step 1: Run Setup Assistant
```bash
cd Backend
python setup_testing.py
```
This will:
- Check required packages
- Verify Redis connection  
- Create .env template
- Provide setup instructions

### Step 2: Configure Email
Edit the `.env` file with your actual email credentials:

**For Gmail:**
1. Enable 2-factor authentication
2. Generate App Password (not regular password)
3. Use app password in MAIL_PASSWORD

## 🧪 Testing Daily Reminders

### What It Tests
- ✅ Identifies inactive users (no reservations in 7 days)
- ✅ Sends personalized email reminders
- ✅ Includes available parking lots
- ✅ Notifies about new lots created by admin
- ✅ Multi-channel support (Email + Google Chat + SMS)

### Run the Test
```bash
cd Backend
python test_daily_reminders.py
```

### Expected Output
```
🧪 Daily Reminders Test Suite
==================================================
📧 Checking Email Configuration
✅ MAIL_SERVER: smtp.gmail.com
✅ MAIL_PORT: 587
✅ MAIL_USERNAME: your-email@gmail.com
✅ MAIL_PASSWORD: **************

📊 Total active users: 5
📧 Users eligible for reminders: 3

👥 Users who will receive reminders:
  • John Doe (john@example.com) - Last activity: 2025-07-20
  • Jane Smith (jane@example.com) - Last activity: Never

🚀 Triggering daily reminders task...
✅ Task completed: Daily reminders sent to 3 users. New lots notifications sent for 1 lots.
```

### What to Check
1. **Email inbox** - Check for reminder emails
2. **Email format** - Professional HTML layout with parking lot info
3. **Google Chat** - If webhook configured, check for notifications
4. **Console logs** - No error messages

## 📊 Testing Monthly Reports

### What It Tests
- ✅ Generates comprehensive monthly activity reports
- ✅ Includes parking statistics and analytics
- ✅ Shows most used lots and peak hours
- ✅ Sends rich HTML emails
- ✅ Handles both active and inactive users

### Run the Test
```bash
cd Backend
python test_monthly_reports.py
```

### Expected Output
```
🧪 Monthly Reports Test Suite
==================================================
📊 Analyzing User Activity for Last Month
📅 Report period: July 2025
📅 Date range: 2025-07-01 to 2025-07-31

👥 Total active users: 5

📋 User Activity Analysis:
✅ John Doe (john@example.com)
   📊 3 reservations, 2 completed
   💰 Spent: ₹150.00
✅ Jane Smith (jane@example.com)
   📊 1 reservations, 1 completed  
   💰 Spent: ₹50.00
❌ Bob Wilson (bob@example.com) - No activity

📈 Summary:
  • Users with activity: 2
  • Users without activity: 3
  • Total reservations: 4

🚀 Triggering monthly reports task...
✅ Task completed: Monthly reports sent to 5 users for July 2025
```

### What to Check
1. **Email inbox** - Check for monthly report emails
2. **Report content** - Detailed statistics, charts, insights
3. **HTML formatting** - Professional layout with colors and styling
4. **Different report types** - Active users vs. inactive users get different reports

## 📧 Sample Email Content

### Daily Reminder Email
```
Subject: 🚗 Available Parking Spots - Book Now!

Hi John Doe,

We noticed you haven't booked a parking spot recently. 
Here are some available parking options for you:

📍 Downtown Plaza - Bandra
   Available spots: 5
   Price: ₹25/hour

📍 Mall Parking - Andheri  
   Available spots: 3
   Price: ₹30/hour

[Book Now Button]
```

### Monthly Report Email
```
Subject: 📊 Your Parking Report for July 2025

Hi John Doe,

Here's your parking activity summary for July 2025:

📊 SUMMARY CARDS:
- Total Reservations: 5
- Completed: 4  
- Total Spent: ₹200.00
- Total Hours: 8.5h

🔍 KEY INSIGHTS:
- Completion Rate: 80% of your reservations were completed
- Average Cost per Hour: ₹23.53
- Most Used Lot: Downtown Plaza (3 times)
- Peak Usage Time: 14:00

📋 RECENT RESERVATIONS TABLE
[Detailed reservation history]
```

## 🔧 Troubleshooting

### Common Issues

#### 1. "Email credentials not configured"
**Solution:** Edit `.env` file with correct email settings

#### 2. "Redis connection failed"  
**Solution:** Start Redis server
```bash
# Linux/Mac
sudo service redis-server start

# Windows
redis-server.exe

# Docker  
docker run -d -p 6379:6379 redis
```

#### 3. "No users eligible for reminders"
**Solution:** 
- Create test users in the app
- Make sure users have `role='user'` and `is_active=True`
- Wait 7+ days or modify the date logic for testing

#### 4. "Task failed" with import errors
**Solution:** Check that all packages are installed:
```bash
pip install celery redis flask sqlalchemy requests
```

#### 5. Gmail authentication fails
**Solution:**
- Use App Password, not regular password
- Enable 2-factor authentication first
- Check if "Less secure app access" is enabled (if not using App Password)

### Testing with Custom Data

To test with specific scenarios:

1. **Create inactive users:**
```sql
INSERT INTO user (username, email, full_name, role, is_active) 
VALUES ('testuser', 'test@example.com', 'Test User', 'user', 1);
```

2. **Create old reservations:**
```sql
INSERT INTO reservation (user_id, created_at, status) 
VALUES (1, '2025-07-15', 'completed');
```

3. **Modify time logic for testing:**
Edit the date calculations in the test scripts to use different time ranges.

## 🎯 Success Criteria

### Daily Reminders ✅
- [ ] Email sent to inactive users
- [ ] Google Chat notifications (if configured)
- [ ] Professional HTML formatting
- [ ] Includes available parking lots
- [ ] No error messages in logs

### Monthly Reports ✅  
- [ ] HTML reports sent to all users
- [ ] Different content for active vs inactive users
- [ ] Detailed statistics and insights
- [ ] Professional email formatting
- [ ] Task completes without errors

## 🔄 Automated Testing

For continuous testing, you can also:

1. **Start Celery Beat** (for scheduled execution):
```bash
celery -A celery_tasks beat --loglevel=info
```

2. **Start Celery Worker** (to process tasks):
```bash  
celery -A celery_tasks worker --loglevel=info
```

3. **Monitor task execution** in the Celery logs

This will run the tasks automatically according to their schedules (daily for reminders, monthly for reports).
