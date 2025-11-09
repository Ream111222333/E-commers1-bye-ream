# 🛒 E-Commers Web App

A simple e-commerce web application built with **Flask** (Python) that allows users to register, log in, and interact with an online shopping dashboard.  
Includes both **admin** and **user** functionality, database storage using SQLite, and front-end templates for a clean user interface.

---

## 📁 Project Structure

E-commers-ream/
│
├── app.py # Main Flask application
├── config.py # Configuration file (database paths, settings, etc.)
├── db_init.sql # SQL file for initializing database tables
├── users.db # SQLite database file
│
├── templates/ # HTML templates (served via Flask)
│ ├── index.html
│ ├── Login.html
│ ├── admin_dashboard.html
│ ├── admin_login.html
│ ├── message.html
│
│
├── static/ # Static files (CSS, JS, images)
│ └── css/
│ └── style.css
│
└── fooderbackend/ # (Optional backend folder, if used for additional logic)

---

## ⚙️ Features

- 👤 **User Authentication:** Login and registration system  
- 🧑‍💼 **Admin Dashboard:** Manage users, view messages, and handle backend data  
- 💬 **Messaging System:** Send and view messages between users or admin  
- 🗄️ **Database Integration:** SQLite database (`users.db`)  
- 🎨 **Frontend:** HTML + CSS templates for UI  
- 🧩 **Configurable:** Uses `config.py` for settings

---

## 🚀 Getting Started

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/yourusername/e-commers-ream.git
cd e-commers-ream

##Set Up the Environment

Create and activate a virtual environment:

python -m venv venv
source venv/bin/activate    # On macOS/Linux
venv\Scripts\activate       # On Windows
## Install Dependencies
pip install -r requirements.txt

## run app python

python app.py



## Screenshots (Optional)

## Author

Your Name
📧 your.email@example.com

🌐 GitHub 
https://github.com/Ream111222333/E-commers1-bye-ream.git

