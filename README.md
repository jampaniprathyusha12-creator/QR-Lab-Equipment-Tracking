# QR-Based Campus Laboratory Equipment Tracking System

## Project Overview

The QR-Based Campus Laboratory Equipment Tracking System is a web application designed to manage and track laboratory equipment using QR codes.

It helps laboratory administrators register equipment, monitor availability, record usage, and maintain maintenance history. Each registered equipment item receives a unique QR code that opens its details page when scanned.

## Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python Flask
- **Database:** SQLite
- **QR Code Generation:** Python qrcode library
- **QR Code Scanning:** html5-qrcode

## Features

- Register laboratory equipment with unique equipment codes.
- Generate individual QR codes for registered equipment.
- Scan QR codes to open equipment details.
- Track equipment availability and usage status.
- Record equipment usage history.
- Maintain equipment maintenance records.
- Search equipment by name, code, or location.
- Filter equipment by category and status.
- View dashboard statistics.

## Project Structure

```text
QR-Lab-Equipment-Tracking/
├── database/
│   └── db.py
├── qrcodes/
├── screenshots/
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── scanner.js
├── templates/
│   ├── index.html
│   ├── add_equipment.html
│   ├── equipment_details.html
│   └── scan_qr.html
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd QR-Lab-Equipment-Tracking
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Initialize the Database

```bash
python database/db.py
```

### 6. Run the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Database Design

The application uses three SQLite tables:

- **equipment:** Stores equipment details, location, category, and status.
- **usage_history:** Stores equipment usage records.
- **maintenance:** Stores maintenance activities, dates, descriptions, and costs.

## Testing

The application was tested using sample laboratory equipment records. Testing included equipment registration, QR code generation, QR scanning, status updates, usage history, maintenance records, dashboard search, and database verification.

## Author

Interested in Artificial Intelligence, Machine Learning, Python, and full-stack application development.

This project demonstrates the practical implementation of QR-based equipment tracking using Python Flask and SQLite.
