# Library Management System

A modern, web-based Library Management System built with **Python (Flask)** and **SQLite**. This application provides a streamlined interface for students to browse and borrow books, and for librarians to manage the catalog and track loans.

##  Features

### For Students
- **Unique Student ID:** Automatically generated upon registration (e.g., `STU-2024-0001`).
- **Browse by Category:** Intuitive folder-style catalog to browse books by genre (Fiction, History, Science, etc.).
- **Search Functionality:** Search for books by title, author, or unique book code.
- **Borrow & Return:** Easily borrow available books and return them when finished.
- **Personal Dashboard:** View currently borrowed books, exact due dates, and days remaining to avoid overdue fines.

### For Librarians
- **Unique Librarian ID:** Automatically generated upon registration (e.g., `LIB-2024-0001`).
- **Catalog Management:** Add new books to the system and assign them to specific categories.
- **Loan Management:** View a complete history of all active and returned books across the entire library.
- **Student Tracking:** See exactly which student (by ID and name) has borrowed a specific book and when it is due.
- **Overdue Alerts:** Visually distinct badges for active, returned, and overdue loans.

### Security & Design
- **Role-Based Access Control:** Students cannot access librarian management tools.
- **Secure Authentication:** Passwords are securely hashed using `werkzeug.security`.
- **Modern UI:** Clean, professional, and responsive design with a split-screen authentication page and a sleek sidebar layout.

---

## Tech Stack

- **Backend:** Python 3, Flask
- **Database:** SQLite 3 (via built-in `sqlite3` module)
- **Frontend:** HTML5, Jinja2 Templating, Vanilla CSS
- **Auth:** Session-based authentication with Werkzeug password hashing

---

##  Getting Started

Follow these steps to get the project running on your local machine.

### Prerequisites
Make sure you have **Python 3.8+** installed on your computer. You can check your version with:
```bash
python --version
