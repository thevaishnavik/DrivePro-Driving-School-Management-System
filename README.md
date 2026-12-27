# DrivePro – Driving School Management System

A web-based Driving School Management System developed using Python and Django. DrivePro helps manage students, instructors, driving courses, vehicles, lesson bookings, attendance, payments, and reports through role-based dashboards.

## Project Overview

DrivePro is designed to simplify the daily operations of a driving school by providing a centralized platform for administrators, instructors, and students.

## Technologies Used

**Backend**
- Python
- Django 5.2.20
- MySQL

**Frontend**
- HTML5
- CSS3
- Bootstrap 5.3.3
- JavaScript
- Chart.js

**Libraries**
- PyMySQL
- python-decouple
- xhtml2pdf
- openpyxl

## Main Features

### Admin
- Admin dashboard with statistics and analytics
- Student management (Add, View, Edit, Delete)
- Instructor management
- Driving course management
- Vehicle management
- Booking management
- Course enrollment management
- Payment management
- Attendance management
- Student progress tracking
- General reports and payment reports
- PDF report generation
- Excel export

### Instructor
- Instructor dashboard
- View assigned students
- View scheduled driving lessons
- View lesson details
- Mark student attendance

### Student
- Student registration and login
- Student dashboard
- View available driving courses
- View booking details
- View learning progress
- View attendance and payment information
- View notifications

## Project Structure

```text
DrivePro/
│
├── accounts/
├── attendance/
├── bookings/
├── courses/
├── dashboard/
├── driving_school/
├── instructors/
├── payments/
├── students/
├── vehicles/
│
├── static/
├── templates/
│
├── manage.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/thevaishnavik/DrivePro-Driving-School-Management-System.git
```

### 2. Navigate to the project folder

```bash
cd DrivePro-Driving-School-Management-System
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the same folder as `manage.py`.

Use `.env.example` as a reference and provide your own database credentials and Django secret key.

### 6. Create the MySQL database

Create a MySQL database named `driving_school`, or use another name and update your `.env` file accordingly.

### 7. Apply migrations

```bash
python manage.py migrate
```

### 8. Create an administrator account

```bash
python manage.py createsuperuser
```

### 9. Run the development server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Environment Variables

The application uses environment variables to protect sensitive configuration.

Required variables:

- `SECRET_KEY`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

Never upload your actual `.env` file or database credentials to GitHub.

## Future Improvements

- Online payment gateway integration
- Email and SMS notifications
- Advanced scheduling and booking features
- Enhanced reporting and analytics

## Author

**Vaishnavi**

GitHub: https://github.com/thevaishnavik

## License

This project is available for educational and portfolio purposes.


## Application Screenshots

### Home Page

![DrivePro Home Page](screenshots/home.png)

### Admin Dashboard

![DrivePro Admin Dashboard](screenshots/admin-dashboard.png)

### Student Dashboard

![DrivePro Student Dashboard](screenshots/student-dashboard.png)

### Instructor Dashboard

![DrivePro Instructor Dashboard](screenshots/instructor-dashboard.png)

### Student Management

![DrivePro Student Management](screenshots/student-management.png)

### Instructor Management

![DrivePro Instructor Management](screenshots/instructor-management.png)

### Course Management

![DrivePro Course Management](screenshots/course-management.png)

### Vehicle Management

![DrivePro Vehicle Management](screenshots/vehicle-management.png)

### Booking Management

![DrivePro Booking Management](screenshots/booking-management.png)

### Enrollment Management

![DrivePro Enrollment Management](screenshots/enrollment-management.png)

### Attendance Management

![DrivePro Attendance Management](screenshots/attendance-management.png)

### Payment Management

![DrivePro Payment Management](screenshots/payment-management.png)

### Student Progress

![DrivePro Student Progress](screenshots/student-progress.png)