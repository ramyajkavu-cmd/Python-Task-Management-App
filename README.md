
# Python Task Management Application

## Project Overview
The Task Management Application is a web-based application developed using Python and Flask. It helps users manage their daily tasks by allowing them to create, update, delete, search, filter, and track tasks efficiently.

## Technologies Used
- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML
- CSS
- Bootstrap (if used)
- JavaScript (if used)

## Features

- Add new tasks
- Edit existing tasks
- Delete tasks
- Mark tasks as completed
- Search tasks by title
- Filter tasks by status, priority, and category
- Manage task due dates
- Identify overdue tasks
- Sort tasks by due date and priority
- Pagination for task listing
- Dashboard displaying task statistics
- Task activity tracking (if implemented)

## Project Structure

TaskManagementApp/
│
├── app.py
├── templates/
├── static/
├── migrations/
├── requirements.txt
├── .gitignore
└── README.md

## Installation and Setup

### 1. Clone the repository

git clone https://github.com/ramyajkavu-cmd/Python-Task-Management-App.git

### 2. Navigate to the project directory

cd Python-Task-Management-App

### 3. Create a virtual environment

python -m venv venv

### 4. Activate the virtual environment

Windows:

venv\Scripts\activate

### 5. Install dependencies

pip install -r requirements.txt

### 6. Run the application

python app.py

### 7. Open in browser

http://127.0.0.1:5000/

## Database
SQLite is used as the database, and Flask-SQLAlchemy is used for database operations and ORM-based interaction.

## Author
Ramya
