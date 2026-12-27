
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import os

DB_NAME = "student_management_final.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

def setup_database():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                reg_no TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                year TEXT,
                email TEXT,
                phone TEXT,
                address TEXT
            )
        """)

setup_database()

root = tk.Tk()
root.title("Student Management System")
root.geometry("1100x750")
root.minsize(900, 650)
root.configure(bg="#EFF4FA")

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=28, font=("Arial", 10))
style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

current_user = "admin"

def clear_fields():
    for entry in entries.values():
        entry.delete(0, tk.END)
    tree.selection_remove(tree.selection())

def get_values():
    return {key: entry.get().strip() for key, entry in entries.items()}

def validate(data):
    if not data["reg_no"] or not data["name"] or not data["department"]:
        messagebox.showwarning(
            "Missing Details",
            "Register Number, Name and Department are required."
        )
        return False
    return True

def load_students():
    tree.delete(*tree.get_children())
    with connect_db() as conn:
        rows = conn.execute("""
            SELECT reg_no, name, department, year, email, phone, address
            FROM students ORDER BY name
        """).fetchall()

    for row in rows:
        tree.insert("", tk.END, values=row)

    count_label.config(text=f"Total Students: {len(rows)}")

def add_student():
    data = get_values()
    if not validate(data):
        return

    try:
        with connect_db() as conn:
            conn.execute("""
                INSERT INTO students
                (reg_no, name, department, year, email, phone, address)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, tuple(data.values()))

        messagebox.showinfo("Success", "Student added successfully!")
        clear_fields()
        load_students()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Register Number already exists.")

def select_student(event=None):
    selected = tree.selection()
    if not selected:
        return

    values = tree.item(selected[0], "values")
    for key, value in zip(entries.keys(), values):
        entries[key].delete(0, tk.END)
        entries[key].insert(0, value)

def update_student():
    data = get_values()
    if not validate(data):
        return

    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select", "Select a student from the table first.")
        return

    old_reg = tree.item(selected[0], "values")[0]

    try:
        with connect_db() as conn:
            conn.execute("""
                UPDATE students
                SET reg_no=?, name=?, department=?, year=?,
                    email=?, phone=?, address=?
                WHERE reg_no=?
            """, (*data.values(), old_reg))

        messagebox.showinfo("Success", "Student updated successfully!")
        clear_fields()
        load_students()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "That Register Number already exists.")

def delete_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select", "Select a student from the table first.")
        return

    reg_no = tree.item(selected[0], "values")[0]

    if messagebox.askyesno("Confirm", "Delete this student record?"):
        with connect_db() as conn:
            conn.execute("DELETE FROM students WHERE reg_no=?", (reg_no,))
        clear_fields()
        load_students()
        messagebox.showinfo("Deleted", "Student deleted successfully.")

def search_student():
    keyword = search_entry.get().strip()
    tree.delete(*tree.get_children())

    with connect_db() as conn:
        rows = conn.execute("""
            SELECT reg_no, name, department, year, email, phone, address
            FROM students
            WHERE reg_no LIKE ? OR name LIKE ?
            ORDER BY name
        """, (f"%{keyword}%", f"%{keyword}%")).fetchall()

    for row in rows:
        tree.insert("", tk.END, values=row)

    count_label.config(text=f"Search Results: {len(rows)}")

def show_all():
    search_entry.delete(0, tk.END)
    load_students()

def export_csv():
    with connect_db() as conn:
        rows = conn.execute("""
            SELECT reg_no, name, department, year, email, phone, address
            FROM students ORDER BY name
        """).fetchall()

    if not rows:
        messagebox.showinfo("Export", "No student records to export.")
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        initialfile="student_records.csv"
    )
    if not path:
        return

    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(entries.keys())
        writer.writerows(rows)

    messagebox.showinfo("Export", "CSV exported successfully!")

def logout():
    dashboard.destroy()
    show_login()

def close_application():
    root.destroy()

