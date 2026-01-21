# Visitor Log System (Desktop App)

A lightweight **Visitor Log Management System** built with **Python (Tkinter)** and **SQLite**.
Designed for offices/reception/security to track visitor entry/exit and generate reports.

## ✨ Features
- 🔐 Secure login system (SuperAdmin / Admin / Guard)
- 👮 Role-based access control (Guard permissions configurable)
- 📝 Visitor Entry + Exit workflow
- 📊 Reports with filtering (date range + search)
- 📁 Export to Excel / PDF (optional)
- 🧾 Audit Logs (tracks important actions)
- 💾 Backup & Restore database (Admin/SuperAdmin)

## 🧑‍Roles & Permissions
### SuperAdmin
- Full access to everything
- First-time setup creates SuperAdmin and Recovery PIN

### Admin
- Full access (manage guards, reports, visitor actions)

### Guard
- Permissions controlled by Admin:
  - View / Add / Edit / Delete
  - Reports access

## 🛠️ Tech Stack
- Python 3.x
- Tkinter (GUI)
- SQLite (Local database)
- Pandas (report export)
- ReportLab (PDF export)
- tkcalendar (date picker)

## 📦 Project Structure
VisitorLogSystem/
│
├── main.py
├── ui/
│ ├── login.py
│ ├── setup.py
│ ├── dashboard.py
│ ├── add_visitor.py
│ ├── mark_exit.py
│ ├── report.py
│ ├── manage_users.py
│ └── audit_log.py
│
├── utils/
│ ├── excel_utils.py # SQLite backend (name kept for compatibility)
│ ├── report_utils.py # Export helpers
│ └── db_backup.py # Backup & restore
│
├── license/
│ └── license.json
│
├── requirements.txt
└── README.md


## 🚀 Getting Started (Developer)
### 1) Clone the repo
```bash
git clone https://github.com/MaVeRicKDP/visitor-log-system.git
cd visitor-log-system
```
Create virtual environment
bash
Copy code
python -m venv .venv
.venv\Scripts\activate
3) Install dependencies
bash
Copy code
pip install -r requirements.txt
4) Run the app
bash
Copy code
python main.py
🏁 First Run Setup
On first run, the app will open a Setup Wizard:

Create SuperAdmin username & password

Set Recovery PIN (required)

The database is stored in:

shell
Copy code
%APPDATA%\VisitorLogSystem\visitors.db
🧪 Build EXE (Client Delivery)
Build a Windows executable using PyInstaller:

bash
Copy code
pip install pyinstaller
pyinstaller --noconsole --onedir --name VisitorLogSystem main.py
Output:

swift
Copy code
dist/VisitorLogSystem/VisitorLogSystem.exe
Note: Database is stored in AppData, so updates won't delete client data.

🔒 Security Notes
SuperAdmin cannot use "Forgot Password"

Guard password reset is only allowed by Admin/SuperAdmin

Recovery PIN is required to reset Admin password



exe link: https://drive.google.com/file/d/1fdmlI8VFPXrJ0pUGt17mukNGFvyYiHPT/view?usp=drive_link
