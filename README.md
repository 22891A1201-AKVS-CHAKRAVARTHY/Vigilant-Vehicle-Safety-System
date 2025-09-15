# Vigilant Vehicle Safety System

A real-time vehicle safety alert system using computer vision and SMS notifications. The application captures vehicle images, recognizes license plates, and sends alerts to registered owners for safety issues.

## Features

- **Camera Integration:** Capture vehicle images using a webcam.
- **License Plate Recognition:** Uses Plate Recognizer API to detect license plates.
- **Owner Registration:** Register vehicle owners with license and phone number.
- **SMS Alerts:** Sends safety alerts via SMS Chef API for detected issues.
- **Database Integration:** Stores and retrieves owner details using MySQL.

## APIs Used

### 1. Plate Recognizer API

- **Purpose:** Automatically detects and reads license plates from vehicle images.
- **Endpoint:** `https://api.platerecognizer.com/v1/plate-reader/`
- **Authentication:** Requires an API token set as the environment variable `Plate_Recogniser_API_Token`.
- **Usage:**  
  The app sends a POST request with the processed vehicle image and region info. The API returns detected license plate text.
- **Integration Example:**
  ```python
  response = requests.post(
      'https://api.platerecognizer.com/v1/plate-reader/',
      data=dict(regions=["in"]),
      files=dict(upload=fp),
      headers={'Authorization': 'Token {}'.format(token)}
  )
  ```

### 2. SMS Chef API

- **Purpose:** Sends SMS alerts to vehicle owners about detected safety issues.
- **Endpoint:** `https://www.cloud.smschef.com/api/send/sms`
- **Authentication:** Requires API key (`SMS CHEF API KEY`) and device unique ID (`SMS CHEF DEVICE UNIQUE ID`) as environment variables.
- **Usage:**  
  The app sends a POST request with message details, phone number, and authentication info. The API delivers the SMS to the specified number.
- **Integration Example:**
  ```python
  message_dict = {
      "secret": apiSecret,
      "mode": "devices",
      "device": device_id,
      "sim": 1,
      "priority": 1,
      "phone": phone_num,
      "message": message
  }
  response = requests.post(url="https://www.cloud.smschef.com/api/send/sms", params=message_dict).json()
  ```

### 3. MySQL Database

- **Purpose:** Stores registered vehicle owner details (name, license number, phone number).
- **Connection:** Uses `mysql.connector` with credentials from the environment variable `MySQL DataBase Password`.
- **Usage:**  
  The app queries the database to fetch the phone number for a recognized license plate and to register new owners.

## Requirements

Install dependencies using:

```sh
pip install -r requirements.txt
```

Required modules:
- opencv-python
- pillow
- requests
- mysql-connector-python

## Setup

1. **MySQL Database:**  
   Create a database named `Vehicle License Plate Details` with a table `License Plate Details`:

   ```sql
   CREATE DATABASE `Vehicle License Plate Details`;
   USE `Vehicle License Plate Details`;
   CREATE TABLE `License Plate Details` (
     Name VARCHAR(100),
     License_Number VARCHAR(20) PRIMARY KEY,
     Phone_Number VARCHAR(20)
   );
   ```

2. **Environment Variables:**  
   Set the following environment variables:
   - `Plate_Recogniser_API_Token`
   - `MySQL DataBase Password`
   - `SMS CHEF API KEY`
   - `SMS CHEF DEVICE UNIQUE ID`

3. **Assets:**  
   Place your logo/image as `vvss.png` in the project root.

## Usage

Run the main application:

```sh
python main_app.py
```

- Click **Open Camera** to capture a vehicle image and recognize the license plate.
- Click **Register** to add a new vehicle owner to the database.
- Alerts are sent via SMS for selected safety issues.

## File Structure

- [`main_app.py`](main_app.py): Main GUI and application logic.
- [`register_window.py`](register_window.py): Registration window for new owners.
- [`requirements.txt`](requirements.txt): Python dependencies.
- [`assets/`](assets/): Stores processed images.
- [`vvss.png`](vvss.png): Logo/image for GUI.

## License

This project is for educational purposes.