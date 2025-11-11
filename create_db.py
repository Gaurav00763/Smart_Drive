import sqlite3
from werkzeug.security import generate_password_hash

DB = 'database.db'
conn = sqlite3.connect(DB)
c = conn.cursor()

# ---------------- Users Table ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    contact TEXT
)
''')

# ---------------- Vehicles Table ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    brand TEXT NOT NULL,
    price_per_day REAL NOT NULL,
    image TEXT,
    availability INTEGER DEFAULT 1
)
''')

# ---------------- Bookings Table ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    vehicle_id INTEGER NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    total_price REAL NOT NULL,
    status TEXT DEFAULT 'pending',
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
)
''')

# ---------------- Admin Table ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
)
''')

# ---------------- Insert Sample Admin ----------------
hashed_admin = generate_password_hash("admin123")
# Insert if missing, then ensure admin password is hashed (update if exists)
c.execute("INSERT OR IGNORE INTO admin (username, password) VALUES (?, ?)", ("admin", hashed_admin))
# Force update to hashed password for 'admin' user so default password is secure
c.execute("UPDATE admin SET password=? WHERE username=?", (hashed_admin, 'admin'))

# ---------------- Insert Sample Vehicles ----------------
vehicles = [
    ("Honda Civic", "Car", "Honda", 50, "honda_civic.jpg"),
    ("Toyota Corolla", "Car", "Toyota", 45, "toyota_corolla.jpg"),
    ("Ford Mustang", "Car", "Ford", 80, "ford_mustang.jpg"),
    ("BMW X5", "SUV", "BMW", 100, "bmw_x5.jpg"),
    ("Audi Q7", "SUV", "Audi", 120, "audi_q7.jpg"),
    ("KTM Duke", "Bike", "KTM", 30, "ktm_duke.jpg"),
    ("Yamaha R15", "Bike", "Yamaha", 25, "yamaha_r15.jpg"),
    ("Mercedes C-Class", "Car", "Mercedes", 90, "mercedes_c.jpg"),
    ("Tesla Model 3", "Car", "Tesla", 150, "tesla_model3.jpg"),
    ("Mahindra Thar", "SUV", "Mahindra", 70, "mahindra_thar.jpg"),
]

for v in vehicles:
    c.execute(
        "INSERT OR IGNORE INTO vehicles (name, type, brand, price_per_day, image) VALUES (?, ?, ?, ?, ?)", v
    )

conn.commit()
conn.close()

print("Database initialized and updated successfully with booking status field!")
