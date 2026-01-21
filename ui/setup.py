from tkinter import ttk, messagebox
from utils.excel_utils import create_superadmin


class SetupPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=20)
        self.app = app

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        box = ttk.Frame(self, padding=20)
        box.grid(row=0, column=0)
        box.columnconfigure(1, weight=1)

        ttk.Label(box, text="First Time Setup", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=(0, 10))
        ttk.Label(box, text="Create SuperAdmin and set Recovery PIN (required).").grid(row=1, column=0, columnspan=2, pady=(0, 18))

        ttk.Label(box, text="SuperAdmin Username").grid(row=2, column=0, sticky="w", pady=6)
        self.u = ttk.Entry(box, width=30)
        self.u.grid(row=2, column=1, sticky="ew", pady=6)
        self.u.insert(0, "superadmin")

        ttk.Label(box, text="SuperAdmin Password").grid(row=3, column=0, sticky="w", pady=6)
        self.p = ttk.Entry(box, width=30, show="*")
        self.p.grid(row=3, column=1, sticky="ew", pady=6)

        ttk.Label(box, text="Confirm Password").grid(row=4, column=0, sticky="w", pady=6)
        self.p2 = ttk.Entry(box, width=30, show="*")
        self.p2.grid(row=4, column=1, sticky="ew", pady=6)

        ttk.Label(box, text="Recovery PIN (4-8 digits)").grid(row=5, column=0, sticky="w", pady=6)
        self.pin = ttk.Entry(box, width=30)
        self.pin.grid(row=5, column=1, sticky="ew", pady=6)

        ttk.Button(box, text="Finish Setup", command=self.finish).grid(row=6, column=0, columnspan=2, sticky="ew", pady=(16, 0))

    def finish(self):
        u = self.u.get().strip()
        p = self.p.get().strip()
        p2 = self.p2.get().strip()
        pin = self.pin.get().strip()

        if not u or not p or not pin:
            messagebox.showerror("Missing", "All fields are required.")
            return
        if p != p2:
            messagebox.showerror("Mismatch", "Passwords do not match.")
            return
        if not pin.isdigit() or not (4 <= len(pin) <= 8):
            messagebox.showerror("Invalid PIN", "PIN must be 4 to 8 digits.")
            return

        ok = create_superadmin(u, p, pin)
        if not ok:
            messagebox.showerror("Error", "Could not create SuperAdmin. Try different username.")
            return

        messagebox.showinfo("Done", "Setup completed. Now login.")
        self.app.show("LoginPage")
