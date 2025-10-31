# 💻 College Lab PC Usage Logger

## 📘 Overview
The **College Lab PC Usage Logger** is a monitoring tool designed for academic institutions to track and log lab computer usage by students.  
It records student login details, system info, and applications used during a session — ensuring accountability and efficient lab management.

---

## 🧩 Features
- 🔐 Secure login with authorized roll number & name
- 🧠 Real-time application monitoring
- ⏳ Idle session detection (auto-logout after inactivity)
- 📁 Auto-secured log files (hidden + read-only)
- 📊 Instructor log viewer with password protection
- 🧾 Generates session & application reports in `.csv`

---

## ⚙️ Technologies Used
- **Language:** Python  
- **Libraries:** Tkinter, CSV, psutil, socket, platform, threading  
- **OS:** Windows  
- **Database:** CSV File Handling  

---

## 🧠 How It Works
1. When a student starts the PC, the program runs automatically.
2. It asks for roll number & name (validated from `authorized_students.csv`).
3. The program logs:
   - Date & Time
   - PC Name
   - IP Address
   - Logged Applications
   - Idle Session Details
4. Log files are stored safely at `C:\LabLogger\logs`.

---

## 🔒 Admin Features
- Password-protected **Instructor Log Viewer**.
- Admin can see:
  - `session_log.csv` (login/logout data)
  - `application_log.csv` (apps used)

---

## 📸 Screenshots
*(Add your screenshots later here — main window, admin viewer, CSV report)*

---

## 🚀 Future Improvements
- Centralized cloud log system  
- Web-based admin dashboard  
- Integration with college authentication system

---

## 👨‍💻 Developer
**Sanskar Rangole**  
Computer Science & Business Systems (CSBS), KIT’s College of Engineering, Kolhapur  
📧 [Add your email here]  
🌐 [LinkedIn Profile URL]  
🧠 Passionate about AI, automation, and innovative software solutions.
