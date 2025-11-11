# Smart Drive - Vehicle Rental System

A Flask-based web application for vehicle rental management with user registration, booking, and admin approval features. Built with SQLite database for storing users, vehicles, and bookings.

## Features

✅ **User Management**
- User registration with secure password hashing
- User login with session management
- Password verification using Werkzeug

✅ **Vehicle Management**
- Browse available vehicles
- View vehicle details
- Admin can add/remove vehicles
- Real-time availability tracking

✅ **Booking System**
- Users can book vehicles with date selection
- Date validation (prevent invalid date ranges)
- Booking price calculation based on days
- Booking status tracking (pending, confirmed, cancelled)

✅ **Admin Dashboard**
- View all bookings from users
- Approve pending bookings
- Cancel bookings
- Add new vehicles to the system
- Remove vehicles

✅ **Security Features**
- Password hashing with Werkzeug (scrypt)
- Environment-based secret key management
- Secure session cookies (HttpOnly, SameSite)
- SQL parameterized queries (prevent SQL injection)
- Input validation for dates and prices

## Project Structure

```
smart_drive/
├── app.py                 # Main Flask application
├── create_db.py          # Database initialization script
├── check_db.py           # Database inspection tool
├── requirements.txt      # Python dependencies (minimal)
├── database.db           # SQLite database (created on first run)
├── templates/            # Jinja2 HTML templates
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── vehicles.html
│   ├── vehicle_detail.html
│   ├── book_vehicle.html
│   ├── dashboard.html
│   ├── admin_login.html
│   ├── admin_dashboard.html
│   ├── add_vehicle.html
│   ├── navbar.html
│   └── footer.html
├── static/
│   ├── css/style.css     # Responsive styling
│   ├── js/script.js      # Frontend JavaScript
│   └── images/           # Vehicle images
└── venv/                 # Virtual environment
```

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL (hashed),
    contact TEXT
)
```

### Vehicles Table
```sql
CREATE TABLE vehicles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    brand TEXT NOT NULL,
    price_per_day REAL NOT NULL,
    image TEXT,
    availability INTEGER DEFAULT 1
)
```

### Bookings Table
```sql
CREATE TABLE bookings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    vehicle_id INTEGER NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    total_price REAL NOT NULL,
    status TEXT DEFAULT 'pending',
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
)
```

### Admin Table
```sql
CREATE TABLE admin (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL (hashed)
)
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Gaurav00763/Smart_Drive.git
   cd Smart_Drive
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```cmd
     venv\Scripts\activate.bat
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install flask werkzeug
   ```

5. **Initialize the database:**
   ```bash
   python create_db.py
   ```

6. **Set the secret key (recommended):**
   ```powershell
   # PowerShell
   $env:SMART_DRIVE_SECRET = 'your-secret-key-here'
   
   # Linux/Mac
   export SMART_DRIVE_SECRET='your-secret-key-here'
   ```

7. **Run the application:**
   ```bash
   python app.py
   ```

8. **Open in browser:**
   - Navigate to `http://127.0.0.1:5000`

## Usage

### For Users

1. **Register**: Click "Register" and create a new account
2. **Login**: Sign in with your email and password
3. **Browse Vehicles**: View all available vehicles
4. **Book a Vehicle**: Select a vehicle, choose dates, and confirm booking
5. **View Bookings**: Check your booking status in the dashboard
6. **Cancel Booking**: Cancel pending bookings if needed

### For Admin

1. **Admin Login**: Go to `/admin/` or click "Admin" in navbar
   - Default credentials: `admin` / `admin123`
2. **View Bookings**: See all user bookings with status
3. **Approve Bookings**: Click "Approve" for pending bookings → status changes to "confirmed"
4. **Cancel Bookings**: Click "Cancel" to reject a booking → status changes to "cancelled"
5. **Add Vehicles**: Click "Add Vehicle" to add new vehicles to inventory
6. **Remove Vehicles**: Delete vehicles from the admin dashboard

## Routes

### Public Routes
- `GET /` - Home page with featured vehicles
- `GET /vehicles/` - All vehicles listing
- `GET /vehicle/<id>/` - Vehicle detail page
- `GET /login/` - User login form
- `POST /login/` - Process user login
- `GET /register/` - User registration form
- `POST /register/` - Process user registration

### User Routes (Requires Login)
- `GET /dashboard/` - User's bookings
- `GET /book_vehicle/<id>/` - Booking form
- `POST /book_vehicle/<id>/` - Create booking
- `GET /cancel_booking/<id>/` - Cancel a booking
- `GET /logout/` - Logout user

### Admin Routes (Requires Admin Login)
- `GET /admin/` - Admin login form
- `POST /admin/` - Process admin login
- `GET /admin_dashboard/` - View all bookings and vehicles
- `GET /admin_confirm_booking/<id>/` - Approve a booking
- `GET /admin_cancel_booking/<id>/` - Cancel a booking
- `GET /add_vehicle/` - Add vehicle form
- `POST /add_vehicle/` - Create new vehicle
- `GET /remove_vehicle/<id>/` - Delete a vehicle

## Database Inspection

### Quick Database Check
```bash
python check_db.py
```

This will display:
- All registered users
- All vehicles with availability status
- All bookings with user and vehicle details
- Admin accounts

### Using SQLite CLI
```bash
sqlite3 database.db
sqlite> SELECT * FROM bookings;
sqlite> SELECT * FROM users;
sqlite> .quit
```

### Using DB Browser
1. Download [DB Browser for SQLite](https://sqlitebrowser.org/)
2. Open `database.db`
3. Browse tables visually

## Security Notes

⚠️ **Development Only**: This app uses debug mode. For production:
- Set `FLASK_ENV=production`
- Use a strong `SMART_DRIVE_SECRET` (load from environment)
- Use HTTPS (enable `SESSION_COOKIE_SECURE=True`)
- Deploy with a production WSGI server (Gunicorn, etc.)
- Add rate limiting to login endpoints
- Implement CSRF protection with Flask-WTF
- Add logging and monitoring

## Future Enhancements

- Email verification for user registration
- Payment integration (Stripe/PayPal)
- Real-time availability updates with WebSockets
- Booking history and analytics
- User reviews and ratings for vehicles
- Mobile app (Flutter/React Native)
- Advanced search and filtering
- Email notifications for booking status
- Audit logs for admin actions

## Testing

Run smoke tests:
```bash
python smoke_test.py
```

Run admin tests:
```bash
python test_admin.py
```

## Contributors

- **Sidahnt Singh** - Developer
- **Gaurav** - Collaborator

## License

MIT License - See LICENSE file for details

## Contact

For questions or issues, please open a GitHub issue or contact the developer.

---

**Happy renting! 🚗**
