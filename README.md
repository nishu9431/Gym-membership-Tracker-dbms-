# 🏋️ GymPro – Gym Membership Management System
## BMSIT&M | DBMS Mini Project | 4th Semester | 2024–25

### Tech Stack (Classic LAMP-lite from Tech Stack Reference sheet)
- **Frontend**: HTML5 + Bootstrap 5 + Bootstrap Icons
- **Backend**: Flask (Python)
- **Database**: SQLite (MySQL-compatible SQL schema)

---

## 🚀 How to Run

### Step 1: Install Python (if not installed)
Download from https://python.org (Python 3.8+)

### Step 2: Install dependencies
```bash
pip install flask
```
(Or: `pip install -r requirements.txt`)

### Step 3: Run the app
```bash
python app.py
```

### Step 4: Open in browser
Go to: **http://localhost:5000**

---

## 📂 Project Structure
```
gym_management/
├── app.py                  ← Main Flask application (routes + DB logic)
├── gym.db                  ← SQLite database (auto-created on first run)
├── requirements.txt
├── README.md
└── templates/
    ├── base.html           ← Sidebar layout, navigation
    ├── dashboard.html      ← Stats overview
    ├── members.html        ← Member list
    ├── member_form.html    ← Add/Edit member
    ├── trainers.html       ← Trainer cards
    ├── trainer_form.html   ← Add/Edit trainer
    ├── plans.html          ← Subscription plans
    ├── plan_form.html      ← Add plan
    ├── classes.html        ← Fitness classes
    ├── class_form.html     ← Add class
    ├── payments.html       ← Payment records
    ├── payment_form.html   ← Record payment (trigger demo)
    ├── enrollments.html    ← Class enrollments
    ├── enrollment_form.html← Enroll member
    └── queries.html        ← 5 SQL queries + Trigger display
```

---

## 🗄️ Database Schema
| Table       | Records     | Description                         |
|-------------|-------------|-------------------------------------|
| Trainer     | 5 trainers  | Staff info, salary, specialty       |
| Plan        | 4 plans     | Monthly/Quarterly/Half-Yearly/Annual|
| Member      | 10 members  | Personal details, plan, trainer     |
| Payment     | 12 payments | Revenue tracking                    |
| Class       | 5 classes   | Schedule, capacity, location        |
| Enrollment  | 12 records  | Member-Class M:N junction table     |

---

## ⚡ Trigger Demo
Go to **Payments → Record Payment**, select an **Expired** member,
set status to **Completed** — the trigger will auto-activate them!

## 📊 SQL Queries (Analytics page)
1. Active Members with Plan & Trainer (3-table INNER JOIN)
2. Revenue by Plan (GROUP BY + SUM/AVG/MAX)
3. Top 3 Trainers (Subquery + LIMIT)
4. Premium Members above average price (Correlated Subquery)
5. Class Attendance Report (LEFT JOIN + HAVING)
