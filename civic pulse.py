import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# A fresh database avoids conflicts with older versions
DB = "civicpulse_fixed.db"

NAVY = "#172B4D"
TEAL = "#168B91"
BG = "#F3F6FA"
WHITE = "#FFFFFF"
TEXT = "#26364A"


# ================= DATABASE =================

def connect_db():
    return sqlite3.connect(DB, timeout=10)


def setup_database():
    con = connect_db()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL
        )
    """)

    con.commit()
    con.close()


def get_reports():
    con = connect_db()
    cur = con.cursor()

    cur.execute("""
        SELECT id, title, category, location,
               description, status, created_at
        FROM reports
        ORDER BY id DESC
    """)

    rows = cur.fetchall()
    con.close()
    return rows


# ================= MAIN APPLICATION =================

class CivicPulse:

    def __init__(self, root):
        self.root = root
        self.root.title("CivicPulse - Smart City Management")
        self.root.geometry("1150x700")
        self.root.minsize(950, 600)
        self.root.configure(bg=BG)

        self.create_sidebar()

        self.content = tk.Frame(root, bg=BG)
        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_dashboard()

    # ================= SIDEBAR =================

    def create_sidebar(self):
        sidebar = tk.Frame(
            self.root,
            bg=NAVY,
            width=230
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="CIVICPULSE",
            bg=NAVY,
            fg=WHITE,
            font=("Arial", 22, "bold")
        ).pack(pady=(35, 5))

        tk.Label(
            sidebar,
            text="SMART CITY MANAGEMENT",
            bg=NAVY,
            fg="#AABBD0",
            font=("Arial", 9)
        ).pack(pady=(0, 35))

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Report an Issue", self.show_report),
            ("Status Tracker", self.show_tracker),
            ("Clustered Locations", self.show_clusters)
        ]

        for name, command in buttons:
            tk.Button(
                sidebar,
                text=name,
                command=command,
                bg="#243F68",
                fg=WHITE,
                activebackground=TEAL,
                activeforeground=WHITE,
                font=("Arial", 12),
                relief="flat",
                anchor="w",
                padx=20,
                pady=15,
                cursor="hand2"
            ).pack(fill="x", padx=12, pady=6)

        tk.Label(
            sidebar,
            text="CivicPulse v1.0",
            bg=NAVY,
            fg="#AABBD0",
            font=("Arial", 9)
        ).pack(side="bottom", pady=20)

    # ================= COMMON FUNCTIONS =================

    def clear_page(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):
        tk.Label(
            self.content,
            text=title,
            bg=BG,
            fg=NAVY,
            font=("Arial", 24, "bold")
        ).pack(anchor="w", padx=30, pady=(25, 5))

        tk.Label(
            self.content,
            text=subtitle,
            bg=BG,
            fg="#64748B",
            font=("Arial", 11)
        ).pack(anchor="w", padx=30, pady=(0, 20))

    def create_table(self, parent, columns, rows):
        frame = tk.Frame(parent, bg=BG)
        frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=15
        )

        table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=12
        )

        for column in columns:
            table.heading(column, text=column)
            table.column(
                column,
                width=130,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=table.yview
        )

        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for row in rows:
            table.insert("", "end", values=row)

        return table

    # ================= DASHBOARD =================

    def show_dashboard(self):
        self.clear_page()

        self.heading(
            "Dashboard",
            "Overview of civic complaints and progress"
        )

        try:
            reports = get_reports()
        except Exception as error:
            messagebox.showerror("Database Error", str(error))
            return

        total = len(reports)
        pending = sum(r[5] == "Pending" for r in reports)
        progress = sum(r[5] == "In Progress" for r in reports)
        resolved = sum(r[5] == "Resolved" for r in reports)

        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", padx=20)

        for title, value in [
            ("Total Reports", total),
            ("Pending", pending),
            ("In Progress", progress),
            ("Resolved", resolved)
        ]:
            card = tk.Frame(
                cards,
                bg=WHITE,
                highlightbackground="#DCE3ED",
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=8,
                pady=10
            )

            tk.Label(
                card,
                text=title,
                bg=WHITE,
                fg="#64748B",
                font=("Arial", 11)
            ).pack(pady=(18, 5))

            tk.Label(
                card,
                text=str(value),
                bg=WHITE,
                fg=TEAL,
                font=("Arial", 25, "bold")
            ).pack(pady=(0, 18))

        tk.Label(
            self.content,
            text="Recent Reports",
            bg=BG,
            fg=NAVY,
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=30, pady=15)

        rows = [
            (r[0], r[1], r[2], r[3], r[5])
            for r in reports[:10]
        ]

        self.create_table(
            self.content,
            ("ID", "Title", "Category", "Location", "Status"),
            rows
        )

    # ================= REPORT AN ISSUE =================

    def show_report(self):
        self.clear_page()

        self.heading(
            "Report an Issue",
            "Submit a new civic complaint"
        )

        form = tk.Frame(self.content, bg=WHITE)
        form.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        tk.Label(
            form,
            text="Issue Title",
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=25, pady=(20, 5))

        self.title_entry = tk.Entry(
            form,
            width=55,
            font=("Arial", 12)
        )
        self.title_entry.pack(anchor="w", padx=25)

        tk.Label(
            form,
            text="Category",
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=25, pady=(15, 5))

        self.category_box = ttk.Combobox(
            form,
            values=[
                "Road Damage",
                "Garbage",
                "Water Supply",
                "Street Light",
                "Drainage",
                "Public Safety",
                "Other"
            ],
            state="readonly",
            width=52
        )
        self.category_box.pack(anchor="w", padx=25)
        self.category_box.set("Road Damage")

        tk.Label(
            form,
            text="Location",
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=25, pady=(15, 5))

        self.location_entry = tk.Entry(
            form,
            width=55,
            font=("Arial", 12)
        )
        self.location_entry.pack(anchor="w", padx=25)

        tk.Label(
            form,
            text="Description",
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=25, pady=(15, 5))

        self.description_box = tk.Text(
            form,
            width=55,
            height=5,
            font=("Arial", 11)
        )
        self.description_box.pack(anchor="w", padx=25)

        tk.Button(
            form,
            text="Submit Report",
            command=self.submit_report,
            bg=TEAL,
            fg=WHITE,
            activebackground=NAVY,
            activeforeground=WHITE,
            font=("Arial", 12, "bold"),
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2"
        ).pack(anchor="w", padx=25, pady=20)

    # ================= SAVE REPORT =================

    def submit_report(self):
        title = self.title_entry.get().strip()
        category = self.category_box.get().strip()
        location = self.location_entry.get().strip()
        description = self.description_box.get(
            "1.0", "end"
        ).strip()

        if not title or not category or not location or not description:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all four fields."
            )
            return

        con = None

        try:
            con = connect_db()
            cur = con.cursor()

            cur.execute("""
                INSERT INTO reports
                (title, category, location, description,
                 status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                title,
                category,
                location,
                description,
                "Pending",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            report_id = cur.lastrowid

            con.commit()

            messagebox.showinfo(
                "Report Saved",
                "Your issue has been saved successfully!\n\n"
                "Your Report ID is: " + str(report_id)
            )

            self.show_dashboard()

        except Exception as error:
            if con:
                con.rollback()

            messagebox.showerror(
                "Unable to Save Report",
                "The report could not be saved.\n\n"
                + str(error)
            )

        finally:
            if con:
                con.close()

    # ================= STATUS TRACKER =================

    def show_tracker(self):
        self.clear_page()

        self.heading(
            "Status Tracker",
            "Search complaints and update their status"
        )

        search_frame = tk.Frame(self.content, bg=BG)
        search_frame.pack(anchor="w", padx=30)

        self.search_entry = tk.Entry(
            search_frame,
            width=25,
            font=("Arial", 11)
        )
        self.search_entry.pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="Search",
            command=self.search_reports,
            bg=TEAL,
            fg=WHITE
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="Show All",
            command=self.load_tracker
        ).pack(side="left", padx=5)

        self.tracker_table = self.create_table(
            self.content,
            ("ID", "Title", "Category", "Location", "Status"),
            []
        )

        update_frame = tk.Frame(self.content, bg=BG)
        update_frame.pack(anchor="w", padx=30, pady=10)

        tk.Label(
            update_frame,
            text="New Status:",
            bg=BG,
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=5)

        self.status_choice = ttk.Combobox(
            update_frame,
            values=["Pending", "In Progress", "Resolved"],
            state="readonly",
            width=18
        )
        self.status_choice.pack(side="left", padx=5)
        self.status_choice.set("Pending")

        tk.Button(
            update_frame,
            text="Update Status",
            command=self.update_status,
            bg=NAVY,
            fg=WHITE,
            padx=15,
            pady=7
        ).pack(side="left", padx=10)

        self.load_tracker()

    def load_tracker(self):
        self.tracker_table.delete(
            *self.tracker_table.get_children()
        )

        for r in get_reports():
            self.tracker_table.insert(
                "",
                "end",
                values=(r[0], r[1], r[2], r[3], r[5])
            )

    def search_reports(self):
        keyword = self.search_entry.get().strip()

        self.tracker_table.delete(
            *self.tracker_table.get_children()
        )

        con = connect_db()
        cur = con.cursor()

        cur.execute("""
            SELECT id, title, category, location, status
            FROM reports
            WHERE CAST(id AS TEXT) LIKE ?
            OR title LIKE ?
            ORDER BY id DESC
        """, (
            "%" + keyword + "%",
            "%" + keyword + "%"
        ))

        rows = cur.fetchall()
        con.close()

        for row in rows:
            self.tracker_table.insert("", "end", values=row)

    def update_status(self):
        selected = self.tracker_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Report",
                "Please select a report first."
            )
            return

        report = self.tracker_table.item(
            selected[0], "values"
        )

        con = connect_db()
        cur = con.cursor()

        cur.execute(
            "UPDATE reports SET status=? WHERE id=?",
            (self.status_choice.get(), report[0])
        )

        con.commit()
        con.close()

        messagebox.showinfo(
            "Success",
            "Report status updated successfully."
        )

        self.load_tracker()

    # ================= CLUSTERED LOCATIONS =================

    def show_clusters(self):
        self.clear_page()

        self.heading(
            "Clustered Locations",
            "Locations with repeated unresolved complaints"
        )

        con = connect_db()
        cur = con.cursor()

        cur.execute("""
            SELECT category, location, COUNT(*)
            FROM reports
            WHERE status != 'Resolved'
            GROUP BY category, LOWER(TRIM(location))
            ORDER BY COUNT(*) DESC
        """)

        rows = cur.fetchall()
        con.close()

        result = []

        for category, location, count in rows:
            if count >= 3:
                priority = "High"
            elif count == 2:
                priority = "Medium"
            else:
                priority = "Normal"

            result.append(
                (category, location, count, priority)
            )

        self.create_table(
            self.content,
            ("Category", "Location", "Open Reports", "Priority"),
            result
        )


# ================= START PROGRAM =================

if __name__ == "__main__":
    try:
        setup_database()

        root = tk.Tk()
        app = CivicPulse(root)
        root.mainloop()

    except Exception as error:
        messagebox.showerror(
            "Application Error",
            str(error)
        )