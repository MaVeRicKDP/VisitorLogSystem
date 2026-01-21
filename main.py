import tkinter as tk
from tkinter import ttk

from utils.excel_utils import ensure_db, has_any_user

from ui.login import LoginPage
from ui.dashboard import DashboardPage
from ui.add_visitor import AddVisitorPage
from ui.mark_exit import MarkExitPage
from ui.report import ReportPage
from ui.manage_users import ManageUsersPage
from ui.setup import SetupPage
from ui.audit_log import AuditLogPage


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Visitor Log System")
        self.geometry("1100x700")
        self.minsize(900, 560)

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except:
            pass
        style.configure("TButton", padding=8, font=("Segoe UI", 10))
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"))
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))

        self.users_path, self.visitors_path = ensure_db("db")
        self.session = None

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self.frames = {}
        for F in (SetupPage, LoginPage, DashboardPage, AddVisitorPage, MarkExitPage, ReportPage, ManageUsersPage, AuditLogPage):
            frame = F(self.container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # First run -> Setup wizard
        if not has_any_user():
            self.show("SetupPage")
        else:
            self.show("LoginPage")

    def show(self, name: str):
        self.frames[name].tkraise()


if __name__ == "__main__":
    App().mainloop()
