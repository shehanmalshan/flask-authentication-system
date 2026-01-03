# Flask Authentication & User Management System

This project is a simple authentication and user management system built using **Flask**.  
I developed this project to understand how real-world login systems work, including password security, role-based access, and email-based password recovery.

The application allows users to register, log in, reset their password using OTP, and access different dashboards based on their role.

---

# Features

- User registration with role selection
- Secure login using hashed passwords
- OTP-based password reset via email
- Role-based access (User / Admin)
- Admin dashboard to view registered users
- Session-based authentication
- Responsive UI using Bootstrap

---

# Technologies Used

- Python
- Flask
- Flask-Login
- Flask-SQLAlchemy
- SQLite
- Bootstrap 5
- SMTP (Gmail)

---

# Project Structure

flask-authentication-system/
│
├── app.py (Main Flask application)
├── requirements.txt (Project dependencies)
├── users.db SQLite database (created automatically)
├── README.md Project documentation
│
├── static/
│ └── logo.jpg
│
├── screenshots/
│ ├── register.png
│ ├── login.png
└── error.png
