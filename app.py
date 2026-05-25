from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3, os
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = 'gym_secret_key_2024'
DB = 'gym.db'

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS Trainer (
        trainer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name       TEXT NOT NULL,
        specialty  TEXT NOT NULL,
        phone      TEXT UNIQUE NOT NULL,
        hire_date  TEXT NOT NULL,
        salary     REAL NOT NULL CHECK(salary > 0),
        email      TEXT UNIQUE
    );

    CREATE TABLE IF NOT EXISTS Plan (
        plan_id         INTEGER PRIMARY KEY AUTOINCREMENT,
        plan_name       TEXT NOT NULL UNIQUE,
        duration_months INTEGER NOT NULL CHECK(duration_months IN (1,3,6,12)),
        price           REAL NOT NULL CHECK(price > 0),
        description     TEXT
    );

    CREATE TABLE IF NOT EXISTS Member (
        member_id  INTEGER PRIMARY KEY AUTOINCREMENT,
        name       TEXT NOT NULL,
        phone      TEXT UNIQUE NOT NULL,
        email      TEXT UNIQUE,
        dob        TEXT,
        gender     TEXT CHECK(gender IN ('M','F','O')),
        join_date  TEXT NOT NULL DEFAULT (DATE('now')),
        status     TEXT NOT NULL DEFAULT 'Active' CHECK(status IN ('Active','Inactive','Expired')),
        plan_id    INTEGER REFERENCES Plan(plan_id) ON DELETE SET NULL,
        trainer_id INTEGER REFERENCES Trainer(trainer_id) ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS Payment (
        payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id  INTEGER NOT NULL REFERENCES Member(member_id) ON DELETE CASCADE,
        amount     REAL NOT NULL CHECK(amount > 0),
        pay_date   TEXT NOT NULL DEFAULT (DATE('now')),
        method     TEXT NOT NULL CHECK(method IN ('Cash','Card','UPI','Net Banking')),
        status     TEXT NOT NULL DEFAULT 'Completed' CHECK(status IN ('Completed','Pending','Failed'))
    );

    CREATE TABLE IF NOT EXISTS Class (
        class_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        class_name TEXT NOT NULL,
        trainer_id INTEGER NOT NULL REFERENCES Trainer(trainer_id) ON DELETE RESTRICT,
        schedule   TEXT NOT NULL,
        capacity   INTEGER NOT NULL CHECK(capacity > 0),
        location   TEXT
    );

    CREATE TABLE IF NOT EXISTS Enrollment (
        enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id     INTEGER NOT NULL REFERENCES Member(member_id) ON DELETE CASCADE,
        class_id      INTEGER NOT NULL REFERENCES Class(class_id) ON DELETE CASCADE,
        enroll_date   TEXT NOT NULL DEFAULT (DATE('now')),
        attendance    INTEGER DEFAULT 0 CHECK(attendance >= 0),
        UNIQUE(member_id, class_id)
    );

    CREATE TRIGGER IF NOT EXISTS trg_activate_member_on_payment
    AFTER INSERT ON Payment
    FOR EACH ROW
    BEGIN
        UPDATE Member SET status = 'Active'
        WHERE member_id = NEW.member_id AND NEW.status = 'Completed' AND status != 'Active';
    END;
    """)

    # Check if data already exists
    existing = c.execute("SELECT COUNT(*) FROM Trainer").fetchone()[0]
    if existing == 0:
        c.executescript("""
        INSERT INTO Trainer(name,specialty,phone,hire_date,salary,email) VALUES
        ('Ravi Kumar','Yoga & Meditation','9876500001','2020-03-15',45000,'ravi@gym.com'),
        ('Meena Sharma','Zumba & Aerobics','9876500002','2019-07-01',52000,'meena@gym.com'),
        ('Arjun Nair','Strength & Bodybuilding','9876500003','2021-01-10',48000,'arjun@gym.com'),
        ('Priya Pillai','Cardio & HIIT','9876500004','2022-06-20',42000,'priya@gym.com'),
        ('Suresh Reddy','CrossFit','9876500005','2020-11-05',50000,'suresh@gym.com');

        INSERT INTO Plan(plan_name,duration_months,price,description) VALUES
        ('Monthly Basic',1,1500,'Access to gym floor and basic equipment'),
        ('Quarterly Plus',3,3999,'Gym floor + 1 group class/week'),
        ('Half-Yearly Pro',6,7200,'Full access + unlimited classes'),
        ('Annual Premium',12,12000,'All access + personal trainer sessions');

        INSERT INTO Member(name,phone,email,dob,gender,join_date,status,plan_id,trainer_id) VALUES
        ('Kiran Patel','9001001001','kiran@mail.com','1995-04-12','M','2024-01-05','Active',2,1),
        ('Sneha Joshi','9001001002','sneha@mail.com','1998-09-22','F','2024-02-14','Active',4,2),
        ('Rahul Verma','9001001003','rahul@mail.com','1993-07-08','M','2024-01-20','Active',3,3),
        ('Divya Menon','9001001004','divya@mail.com','2000-03-15','F','2024-03-01','Active',1,4),
        ('Amit Singh','9001001005','amit@mail.com','1990-11-30','M','2023-12-01','Expired',1,5),
        ('Pooja Rao','9001001006','pooja@mail.com','1997-05-18','F','2024-04-10','Active',4,2),
        ('Vikram Gupta','9001001007','vikram@mail.com','1992-08-25','M','2024-02-28','Inactive',2,1),
        ('Ananya Kumar','9001001008','ananya@mail.com','1999-12-05','F','2024-03-15','Active',3,3),
        ('Rohit Sharma','9001001009','rohit@mail.com','1996-06-10','M','2024-01-08','Active',4,5),
        ('Lakshmi Iyer','9001001010','lakshmi@mail.com','2001-02-28','F','2024-04-01','Active',2,4);

        INSERT INTO Payment(member_id,amount,pay_date,method,status) VALUES
        (1,3999,'2024-01-05','UPI','Completed'),
        (2,12000,'2024-02-14','Card','Completed'),
        (3,7200,'2024-01-20','Net Banking','Completed'),
        (4,1500,'2024-03-01','Cash','Completed'),
        (5,1500,'2023-12-01','UPI','Completed'),
        (6,12000,'2024-04-10','Card','Completed'),
        (7,3999,'2024-02-28','UPI','Completed'),
        (8,7200,'2024-03-15','Net Banking','Completed'),
        (9,12000,'2024-01-08','Card','Completed'),
        (10,3999,'2024-04-01','UPI','Completed'),
        (4,1500,'2024-04-01','Cash','Completed'),
        (5,1500,'2024-04-15','UPI','Pending');

        INSERT INTO Class(class_name,trainer_id,schedule,capacity,location) VALUES
        ('Morning Yoga',1,'Mon-Wed-Fri 06:00 AM',20,'Studio A'),
        ('Zumba Blast',2,'Tue-Thu-Sat 07:00 AM',25,'Main Hall'),
        ('Power Lifting',3,'Mon-Wed-Fri 05:00 PM',15,'Weight Room'),
        ('HIIT Cardio',4,'Daily 06:00 PM',20,'Studio B'),
        ('CrossFit Extreme',5,'Tue-Thu 07:00 PM',15,'CrossFit Zone');

        INSERT INTO Enrollment(member_id,class_id,enroll_date,attendance) VALUES
        (1,1,'2024-01-06',18),(1,4,'2024-01-06',14),
        (2,2,'2024-02-15',20),(3,3,'2024-01-21',22),
        (4,4,'2024-03-02',10),(5,5,'2023-12-02',8),
        (6,2,'2024-04-11',12),(7,1,'2024-03-01',16),
        (8,3,'2024-03-16',19),(9,4,'2024-01-09',25),
        (9,5,'2024-01-09',18),(10,2,'2024-04-02',11);
        """)
    conn.commit()
    conn.close()

# ─── DASHBOARD ───────────────────────────────────────────────────────────────
@app.route('/')
def dashboard():
    db = get_db()
    stats = {
        'total_members':  db.execute("SELECT COUNT(*) FROM Member").fetchone()[0],
        'active_members': db.execute("SELECT COUNT(*) FROM Member WHERE status='Active'").fetchone()[0],
        'total_revenue':  db.execute("SELECT COALESCE(SUM(amount),0) FROM Payment WHERE status='Completed'").fetchone()[0],
        'total_trainers': db.execute("SELECT COUNT(*) FROM Trainer").fetchone()[0],
        'total_classes':  db.execute("SELECT COUNT(*) FROM Class").fetchone()[0],
        'pending_payments': db.execute("SELECT COUNT(*) FROM Payment WHERE status='Pending'").fetchone()[0],
    }
    recent_members = db.execute("""
        SELECT m.name, m.status, p.plan_name, m.join_date
        FROM Member m LEFT JOIN Plan p ON m.plan_id=p.plan_id
        ORDER BY m.member_id DESC LIMIT 5
    """).fetchall()
    plan_stats = db.execute("""
        SELECT p.plan_name, COUNT(m.member_id) as cnt
        FROM Plan p LEFT JOIN Member m ON p.plan_id=m.plan_id
        GROUP BY p.plan_id
    """).fetchall()
    status_stats = db.execute("""
        SELECT status, COUNT(*) as cnt FROM Member GROUP BY status
    """).fetchall()
    db.close()
    return render_template('dashboard.html', stats=stats,
                           recent_members=recent_members,
                           plan_stats=plan_stats, status_stats=status_stats)

# ─── MEMBERS ─────────────────────────────────────────────────────────────────
@app.route('/members')
def members():
    db = get_db()
    rows = db.execute("""
        SELECT m.*, p.plan_name, t.name as trainer_name
        FROM Member m
        LEFT JOIN Plan p ON m.plan_id=p.plan_id
        LEFT JOIN Trainer t ON m.trainer_id=t.trainer_id
        ORDER BY m.member_id
    """).fetchall()
    db.close()
    return render_template('members.html', members=rows)

@app.route('/members/add', methods=['GET','POST'])
def add_member():
    db = get_db()
    plans = db.execute("SELECT * FROM Plan").fetchall()
    trainers = db.execute("SELECT * FROM Trainer").fetchall()
    if request.method == 'POST':
        try:
            db.execute("""INSERT INTO Member(name,phone,email,dob,gender,join_date,status,plan_id,trainer_id)
                VALUES(?,?,?,?,?,?,?,?,?)""",
                (request.form['name'], request.form['phone'], request.form['email'] or None,
                 request.form['dob'] or None, request.form['gender'],
                 request.form['join_date'], request.form['status'],
                 request.form['plan_id'] or None, request.form['trainer_id'] or None))
            db.commit()
            flash('Member added successfully!', 'success')
            return redirect(url_for('members'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('member_form.html', plans=plans, trainers=trainers, member=None)

@app.route('/members/edit/<int:id>', methods=['GET','POST'])
def edit_member(id):
    db = get_db()
    plans = db.execute("SELECT * FROM Plan").fetchall()
    trainers = db.execute("SELECT * FROM Trainer").fetchall()
    member = db.execute("SELECT * FROM Member WHERE member_id=?", (id,)).fetchone()
    if request.method == 'POST':
        try:
            db.execute("""UPDATE Member SET name=?,phone=?,email=?,dob=?,gender=?,
                join_date=?,status=?,plan_id=?,trainer_id=? WHERE member_id=?""",
                (request.form['name'], request.form['phone'], request.form['email'] or None,
                 request.form['dob'] or None, request.form['gender'],
                 request.form['join_date'], request.form['status'],
                 request.form['plan_id'] or None, request.form['trainer_id'] or None, id))
            db.commit()
            flash('Member updated!', 'success')
            return redirect(url_for('members'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('member_form.html', plans=plans, trainers=trainers, member=member)

@app.route('/members/delete/<int:id>', methods=['POST'])
def delete_member(id):
    db = get_db()
    db.execute("DELETE FROM Member WHERE member_id=?", (id,))
    db.commit()
    db.close()
    flash('Member deleted.', 'warning')
    return redirect(url_for('members'))

# ─── TRAINERS ────────────────────────────────────────────────────────────────
@app.route('/trainers')
def trainers():
    db = get_db()
    rows = db.execute("""
        SELECT t.*, COUNT(m.member_id) as member_count
        FROM Trainer t LEFT JOIN Member m ON t.trainer_id=m.trainer_id
        GROUP BY t.trainer_id ORDER BY t.trainer_id
    """).fetchall()
    db.close()
    return render_template('trainers.html', trainers=rows)

@app.route('/trainers/add', methods=['GET','POST'])
def add_trainer():
    db = get_db()
    if request.method == 'POST':
        try:
            db.execute("""INSERT INTO Trainer(name,specialty,phone,hire_date,salary,email)
                VALUES(?,?,?,?,?,?)""",
                (request.form['name'], request.form['specialty'], request.form['phone'],
                 request.form['hire_date'], request.form['salary'], request.form['email'] or None))
            db.commit()
            flash('Trainer added!', 'success')
            return redirect(url_for('trainers'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('trainer_form.html', trainer=None)

@app.route('/trainers/edit/<int:id>', methods=['GET','POST'])
def edit_trainer(id):
    db = get_db()
    trainer = db.execute("SELECT * FROM Trainer WHERE trainer_id=?", (id,)).fetchone()
    if request.method == 'POST':
        try:
            db.execute("""UPDATE Trainer SET name=?,specialty=?,phone=?,hire_date=?,salary=?,email=?
                WHERE trainer_id=?""",
                (request.form['name'], request.form['specialty'], request.form['phone'],
                 request.form['hire_date'], request.form['salary'], request.form['email'] or None, id))
            db.commit()
            flash('Trainer updated!', 'success')
            return redirect(url_for('trainers'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('trainer_form.html', trainer=trainer)

@app.route('/trainers/delete/<int:id>', methods=['POST'])
def delete_trainer(id):
    db = get_db()
    try:
        db.execute("DELETE FROM Trainer WHERE trainer_id=?", (id,))
        db.commit()
        flash('Trainer deleted.', 'warning')
    except Exception as e:
        flash(f'Cannot delete: {e}', 'danger')
    db.close()
    return redirect(url_for('trainers'))

# ─── PLANS ───────────────────────────────────────────────────────────────────
@app.route('/plans')
def plans():
    db = get_db()
    rows = db.execute("""
        SELECT p.*, COUNT(m.member_id) as member_count
        FROM Plan p LEFT JOIN Member m ON p.plan_id=m.plan_id
        GROUP BY p.plan_id ORDER BY p.price
    """).fetchall()
    db.close()
    return render_template('plans.html', plans=rows)

@app.route('/plans/add', methods=['GET','POST'])
def add_plan():
    db = get_db()
    if request.method == 'POST':
        try:
            db.execute("INSERT INTO Plan(plan_name,duration_months,price,description) VALUES(?,?,?,?)",
                (request.form['plan_name'], request.form['duration_months'],
                 request.form['price'], request.form['description']))
            db.commit()
            flash('Plan added!', 'success')
            return redirect(url_for('plans'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('plan_form.html', plan=None)

@app.route('/plans/delete/<int:id>', methods=['POST'])
def delete_plan(id):
    db = get_db()
    db.execute("DELETE FROM Plan WHERE plan_id=?", (id,))
    db.commit()
    db.close()
    flash('Plan deleted.', 'warning')
    return redirect(url_for('plans'))

# ─── CLASSES ─────────────────────────────────────────────────────────────────
@app.route('/classes')
def classes():
    db = get_db()
    rows = db.execute("""
        SELECT c.*, t.name as trainer_name,
               COUNT(e.enrollment_id) as enrolled
        FROM Class c
        LEFT JOIN Trainer t ON c.trainer_id=t.trainer_id
        LEFT JOIN Enrollment e ON c.class_id=e.class_id
        GROUP BY c.class_id ORDER BY c.class_id
    """).fetchall()
    db.close()
    return render_template('classes.html', classes=rows)

@app.route('/classes/add', methods=['GET','POST'])
def add_class():
    db = get_db()
    trainers = db.execute("SELECT * FROM Trainer").fetchall()
    if request.method == 'POST':
        try:
            db.execute("INSERT INTO Class(class_name,trainer_id,schedule,capacity,location) VALUES(?,?,?,?,?)",
                (request.form['class_name'], request.form['trainer_id'],
                 request.form['schedule'], request.form['capacity'], request.form['location']))
            db.commit()
            flash('Class added!', 'success')
            return redirect(url_for('classes'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('class_form.html', trainers=trainers, cls=None)

@app.route('/classes/delete/<int:id>', methods=['POST'])
def delete_class(id):
    db = get_db()
    db.execute("DELETE FROM Class WHERE class_id=?", (id,))
    db.commit()
    db.close()
    flash('Class deleted.', 'warning')
    return redirect(url_for('classes'))

# ─── PAYMENTS ────────────────────────────────────────────────────────────────
@app.route('/payments')
def payments():
    db = get_db()
    rows = db.execute("""
        SELECT pay.*, m.name as member_name
        FROM Payment pay
        JOIN Member m ON pay.member_id=m.member_id
        ORDER BY pay.pay_date DESC
    """).fetchall()
    db.close()
    return render_template('payments.html', payments=rows)

@app.route('/payments/add', methods=['GET','POST'])
def add_payment():
    db = get_db()
    members = db.execute("SELECT member_id, name, status FROM Member ORDER BY name").fetchall()
    if request.method == 'POST':
        try:
            db.execute("INSERT INTO Payment(member_id,amount,pay_date,method,status) VALUES(?,?,?,?,?)",
                (request.form['member_id'], request.form['amount'],
                 request.form['pay_date'], request.form['method'], request.form['status']))
            db.commit()
            flash('Payment recorded! (Trigger auto-activates member if payment is Completed)', 'success')
            return redirect(url_for('payments'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('payment_form.html', members=members, today=date.today().isoformat())

# ─── ENROLLMENTS ─────────────────────────────────────────────────────────────
@app.route('/enrollments')
def enrollments():
    db = get_db()
    rows = db.execute("""
        SELECT e.*, m.name as member_name, c.class_name
        FROM Enrollment e
        JOIN Member m ON e.member_id=m.member_id
        JOIN Class c ON e.class_id=c.class_id
        ORDER BY e.enroll_date DESC
    """).fetchall()
    db.close()
    return render_template('enrollments.html', enrollments=rows)

@app.route('/enrollments/add', methods=['GET','POST'])
def add_enrollment():
    db = get_db()
    members = db.execute("SELECT member_id, name FROM Member WHERE status='Active' ORDER BY name").fetchall()
    classes = db.execute("SELECT class_id, class_name, schedule FROM Class ORDER BY class_name").fetchall()
    if request.method == 'POST':
        try:
            db.execute("INSERT INTO Enrollment(member_id,class_id,enroll_date,attendance) VALUES(?,?,?,?)",
                (request.form['member_id'], request.form['class_id'],
                 request.form['enroll_date'], request.form.get('attendance', 0)))
            db.commit()
            flash('Enrollment added!', 'success')
            return redirect(url_for('enrollments'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    db.close()
    return render_template('enrollment_form.html', members=members, classes=classes, today=date.today().isoformat())

# ─── QUERIES ─────────────────────────────────────────────────────────────────
@app.route('/queries')
def queries():
    db = get_db()

    q1 = db.execute("""
        SELECT m.member_id, m.name AS member_name, m.phone, m.status,
               p.plan_name, p.price AS plan_fee, t.name AS trainer_name, t.specialty
        FROM Member m
        INNER JOIN Plan p ON m.plan_id=p.plan_id
        INNER JOIN Trainer t ON m.trainer_id=t.trainer_id
        WHERE m.status='Active' ORDER BY m.join_date DESC
    """).fetchall()

    q2 = db.execute("""
        SELECT p.plan_name,
               COUNT(DISTINCT m.member_id) AS total_members,
               SUM(pay.amount)             AS total_revenue,
               ROUND(AVG(pay.amount),2)    AS avg_payment,
               MAX(pay.amount)             AS max_payment
        FROM Plan p
        INNER JOIN Member m   ON p.plan_id=m.plan_id
        INNER JOIN Payment pay ON m.member_id=pay.member_id
        WHERE pay.status='Completed'
        GROUP BY p.plan_id, p.plan_name ORDER BY total_revenue DESC
    """).fetchall()

    q3 = db.execute("""
        SELECT t.trainer_id, t.name AS trainer_name, t.specialty, t.salary,
               mc.total_members
        FROM Trainer t
        INNER JOIN (
            SELECT trainer_id, COUNT(*) AS total_members
            FROM Member WHERE status='Active' GROUP BY trainer_id
        ) mc ON t.trainer_id=mc.trainer_id
        ORDER BY mc.total_members DESC LIMIT 3
    """).fetchall()

    q4 = db.execute("""
        SELECT m.name AS member_name, m.email, m.status, p.plan_name, p.price AS plan_price
        FROM Member m INNER JOIN Plan p ON m.plan_id=p.plan_id
        WHERE p.price > (SELECT AVG(price) FROM Plan)
        ORDER BY p.price DESC
    """).fetchall()

    q5 = db.execute("""
        SELECT c.class_id, c.class_name, t.name AS trainer_name, c.capacity,
               COUNT(e.enrollment_id)     AS enrolled_members,
               ROUND(AVG(e.attendance),1) AS avg_attendance,
               ROUND(CAST(COUNT(e.enrollment_id) AS REAL)/c.capacity*100,1) AS occupancy_pct
        FROM Class c
        INNER JOIN Trainer t ON c.trainer_id=t.trainer_id
        LEFT  JOIN Enrollment e ON c.class_id=e.class_id
        GROUP BY c.class_id HAVING COUNT(e.enrollment_id)>0
        ORDER BY avg_attendance DESC
    """).fetchall()

    db.close()
    return render_template('queries.html', q1=q1, q2=q2, q3=q3, q4=q4, q5=q5)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
