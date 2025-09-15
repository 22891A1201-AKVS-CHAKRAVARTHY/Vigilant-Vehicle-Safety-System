import tkinter as tk
from tkinter import messagebox
import os
import mysql.connector

class RegisterWindow:
    def __init__(self, master):
        self.master = master
        self.master.title("Register Vehicle")
        self.master.geometry('500x350')
        
        tk.Label(master, text="Please enter the following details:").pack(pady=1)
        
        tk.Label(master, text="Name of the Owner").pack(pady=5)
        self.name_var = tk.StringVar()
        tk.Entry(master, textvariable=self.name_var).pack(pady=5)

        tk.Label(master, text="License Number").pack(pady=5)
        self.license_var = tk.StringVar()
        tk.Entry(master, textvariable=self.license_var).pack(pady=5)

        tk.Label(master, text="Phone Number").pack(pady=5)
        self.phone_var = tk.StringVar()
        tk.Entry(master, textvariable=self.phone_var).pack(pady=5)
        tk.Label(master, text="PLEASE ADD YOUR COUNTRY CODE (E.g. India: +91, Japan: +81)").pack(pady=5)

        tk.Button(master, text="Submit", command=self.save_registration).pack(pady=20)

    def save_registration(self):
        name = self.name_var.get()
        license_number = self.license_var.get()
        phone_number = self.phone_var.get()

        if not name or not license_number or not phone_number:
            messagebox.showerror("Error", "All fields are required.")
            return

        bd_password = os.getenv('MySQL DataBase Password')

        try:
            control = mysql.connector.connect(
                host='localhost',
                user='root',
                password=bd_password,
                database='Vehicle License Plate Details'
            )
            mycursor = control.cursor()
            query = "INSERT INTO `License Plate Details` (Name, License_Number, Phone_Number) VALUES (%s, %s, %s)"
            mycursor.execute(query, (name, license_number, phone_number))
            control.commit()
            mycursor.close()
            control.close()
            messagebox.showinfo("Success", "Registration successful!")
        except mysql.connector.Error as e:
            messagebox.showerror("Error", f"Database connection failed: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save registration: {e}")