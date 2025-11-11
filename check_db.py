#!/usr/bin/env python3
"""
Simple database inspection script for Smart Drive project.
Run: python check_db.py
"""

import sqlite3

DB = 'database.db'

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def main():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    
    # Tables
    print_section("DATABASE TABLES")
    tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    for t in tables:
        print(f"  - {t[0]}")
    
    # Admin
    print_section("ADMIN ACCOUNTS")
    admins = cur.execute("SELECT id, username, password FROM admin").fetchall()
    if admins:
        for admin_id, username, pwd_hash in admins:
            print(f"  ID: {admin_id} | Username: {username}")
            print(f"    Password (hashed): {pwd_hash[:50]}...")
    else:
        print("  No admin accounts found.")
    
    # Users
    print_section("USERS")
    users = cur.execute("SELECT id, name, email, contact FROM users").fetchall()
    if users:
        for uid, name, email, contact in users:
            print(f"  ID: {uid} | Name: {name} | Email: {email} | Contact: {contact}")
    else:
        print("  No users found.")
    
    # Vehicles
    print_section("VEHICLES")
    vehicles = cur.execute("SELECT id, name, type, brand, price_per_day, availability FROM vehicles").fetchall()
    if vehicles:
        for vid, name, vtype, brand, price, avail in vehicles:
            status = "Available" if avail else "Booked"
            print(f"  ID: {vid} | {name} ({type}) | Brand: {brand} | ${price}/day | {status}")
    else:
        print("  No vehicles found.")
    
    # Bookings
    print_section("BOOKINGS")
    bookings = cur.execute("""
        SELECT b.id, b.user_id, b.vehicle_id, u.name AS user_name, v.name AS vehicle_name,
               b.start_date, b.end_date, b.total_price, b.status
        FROM bookings b
        LEFT JOIN users u ON b.user_id = u.id
        LEFT JOIN vehicles v ON b.vehicle_id = v.id
        ORDER BY b.id DESC
    """).fetchall()
    
    if bookings:
        for bid, uid, vid, user_name, vehicle_name, start, end, price, status in bookings:
            print(f"  Booking ID: {bid}")
            print(f"    User: {user_name} (ID: {uid})")
            print(f"    Vehicle: {vehicle_name} (ID: {vid})")
            print(f"    Dates: {start} to {end}")
            print(f"    Total: ${price} | Status: {status}")
            print()
    else:
        print("  No bookings found.")
    
    print_section("END OF REPORT")
    conn.close()

if __name__ == '__main__':
    main()
