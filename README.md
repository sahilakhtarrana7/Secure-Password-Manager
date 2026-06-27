# 🔐 VaultX — Secure Password Manager

A full-stack web-based password manager built with **Python Flask** and **AES-256 encryption**.  
Developed as a BCA 4th Semester project.

---

## 🚀 Features

- 🔐 **AES-256 Encryption** — All passwords encrypted before storing in database
- 🔑 **Bcrypt Hashing** — Master password never stored in plain text
- ⚡ **Password Generator** — Generate strong random passwords instantly
- 🔍 **Search** — Search saved passwords by site name
- 📋 **Copy to Clipboard** — Copy passwords securely with one click
- 👁 **Show/Hide Toggle** — View or hide passwords on demand
- 🗑 **Delete Passwords** — Remove saved entries anytime

---

## 🛠 Tech Stack

| Layer      | Technology         |
|------------|--------------------|
| Frontend   | HTML, CSS, JavaScript |
| Backend    | Python, Flask      |
| Database   | SQLite             |
| Encryption | AES-256 (Fernet)   |
| Hashing    | bcrypt (PBKDF2)    |

---

## 📁 Project Structure

```
secure-password-manager/
├── app.py                  ← Flask backend
├── requirements.txt        ← Python packages
├── passwords.db            ← SQLite database (auto created)
├── templates/
│   ├── login.html
│   ├── register.html
│   └── vault.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        ├── auth.js
        └── vault.js
```

---

## ⚙️ How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/secure-password-manager.git
cd secure-password-manager
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

---

## 🔒 Security Details

- Passwords are encrypted with **AES-256 (Fernet)** using a key derived from the master password via SHA-256
- Master password is hashed with **bcrypt** — never stored in plain text
- Session-based authentication — vault locks on logout
- No plain text passwords stored anywhere in the database

---

## 👨‍💻 Developer

Made with ❤️ for BCA 4th Semester Project
