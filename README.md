# Bank-Managment-System
# MyBank Management System

## Project Description

MyBank is a Python-based Bank Management System developed using Flask and SQLite. It is a web application that allows users to manage their bank accounts and perform basic banking operations through a simple interface.

The project focuses on understanding Python web development, database connectivity, user authentication, and CRUD operations.

## Tech Stack

- **Programming Language:** Python
- **Framework:** Flask
- **Frontend:** HTML, CSS
- **Database:** SQLite
- **Tools:** VS Code, Git, GitHub

## Features

- **User Registration:** New users can create an account.
- **User Login & Logout:** Secure authentication using password hashing.
- **Multiple Bank Accounts:** Users can open and manage multiple accounts.
- **Account Switching:** Switch between available bank accounts.
- **Deposit Money:** Add money to an account.
- **Withdraw Money:** Withdraw money with balance validation.
- **Money Transfer:** Transfer money between your own accounts.
- **Transaction History:** View previous transactions.
- **Transaction Search:** Search and filter transactions.
- **Account Information:** View account holder name, account type, and available balance.
- **User-wise Data Management:** Each user can access their own account data.

## Project Structure

```text
MyBank-Management-System/
│
├── app.py
├── bank.db
├── check_db.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   └── signup.html
│
└── static/
    └── style.css
```

## Prerequisites

Make sure you have installed:

- Python 3.x
- VS Code (or any Python IDE)
- pip (Python package manager)

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY-NAME.git
```

### 2. Navigate to the Project Directory

```bash
cd YOUR-REPOSITORY-NAME
```

### 3. Install Required Package

```bash
pip install flask
```

### 4. Run the Application

```bash
py app.py
```

### 5. Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

Register a new user and start using the application.

## Database

The project uses SQLite to store:

- User details
- Bank account information
- Transaction records
- User-account relationships

The database is managed using Python's SQLite3 module.

## Screenshots

Add your project screenshots here.

Example:

```markdown
![Login Page](screenshots/login.png)

![Dashboard](screenshots/dashboard.png)

![Transaction History](screenshots/transactions.png)
```

## Learning Outcomes

Through this project, I learned:

- Python Flask web development
- SQLite database connectivity
- User authentication and password hashing
- CRUD operations
- HTML and CSS integration
- Managing user-specific data
- Building a functional web application

## Future Improvements

- Improve dashboard design
- Add downloadable transaction statements
- Add advanced reporting features
- Improve database security and validation

## Disclaimer

This project is developed for educational and learning purposes only. It is a demonstration of basic banking operations and is not intended for real financial transactions.

## Author

**Madhavika Subhash Nale**

GitHub\:nalemadhavika29-commits

-

\
