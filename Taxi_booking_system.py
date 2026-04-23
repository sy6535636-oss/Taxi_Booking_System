import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import random
from datetime import datetime

# Single database
DB_NAME = "taxi_booking.db"

conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

# Users table
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

# Rides table with status fields and date/time
cur.execute("""
CREATE TABLE IF NOT EXISTS rides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer TEXT,
    pickup TEXT,
    dropoff TEXT,
    driver TEXT,
    status TEXT,
    date_time TEXT,
    driver_decision TEXT,
    customer_status TEXT
)
""")

conn.commit()
conn.close()

pickup_locations = ['Kathmandu', 'Lalitpur', 'Bhaktapur']
dropoff_locations = ['Radhe marg', 'Anamnagar', 'Maitidevi']


class TaxiApp:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg='#E6F7FF')

        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TButton', font=('Arial', 12, 'bold'), padding=10, relief='raised')
        style.configure('TLabel', font=('Arial', 12), background='#E6F7FF', foreground='black')
        style.configure('TCombobox', font=('Arial', 12))
        self.current_user = None
        self.show_login()

    def show_login(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        ttk.Label(self.root, text="Username:").pack(pady=8)
        self.username_entry = ttk.Entry(self.root, font=('Arial', 12))
        self.username_entry.pack(pady=5)

        ttk.Label(self.root, text="Password:").pack(pady=8)
        self.password_entry = ttk.Entry(self.root, show="*", font=('Arial', 12))
        self.password_entry.pack(pady=5)

        ttk.Label(self.root, text="Role:").pack(pady=8)
        self.login_role_var = tk.StringVar()
        ttk.Combobox(self.root, textvariable=self.login_role_var,
                     values=['customer', 'driver', 'admin'], state='readonly').pack(pady=5)

        ttk.Button(self.root, text="🔐 Login", command=self.login, style='Login.TButton').pack(pady=12)
        ttk.Button(self.root, text="📝 Register", command=self.show_register, style='Register.TButton').pack(pady=6)

        style = ttk.Style()
        style.configure('Login.TButton', background='#4CAF50', foreground='white', font=('Arial', 14, 'bold'))
        style.configure('Register.TButton', background='#FF9800', foreground='white', font=('Arial', 14, 'bold'))

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.login_role_var.get().strip()
        if not username or not password or not role:
            messagebox.showerror("Error", "All fields are required")
            return

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=? AND role=?", (username, password, role))
        user = c.fetchone()
        conn.close()
        if user:
            self.current_user = {'username': username, 'role': role}
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username, password, or role")

    def show_register(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        ttk.Label(self.root, text="Full Name:").pack(pady=6)
        self.reg_name = ttk.Entry(self.root, font=('Arial', 12))
        self.reg_name.pack(pady=4)

        ttk.Label(self.root, text="Email:").pack(pady=6)
        self.reg_email = ttk.Entry(self.root, font=('Arial', 12))
        self.reg_email.pack(pady=4)

        ttk.Label(self.root, text="Phone:").pack(pady=6)
        vcmd = (self.root.register(self.validate_phone_char), "%P")
        self.reg_phone = ttk.Entry(self.root, font=('Arial', 12),
                                   validate="key", validatecommand=vcmd)
        self.reg_phone.pack(pady=4)

        ttk.Label(self.root, text="Username:").pack(pady=6)
        self.reg_username = ttk.Entry(self.root, font=('Arial', 12))
        self.reg_username.pack(pady=4)

        ttk.Label(self.root, text="Password:").pack(pady=6)
        self.reg_password = ttk.Entry(self.root, show="*", font=('Arial', 12))
        self.reg_password.pack(pady=4)

        ttk.Label(self.root, text="Role:").pack(pady=6)
        self.role_var = tk.StringVar()
        ttk.Combobox(self.root, textvariable=self.role_var,
                     values=['customer', 'driver', 'admin'], state='readonly').pack(pady=6)

        ttk.Button(self.root, text="📝 Register", command=self.register, style='Register.TButton').pack(pady=12)
        ttk.Button(self.root, text="🔙 Back to Login", command=self.show_login, style='Back.TButton').pack(pady=6)

        style = ttk.Style()
        style.configure('Back.TButton', background='#2196F3', foreground='white', font=('Arial', 14, 'bold'))

    def validate_phone_char(self, proposed):
        if proposed == "":
            return True
        return proposed.isdigit() and len(proposed) <= 10

    def register(self):
        name = self.reg_name.get().strip()
        email = self.reg_email.get().strip()
        phone = self.reg_phone.get().strip()
        username = self.reg_username.get().strip()
        password = self.reg_password.get().strip()
        role = self.role_var.get().strip()

        if not (name and email and phone and username and password and role):
            messagebox.showerror("Error", "Please fill all required fields (Name, Email, Phone, Username, Password, Role).")
            return

        if not phone.isdigit():
            messagebox.showerror("Error", "Phone number must contain ONLY numerical values")
            return
        if len(phone) != 10:
            messagebox.showerror("Error", "Phone number must be EXACTLY 10 digits")
            return

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT 1 FROM users WHERE phone=?", (phone,))
        if c.fetchone():
            conn.close()
            messagebox.showerror("Error", "Phone number is already registered")
            return

        if not email.endswith("@gmail.com"):
            conn.close()
            messagebox.showerror("Error", "Email must strictly end with '@gmail.com'")
            return

        try:
            c.execute("""
                INSERT INTO users (name, email, phone, username, password, role)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, email, phone, username, password, role))
            conn.commit()
            messagebox.showinfo("Success", f"Registration successful for {role}!")
            self.show_login()
        except sqlite3.IntegrityError as e:
            if "email" in str(e):
                messagebox.showerror("Error", "Email already registered")
            elif "username" in str(e):
                messagebox.showerror("Error", "Username already exists")
            else:
                messagebox.showerror("Error", "Registration failed - data conflict")
        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {e}")
        finally:
            conn.close()

    def show_dashboard(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        role = self.current_user['role']
        ttk.Label(self.root, text=f"Welcome, {self.current_user['username']} ({role})",
                  font=("Arial", 18, 'bold')).pack(pady=20)

        if role == 'customer':
            self.customer_dashboard()
        elif role == 'driver':
            self.driver_dashboard()
        elif role == 'admin':
            self.admin_dashboard()

        ttk.Button(self.root, text="🚪 Logout", command=self.logout,
                   style='Logout.TButton').pack(pady=30)

        style = ttk.Style()
        style.configure('Logout.TButton', background='#F44336',
                        foreground='white', font=('Arial', 14, 'bold'))

    def logout(self):
        self.current_user = None
        self.show_login()

    def customer_dashboard(self):
        ttk.Button(self.root, text="🚗 Book a Ride",
                   command=self.book_ride, style='Book.TButton').pack(pady=10)
        ttk.Button(self.root, text="📋 View My Rides",
                   command=self.view_customer_rides, style='View.TButton').pack(pady=10)

        style = ttk.Style()
        style.configure('Book.TButton', background='#4CAF50',
                        foreground='white', font=('Arial', 16, 'bold'))
        style.configure('View.TButton', background='#FF9800',
                        foreground='white', font=('Arial', 16, 'bold'))

    def book_ride(self):
        book_win = tk.Toplevel(self.root)
        book_win.title("Book a Ride")
        book_win.geometry("500x400")
        book_win.configure(bg='#E6F7FF')

        ttk.Label(book_win, text="Pickup Location:").pack(pady=10)
        pickup_var = tk.StringVar()
        ttk.Combobox(book_win, textvariable=pickup_var,
                     values=pickup_locations, state='readonly').pack(pady=5)

        ttk.Label(book_win, text="Drop-off Location:").pack(pady=10)
        dropoff_var = tk.StringVar()
        ttk.Combobox(book_win, textvariable=dropoff_var,
                     values=dropoff_locations, state='readonly').pack(pady=5)

        # auto date & time, but user can see/edit if you like
        ttk.Label(book_win, text="Date (YYYY-MM-DD):").pack(pady=10)
        date_entry = ttk.Entry(book_win, font=('Arial', 12))
        date_entry.pack(pady=5)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        ttk.Label(book_win, text="Time (HH:MM):").pack(pady=10)
        time_entry = ttk.Entry(book_win, font=('Arial', 12))
        time_entry.pack(pady=5)
        time_entry.insert(0, datetime.now().strftime("%H:%M"))

        def submit():
            pickup = pickup_var.get()
            dropoff = dropoff_var.get()
            ride_date = date_entry.get().strip()
            ride_time = time_entry.get().strip()

            if not pickup or not dropoff:
                messagebox.showerror("Error", "Please select both locations")
                return
            if pickup == dropoff:
                messagebox.showerror("Error", "Pickup and drop-off cannot be the same")
                return
            if not ride_date or not ride_time:
                messagebox.showerror("Error", "Please enter date and time")
                return

            booking_time = f"{ride_date} {ride_time}"

            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            # correct driver lookup
            c.execute("SELECT username FROM users WHERE role='driver'")
            drivers = [row[0] for row in c.fetchall()]
            conn.close()

            if not drivers:
                messagebox.showerror("Error", "No drivers available")
                return

            driver = random.choice(drivers)

            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("""
                INSERT INTO rides
                (customer, pickup, dropoff, driver, status, date_time, driver_decision, customer_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (self.current_user['username'], pickup, dropoff, driver,
                  'assigned', booking_time, 'pending', 'active'))
            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Success",
                f"Ride booked!\nDriver: {driver}\nDate & Time: {booking_time}"
            )
            book_win.destroy()

        ttk.Button(book_win, text="✅ Book Ride",
                   command=submit, style='Submit.TButton').pack(pady=20)
        style = ttk.Style()
        style.configure('Submit.TButton', background='#4CAF50',
                        foreground='white', font=('Arial', 14, 'bold'))

    def view_customer_rides(self):
        view_win = tk.Toplevel(self.root)
        view_win.title("My Rides")
        view_win.geometry("700x500")
        view_win.configure(bg='#E6F7FF')

        canvas = tk.Canvas(view_win, bg='#E6F7FF')
        scrollbar = tk.Scrollbar(view_win, orient="vertical",
                                 command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#E6F7FF')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM rides WHERE customer=?", (self.current_user['username'],))
        rides = c.fetchall()
        conn.close()

        style = ttk.Style()
        style.configure('Cancel.TButton', background='#F44336',
                        foreground='white', font=('Arial', 12, 'bold'))

        for ride in rides:
            frame = tk.Frame(scrollable_frame, bg='#E6F7FF')
            frame.pack(fill='x', pady=5)
            text = (f"ID: {ride[0]} | Pickup: {ride[2]} | Drop-off: {ride[3]} | "
                    f"Driver: {ride[4]} | Status: {ride[5]} | "
                    f"Driver decision: {ride[7]} | Time: {ride[6]}")
            ttk.Label(frame, text=text).pack(side='left')

            # allow cancel only if active and not already cancelled
            if ride[8] == 'active' and ride[5] == 'assigned':
                ttk.Button(frame, text="❌ Cancel",
                           command=lambda r_id=ride[0], w=view_win: self.customer_cancel_ride(r_id, w),
                           style='Cancel.TButton').pack(side='right')

    def customer_cancel_ride(self, ride_id, view_win):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor
        c = conn.cursor()
        c.execute("UPDATE rides SET customer_status='cancelled_by_customer', status='cancelled' WHERE id=?",
                  (ride_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Ride cancelled")
        view_win.destroy()
        self.view_customer_rides()

    def driver_dashboard(self):
        ttk.Button(self.root, text="📋 View My Rides",
                   command=self.view_driver_rides, style='View.TButton').pack(pady=10)

    def view_driver_rides(self):
        view_win = tk.Toplevel(self.root)
        view_win.title("My Rides")
        view_win.geometry("700x500")
        view_win.configure(bg='#E6F7FF')

        canvas = tk.Canvas(view_win, bg='#E6F7FF')
        scrollbar = tk.Scrollbar(view_win, orient="vertical",
                                 command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#E6F7FF')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM rides WHERE driver=?", (self.current_user['username'],))
        rides = c.fetchall()
        conn.close()

        style = ttk.Style()
        style.configure('Accept.TButton', background='#4CAF50',
                        foreground='white', font=('Arial', 12, 'bold'))
        style.configure('DCancel.TButton', background='#F44336',
                        foreground='white', font=('Arial', 12, 'bold'))

        for ride in rides:
            frame = tk.Frame(scrollable_frame, bg='#E6F7FF')
            frame.pack(fill='x', pady=5)
            text = (f"ID: {ride[0]} | Customer: {ride[1]} | Pickup: {ride[2]} | "
                    f"Drop-off: {ride[3]} | Status: {ride[5]} | "
                    f"Driver decision: {ride[7]} | Customer status: {ride[8]} | Time: {ride[6]}")
            ttk.Label(frame, text=text).pack(side='left')

            # driver can act only when pending and customer still active
            if ride[7] == 'pending' and ride[8] == 'active':
                ttk.Button(frame, text="✅ Accept",
                           command=lambda r_id=ride[0], w=view_win: self.driver_accept_ride(r_id, w),
                           style='Accept.TButton').pack(side='right')
                ttk.Button(frame, text="❌ Cancel",
                           command=lambda r_id=ride[0], w=view_win: self.driver_cancel_ride(r_id, w),
                           style='DCancel.TButton').pack(side='right')

    def driver_accept_ride(self, ride_id, view_win):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("UPDATE rides SET driver_decision='accepted', status='accepted' WHERE id=?",
                  (ride_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Ride accepted")
        view_win.destroy()
        self.view_driver_rides()

    def driver_cancel_ride(self, ride_id, view_win):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("UPDATE rides SET driver_decision='cancelled_by_driver', status='cancelled' WHERE id=?",
                  (ride_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Ride cancelled by driver")
        view_win.destroy()
        self.view_driver_rides()

    def admin_dashboard(self):
        ttk.Button(self.root, text="📊 View All Rides",
                   command=self.view_all_rides, style='Book.TButton').pack(pady=10)
        ttk.Button(self.root, text="👥 View All Users",
                   command=self.view_users, style='View.TButton').pack(pady=10)

    def view_all_rides(self):
        view_win = tk.Toplevel(self.root)
        view_win.title("All Rides")
        view_win.geometry("800x600")
        view_win.configure(bg='#E6F7FF')

        canvas = tk.Canvas(view_win, bg='#E6F7FF')
        scrollbar = tk.Scrollbar(view_win, orient="vertical",
                                 command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#E6F7FF')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM rides")
        rides = c.fetchall()
        conn.close()

        for ride in rides:
            text = (f"ID: {ride[0]} | Customer: {ride[1]} | Driver: {ride[4]} | "
                    f"Pickup: {ride[2]} | Drop-off: {ride[3]} | Status: {ride[5]} | "
                    f"Driver decision: {ride[7]} | Customer status: {ride[8]} | Time: {ride[6]}")
            ttk.Label(scrollable_frame, text=text).pack(fill='x', pady=5)

    def view_users(self):
        view_win = tk.Toplevel(self.root)
        view_win.title("All Users")
        view_win.geometry("600x500")
        view_win.configure(bg='#E6F7FF')

        canvas = tk.Canvas(view_win, bg='#E6F7FF')
        scrollbar = tk.Scrollbar(view_win, orient="vertical",
                                 command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#E6F7FF')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT username, role FROM users")
        users = c.fetchall()
        conn.close()

        for user in users:
            ttk.Label(scrollable_frame,
                      text=f"Username: {user[0]} | Role: {user[1]}").pack(fill='x', pady=5)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Taxi Booking System")
    root.geometry("700x500")
    app = TaxiApp(root)
    root.mainloop()