def open_dashboard():
    global dashboard, entries, tree, count_label, search_entry

    dashboard = tk.Frame(root, bg="#EFF4FA")
    dashboard.pack(fill="both", expand=True)

    header = tk.Frame(dashboard, bg="#173B67", height=65)
    header.pack(fill="x")

    tk.Label(
        header, text="STUDENT MANAGEMENT SYSTEM",
        font=("Arial", 19, "bold"),
        bg="#173B67", fg="white"
    ).pack(side="left", padx=20, pady=15)

    tk.Button(
        header, text="Logout", command=logout,
        bg="#D9534F", fg="white", font=("Arial", 10, "bold")
    ).pack(side="right", padx=20, pady=15)

    content = tk.Frame(dashboard, bg="#EFF4FA", padx=20, pady=15)
    content.pack(fill="both", expand=True)

    count_label = tk.Label(
        content, text="Total Students: 0",
        bg="#EFF4FA", fg="#173B67",
        font=("Arial", 12, "bold")
    )
    count_label.pack(anchor="w", pady=5)

    form = tk.LabelFrame(
        content, text="Student Details",
        bg="white", fg="#173B67",
        font=("Arial", 11, "bold"), padx=12, pady=10
    )
    form.pack(fill="x", pady=8)

    entries = {}
    fields = [
        ("Register Number", "reg_no"),
        ("Student Name", "name"),
        ("Department", "department"),
        ("Year", "year"),
        ("Email", "email"),
        ("Phone", "phone"),
        ("Address", "address")
    ]

    for i, (label, key) in enumerate(fields):
        row, col = divmod(i, 4)
        tk.Label(
            form, text=label, bg="white",
            font=("Arial", 9, "bold")
        ).grid(row=row*2, column=col, sticky="w", padx=8, pady=(5, 1))

        entry = tk.Entry(form, font=("Arial", 10), width=24)
        entry.grid(row=row*2+1, column=col, padx=8, pady=4, sticky="ew")
        entries[key] = entry

    for col in range(4):
        form.grid_columnconfigure(col, weight=1)

    buttons = tk.Frame(content, bg="#EFF4FA")
    buttons.pack(fill="x", pady=8)

    button_specs = [
        ("Add Student", add_student, "#247A50"),
        ("Select and Update", update_student, "#2869A6"),
        ("Select and Delete", delete_student, "#B84242"),
        ("View All", show_all, "#405B80"),
        ("Clear", clear_fields, "#68788A"),
        ("Export CSV", export_csv, "#6B579C"),
        ("Close App", close_application, "#444444")
    ]

    for i, (label, command, color) in enumerate(button_specs):
        tk.Button(
            buttons, text=label, command=command,
            bg=color, fg="white", activeforeground="white",
            font=("Arial", 9, "bold"), padx=8, pady=8
        ).grid(row=i//4, column=i%4, padx=4, pady=4, sticky="ew")

    for col in range(4):
        buttons.grid_columnconfigure(col, weight=1)

    search_frame = tk.Frame(content, bg="#EFF4FA")
    search_frame.pack(fill="x", pady=8)

    tk.Label(
        search_frame, text="Search Name / Register Number:",
        bg="#EFF4FA", font=("Arial", 10, "bold")
    ).pack(side="left", padx=5)

    search_entry = tk.Entry(search_frame, font=("Arial", 10), width=25)
    search_entry.pack(side="left", padx=5)

    tk.Button(
        search_frame, text="Search", command=search_student,
        bg="#247A9B", fg="white", padx=12
    ).pack(side="left", padx=5)

    tk.Button(
        search_frame, text="Refresh / Show All", command=show_all,
        bg="#405B80", fg="white", padx=12
    ).pack(side="left", padx=5)

    table_frame = tk.Frame(content)
    table_frame.pack(fill="both", expand=True, pady=8)

    columns = (
        "reg_no", "name", "department", "year",
        "email", "phone", "address"
    )

    tree = ttk.Treeview(
        table_frame, columns=columns,
        show="headings", selectmode="browse"
    )

    headings = [
        "Register Number", "Student Name", "Department",
        "Year", "Email", "Phone", "Address"
    ]

    widths = [120, 150, 130, 65, 180, 110, 180]

    for col, heading, width in zip(columns, headings, widths):
        tree.heading(col, text=heading)
        tree.column(col, width=width, minwidth=70)

    y_scroll = ttk.Scrollbar(
        table_frame, orient="vertical", command=tree.yview
    )
    x_scroll = ttk.Scrollbar(
        table_frame, orient="horizontal", command=tree.xview
    )

    tree.configure(
        yscrollcommand=y_scroll.set,
        xscrollcommand=x_scroll.set
    )

    tree.grid(row=0, column=0, sticky="nsew")
    y_scroll.grid(row=0, column=1, sticky="ns")
    x_scroll.grid(row=1, column=0, sticky="ew")

    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)

    tree.bind("<<TreeviewSelect>>", select_student)

    load_students()

def show_login():
    for widget in root.winfo_children():
        widget.destroy()

    login = tk.Frame(root, bg="#EFF4FA")
    login.pack(fill="both", expand=True)

    box = tk.Frame(login, bg="white", padx=35, pady=30)
    box.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(
        box, text="STUDENT MANAGEMENT SYSTEM",
        bg="white", fg="#173B67",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    tk.Label(box, text="Username", bg="white").pack(anchor="w")
    username = tk.Entry(box, font=("Arial", 11))
    username.pack(pady=5)

    tk.Label(box, text="Password", bg="white").pack(anchor="w")
    password = tk.Entry(box, show="*", font=("Arial", 11))
    password.pack(pady=5)

    def login_action():
        if username.get() == "admin" and password.get() == "admin123":
            login.destroy()
            open_dashboard()
        else:
            messagebox.showerror("Login Failed", "Incorrect username or password.")

    tk.Button(
        box, text="Login", command=login_action,
        bg="#173B67", fg="white",
        font=("Arial", 11, "bold"), width=18, pady=7
    ).pack(pady=18)

show_login()
root.mainloop()
