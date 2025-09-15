import cv2
import requests
from PIL import Image, ImageTk
import os
import mysql.connector
import tkinter as tk
from tkinter import messagebox
from tkinter import simpledialog
from register_window import RegisterWindow

class VehicleAlertSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Vigilante Vehicle Safety Solution")
        self.assets_dir = 'assets'
        os.makedirs(self.assets_dir, exist_ok=True)
        self.image_path = './vvss.png'
        self.original_image = Image.open(self.image_path)
        self.image = self.original_image.resize((850, 400), Image.LANCZOS)
        self.image = ImageTk.PhotoImage(self.image)
        self.image_label = tk.Label(root, image=self.image, bg="white")
        self.image_label.pack(pady=10)
        self.capture_button = tk.Button(root, text="Open Camera", command=self.open_camera)
        self.capture_button.pack(pady=10)
        self.register_button = tk.Button(root, text="Register", command=self.open_register_window)
        self.register_button.pack(pady=10)

    def open_camera(self):
        self.camera_window = tk.Toplevel(self.root)
        self.camera_window.title("Camera")
        self.video_label = tk.Label(self.camera_window)
        self.video_label.pack()
        self.capture_btn = tk.Button(self.camera_window, text="Capture Image", command=self.capture_image)
        self.capture_btn.pack(side=tk.RIGHT, padx=100, pady=10)
        self.close_btn = tk.Button(self.camera_window, text="Close Camera", command=self.close_camera)
        self.close_btn.pack(side=tk.LEFT, padx=100, pady=10)
        self.cap = cv2.VideoCapture(0)
        self.update_frame()

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            self.photo = ImageTk.PhotoImage(image=Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
            self.video_label.config(image=self.photo)
            self.video_label.image = self.photo
        self.camera_window.after(10, self.update_frame)

    def capture_image(self):
        ret, frame = self.cap.read()
        if ret:
            img_name = os.path.join(self.assets_dir, "vehicle.jpeg")
            cv2.imwrite(img_name, frame)
            with Image.open(img_name) as img:
                img.thumbnail((1024, 768), Image.LANCZOS)
                new_file_name = os.path.join(self.assets_dir, 'processed_vehicle_image.jpeg')
                img.save(new_file_name, quality=20)
            os.remove(img_name)
            self.close_camera()
            self.handle_recognition()
        else:
            messagebox.showerror("Error", "Failed to capture image.")

    def close_camera(self):
        self.cap.release()
        self.camera_window.destroy()

    def recognize_license_plate(self):
        regions = ["in"]
        token = os.getenv('Plate_Recogniser_API_Token')
        try:
            with open(os.path.join(self.assets_dir, 'processed_vehicle_image.jpeg'), 'rb') as fp:
                response = requests.post(
                    'https://api.platerecognizer.com/v1/plate-reader/',
                    data=dict(regions=regions),
                    files=dict(upload=fp),
                    headers={'Authorization': 'Token {}'.format(token)}
                )
            result = (response.json()['results'][0]['plate']).upper()
            return result
        except Exception as e:
            messagebox.showerror("Error", f"Failed to recognize license plate: {e}")
            return None

    def handle_recognition(self):
        recognized_plate = self.recognize_license_plate()
        if recognized_plate:
            self.confirm_plate_number(recognized_plate)
        else:
            self.prompt_for_license_number()

    def confirm_plate_number(self, plate_number):
        confirm_window = tk.Toplevel(self.root)
        confirm_window.title("Confirm License Plate")
        img = Image.open(os.path.join(self.assets_dir, 'processed_vehicle_image.jpeg'))
        img.thumbnail((500, 400), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        image_label = tk.Label(confirm_window, image=photo)
        image_label.image = photo
        image_label.pack(pady=10)
        prompt_label = tk.Label(confirm_window, text=f"Detected License Plate: {plate_number}\nIs this correct?")
        prompt_label.pack(pady=5)
        button_frame = tk.Frame(confirm_window)
        button_frame.pack(pady=5)
        yes_button = tk.Button(button_frame, text="Yes", command=lambda: self.on_plate_confirm(confirm_window, plate_number, True))
        yes_button.pack(side=tk.LEFT, padx=10)
        no_button = tk.Button(button_frame, text="No", command=lambda: self.on_plate_confirm(confirm_window, plate_number, False))
        no_button.pack(side=tk.RIGHT, padx=10)

    def on_plate_confirm(self, window, plate_number, is_correct):
        window.destroy()
        if is_correct:
            self.fetch_phone_number_or_prompt(plate_number)
        else:
            self.prompt_for_license_number()

    def fetch_phone_number_or_prompt(self, license_no):
        phone_num = self.fetch_phone_number(license_no)
        if phone_num:
            self.send_alert(phone_num)
        else:
            self.prompt_for_license_number()

    def prompt_for_license_number(self):
        image_window = tk.Toplevel(self.root)
        image_window.title("Enter License Number")
        img = Image.open(os.path.join(self.assets_dir, 'processed_vehicle_image.jpeg'))
        img.thumbnail((500, 400), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        image_label = tk.Label(image_window, image=photo)
        image_label.image = photo
        image_label.pack(pady=10)
        self.license_number_var = tk.StringVar()
        entry_label = tk.Label(image_window, text="Enter the correct license number:")
        entry_label.pack(pady=5)
        license_entry = tk.Entry(image_window, textvariable=self.license_number_var)
        license_entry.pack(pady=5)
        submit_button = tk.Button(image_window, text="Submit", command=lambda: self.submit_license_number(image_window))
        submit_button.pack(pady=10)

    def submit_license_number(self, window):
        license_number = self.license_number_var.get().upper()
        if license_number:
            phone_num = self.fetch_phone_number(license_number)
            if phone_num:
                self.send_alert(phone_num)
            else:
                messagebox.showerror("Error", "License number not found in the database.")
            os.remove(os.path.join(self.assets_dir, 'processed_vehicle_image.jpeg'))
            window.destroy()
        else:
            messagebox.showerror("Error", "No license number entered.")

    def fetch_phone_number(self, license_no):
        bd_password = os.getenv('MySQL DataBase Password')
        try:
            control = mysql.connector.connect(
                host='localhost',
                user='root',
                password=bd_password,
                database='Vehicle License Plate Details'
            )
            mycursor = control.cursor()
            query = "SELECT Phone_Number FROM `License Plate Details` WHERE License_Number = %s"
            mycursor.execute(query, (license_no,))
            phone_num = mycursor.fetchone()
            mycursor.close()
            control.close()
            if phone_num:
                return phone_num[0]
            else:
                return None
        except mysql.connector.Error as e:
            messagebox.showerror("Error", f"Database connection failed: {e}")
            self.root.destroy()
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
            self.root.destroy()
            return None

    def send_alert(self, phone_num):
        while True:
            reason = simpledialog.askstring("Input", "What's the issue?\n1) Door alert\n2) Tire cloth\n3) Fuel leak\n4) Goods drop")
            if reason not in ["1", "2", "3", "4"]:
                messagebox.showerror("Error", "Please, select a valid option.")
                continue
            message = ""
            if reason == "1":
                message = "Hey, your vehicle door isn't closed properly. Please check."
            elif reason == "2":
                message = "Hey, some cloth is tangled in your vehicle's tires. Please check."
            elif reason == "3":
                message = "Hey, fuel is leaking from your vehicle's tank. Please check."
            elif reason == "4":
                message = "Hey, some goods are falling from your vehicle. Please check."
            break
        apiSecret = os.getenv('SMS CHEF API KEY')
        device_id = os.getenv('SMS CHEF DEVICE UNIQUE ID')
        message_dict = {
            "secret": apiSecret,
            "mode": "devices",
            "device": device_id,
            "sim": 1,
            "priority": 1,
            "phone": phone_num,
            "message": message
        }
        try:
            response = requests.post(url="https://www.cloud.smschef.com/api/send/sms", params=message_dict).json()
            if response['status'] == 200:
                messagebox.showinfo("Info", "Alert sent successfully!")
            else:
                messagebox.showerror("Error", "Failed to send alert.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send alert: {e}")

    def open_register_window(self):
        register_window = tk.Toplevel(self.root)
        RegisterWindow(register_window)

def create_gui():
    root = tk.Tk()
    app = VehicleAlertSystem(root)
    root.mainloop()

if __name__ == "__main__":
    create_gui()