from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Load secret key from environment for production; fallback for dev only
app.secret_key = os.environ.get('SMART_DRIVE_SECRET', 'dev-secret-please-change')
DB = os.environ.get('SMART_DRIVE_DB', 'database.db')

# Session cookie hardening (adjust SESSION_COOKIE_SECURE in production)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=(os.environ.get('FLASK_ENV') == 'production')
)

# ---------------- Helper to get DB connection ----------------
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- Navigation items ----------------
def get_nav_items():
    items = [
        {'name': 'Home', 'url': url_for('index')},
        {'name': 'Vehicles', 'url': url_for('vehicles')},
    ]
    if 'user_id' in session:
        items.append({'name': 'Booking Details', 'url': url_for('dashboard')})
        items.append({'name': 'Logout', 'url': url_for('logout')})
    else:
        items.append({'name': 'Login', 'url': url_for('login')})
        items.append({'name': 'Register', 'url': url_for('register')})

    if 'admin' in session:
        items.append({'name': 'Admin Dashboard', 'url': url_for('admin_dashboard')})
    else:
        items.append({'name': 'Admin', 'url': url_for('admin_login')})

    return items

# ---------------- Home ----------------
@app.route('/')
def index():
    conn = get_db()
    vehicles = conn.execute('SELECT * FROM vehicles WHERE availability=1 LIMIT 6').fetchall()
    conn.close()
    return render_template('index.html', vehicles=vehicles, nav=get_nav_items())

# ---------------- Vehicles ----------------
@app.route('/vehicles/')
def vehicles():
    conn = get_db()
    all_vehicles = conn.execute('SELECT * FROM vehicles').fetchall()
    conn.close()
    return render_template('vehicles.html', vehicles=all_vehicles, nav=get_nav_items())

# ---------------- Vehicle Details Page ----------------
@app.route('/vehicle/<int:vehicle_id>/')
def vehicle_detail(vehicle_id):
    conn = get_db()
    vehicle = conn.execute('SELECT * FROM vehicles WHERE id=?', (vehicle_id,)).fetchone()
    conn.close()
    if not vehicle:
        flash("Vehicle not found!")
        return redirect(url_for('vehicles'))
    return render_template('vehicle_detail.html', vehicle=vehicle, nav=get_nav_items())

# ---------------- Book Vehicle Page ----------------
@app.route('/book_vehicle/<int:vehicle_id>/', methods=['GET', 'POST'])
def book_vehicle(vehicle_id):
    conn = get_db()
    vehicle = conn.execute('SELECT * FROM vehicles WHERE id=?', (vehicle_id,)).fetchone()
    if not vehicle:
        conn.close()
        flash("Vehicle not found!")
        return redirect(url_for('vehicles'))

    if request.method == 'POST':
        if 'user_id' not in session:
            flash('Please login first!')
            return redirect(url_for('login', next=request.path))

        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        fmt = "%Y-%m-%d"
        try:
            sd = datetime.strptime(start_date, fmt)
            ed = datetime.strptime(end_date, fmt)
        except Exception:
            flash('Invalid date format. Use YYYY-MM-DD.')
            conn.close()
            return redirect(url_for('vehicle_detail', vehicle_id=vehicle_id))

        days = (ed - sd).days + 1
        if days <= 0:
            flash('End date must be the same or after start date.')
            conn.close()
            return redirect(url_for('vehicle_detail', vehicle_id=vehicle_id))

        total_price = days * vehicle['price_per_day']

        conn.execute(
            'INSERT INTO bookings (user_id, vehicle_id, start_date, end_date, total_price, status) VALUES (?,?,?,?,?,?)',
            (session['user_id'], vehicle_id, start_date, end_date, total_price, 'pending')
        )
        conn.execute('UPDATE vehicles SET availability=0 WHERE id=?', (vehicle_id,))
        conn.commit()
        conn.close()

        flash(f'Booking successful! Total price: ${total_price}')
        return redirect(url_for('dashboard'))

    conn.close()
    return render_template('book_vehicle.html', vehicle=vehicle, nav=get_nav_items())

# ---------------- User Registration ----------------
@app.route('/register/', methods=['GET','POST'])
def register():
    next_page = request.args.get('next')
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        contact = request.form['contact']

        # basic validation
        if not email or not password or len(password) < 6:
            flash('Please provide a valid email and a password with at least 6 characters.')
            return redirect(url_for('register'))

        conn = get_db()
        existing = conn.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
        if existing:
            flash('Email already registered!')
            conn.close()
            return redirect(url_for('register'))

        password_hash = generate_password_hash(password)
        conn.execute('INSERT INTO users (name,email,password,contact) VALUES (?,?,?,?)', (name,email,password_hash,contact))
        conn.commit()
        conn.close()
        flash('Registration successful! Please login.')
        return redirect(url_for('login', next=next_page))

    return render_template('register.html', nav=get_nav_items())

# ---------------- User Login ----------------
@app.route('/login/', methods=['GET','POST'])
def login():
    next_page = request.args.get('next')
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash(f'Welcome {user["name"]}!')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid credentials!')

    return render_template('login.html', nav=get_nav_items())

# ---------------- User Dashboard ----------------
@app.route('/dashboard/')
def dashboard():
    if 'user_id' not in session:
        flash('Please login first!')
        return redirect(url_for('login'))

    conn = get_db()
    bookings = conn.execute('''
        SELECT b.*, v.name AS vehicle_name, v.price_per_day 
        FROM bookings b 
        JOIN vehicles v ON b.vehicle_id=v.id
        WHERE b.user_id=?''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('dashboard.html', bookings=bookings, nav=get_nav_items())

# ---------------- Cancel Booking (User) ----------------
@app.route('/cancel_booking/<int:booking_id>/')
def cancel_booking(booking_id):
    if 'user_id' not in session:
        flash('Please login first!')
        return redirect(url_for('login'))

    conn = get_db()
    booking = conn.execute(
        'SELECT * FROM bookings WHERE id=? AND user_id=?',
        (booking_id, session['user_id'])
    ).fetchone()

    if not booking:
        conn.close()
        flash('Booking not found!')
        return redirect(url_for('dashboard'))

    if booking['status'] != 'pending':
        flash('Cannot cancel this booking!')
    else:
        conn.execute('UPDATE bookings SET status=? WHERE id=?', ('cancelled', booking_id))
        conn.execute('UPDATE vehicles SET availability=1 WHERE id=?', (booking['vehicle_id'],))
        conn.commit()
        flash('Booking cancelled successfully!')

    conn.close()
    return redirect(url_for('dashboard'))

# ---------------- Admin Login ----------------
@app.route('/admin/', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        admin = conn.execute('SELECT * FROM admin WHERE username=?', (username,)).fetchone()
        conn.close()

        if admin and check_password_hash(admin['password'], password):
            session['admin'] = True
            flash('Admin login successful!')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials!')

    return render_template('admin_login.html', nav=get_nav_items())

# ---------------- Admin Dashboard ----------------
@app.route('/admin_dashboard/')
def admin_dashboard():
    if 'admin' not in session:
        flash('Please login as admin!')
        return redirect(url_for('admin_login'))

    conn = get_db()
    vehicles = conn.execute('SELECT * FROM vehicles').fetchall()
    bookings = conn.execute('''
        SELECT b.*, v.name AS vehicle_name, u.name AS user_name 
        FROM bookings b
        JOIN vehicles v ON b.vehicle_id=v.id
        JOIN users u ON b.user_id=u.id
    ''').fetchall()
    conn.close()
    return render_template('admin_dashboard.html', vehicles=vehicles, bookings=bookings, nav=get_nav_items())

# ---------------- Cancel Booking (Admin) ----------------
@app.route('/admin_cancel_booking/<int:booking_id>/')
def admin_cancel_booking(booking_id):
    if 'admin' not in session:
        flash('Please login as admin!')
        return redirect(url_for('admin_login'))

    conn = get_db()
    booking = conn.execute('SELECT * FROM bookings WHERE id=?', (booking_id,)).fetchone()
    if not booking:
        conn.close()
        flash('Booking not found!')
        return redirect(url_for('admin_dashboard'))

    if booking['status'] != 'pending':
        flash('Cannot cancel this booking!')
    else:
        conn.execute('UPDATE bookings SET status=? WHERE id=?', ('cancelled', booking_id))
        conn.execute('UPDATE vehicles SET availability=1 WHERE id=?', (booking['vehicle_id'],))
        conn.commit()
        flash('Booking cancelled successfully by admin!')

    conn.close()
    return redirect(url_for('admin_dashboard'))

# ---------------- Confirm Booking (Admin) ----------------
@app.route('/admin_confirm_booking/<int:booking_id>/')
def admin_confirm_booking(booking_id):
    if 'admin' not in session:
        flash('Please login as admin!')
        return redirect(url_for('admin_login'))

    conn = get_db()
    booking = conn.execute('SELECT * FROM bookings WHERE id=?', (booking_id,)).fetchone()
    if not booking:
        conn.close()
        flash('Booking not found!')
        return redirect(url_for('admin_dashboard'))

    if booking['status'] != 'pending':
        flash('Cannot confirm this booking!')
    else:
        conn.execute('UPDATE bookings SET status=? WHERE id=?', ('confirmed', booking_id))
        conn.commit()
        flash('Booking confirmed successfully!')

    conn.close()
    return redirect(url_for('admin_dashboard'))

# ---------------- Add Vehicle (Admin) ----------------
@app.route('/add_vehicle/', methods=['GET','POST'])
def add_vehicle():
    if 'admin' not in session:
        flash('Please login as admin!')
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        name = request.form['name']
        v_type = request.form['type']
        brand = request.form['brand']
        image = request.form.get('image')
        try:
            price = float(request.form.get('price', 0))
        except ValueError:
            flash('Invalid price value')
            return redirect(url_for('add_vehicle'))

        conn = get_db()
        conn.execute('INSERT INTO vehicles (name,type,brand,price_per_day,image) VALUES (?,?,?,?,?)',
                     (name,v_type,brand,price,image))
        conn.commit()
        conn.close()
        flash('Vehicle added successfully!')
        return redirect(url_for('admin_dashboard'))

    return render_template('add_vehicle.html', nav=get_nav_items())

# ---------------- Remove Vehicle (Admin) ----------------
@app.route('/remove_vehicle/<int:vehicle_id>/')
def remove_vehicle(vehicle_id):
    if 'admin' not in session:
        flash('Please login as admin!')
        return redirect(url_for('admin_login'))

    conn = get_db()
    vehicle = conn.execute('SELECT * FROM vehicles WHERE id=?', (vehicle_id,)).fetchone()
    if vehicle:
        conn.execute('DELETE FROM vehicles WHERE id=?', (vehicle_id,))
        conn.commit()
        flash(f'Vehicle "{vehicle["name"]}" removed successfully!')
    else:
        flash('Vehicle not found!')
    conn.close()
    return redirect(url_for('admin_dashboard'))

# ---------------- Logout ----------------
@app.route('/logout/')
def logout():
    session.clear()
    flash('Logged out successfully!')
    return redirect(url_for('index'))

# ---------------- Run App ----------------
if __name__ == '__main__':
    app.run(debug=True)
