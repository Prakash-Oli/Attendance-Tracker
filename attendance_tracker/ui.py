"""Modern dark-themed Tkinter desktop UI for Attendance Tracker."""

from __future__ import annotations

import calendar
from datetime import date, datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .database import AttendanceDatabase
from .exporter import export_attendance_csv, export_attendance_json, export_attendance_pdf
from .models import AttendanceStatus, DEFAULT_SUBJECTS

THEMES = {
    "dark": {
        "bg": "#0b1120",
        "surface": "#111827",
        "card": "#1e293b",
        "card_alt": "#263349",
        "border": "#334155",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "accent": "#3b82f6",
        "accent_hover": "#2563eb",
        "present": "#10b981",
        "absent": "#ef4444",
        "late": "#f59e0b",
        "purple": "#8b5cf6",
    },
    "light": {
        "bg": "#f1f5f9",
        "surface": "#ffffff",
        "card": "#e2e8f0",
        "card_alt": "#cbd5e1",
        "border": "#94a3b8",
        "text": "#0f172a",
        "muted": "#475569",
        "accent": "#2563eb",
        "accent_hover": "#1d4ed8",
        "present": "#059669",
        "absent": "#dc2626",
        "late": "#d97706",
        "purple": "#7c3aed",
    },
}

COLORS = dict(THEMES["dark"])


class DatePickerField(tk.Frame):
    """Dark-themed YYYY-MM-DD date input with a built-in calendar popup."""

    def __init__(self, master: tk.Misc, initial_date: date | None = None, **kwargs: object) -> None:
        super().__init__(master, bg=COLORS["card"], **kwargs)
        self._current_date = initial_date or date.today()
        self.var = tk.StringVar(value=self._current_date.strftime("%Y-%m-%d"))

        self.entry = tk.Entry(
            self,
            textvariable=self.var,
            width=11,
            font=("Consolas", 10, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief="flat",
            bd=4,
        )
        self.entry.pack(side="left")

        btn = tk.Button(
            self,
            text="Cal",
            command=self._open_popup,
            bg=COLORS["accent"],
            fg="white",
            activebackground=COLORS["accent_hover"],
            activeforeground="white",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            padx=8,
            pady=3,
            cursor="hand2",
        )
        btn.pack(side="left", padx=(4, 0))

    def get_date_str(self) -> str:
        raw = self.var.get().strip()
        try:
            parsed = datetime.strptime(raw, "%Y-%m-%d").date()
            self._current_date = parsed
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            self.var.set(self._current_date.strftime("%Y-%m-%d"))
            return self._current_date.strftime("%Y-%m-%d")

    def _open_popup(self) -> None:
        selected = datetime.strptime(self.get_date_str(), "%Y-%m-%d").date()
        popup = tk.Toplevel(self)
        popup.title("Select Date")
        popup.configure(bg=COLORS["surface"])
        popup.resizable(False, False)
        popup.transient(self.winfo_toplevel())
        popup.grab_set()

        state = {"year": selected.year, "month": selected.month}

        header = tk.Frame(popup, bg=COLORS["card"], pady=6)
        header.pack(fill="x")

        title_lbl = tk.Label(
            header, text="", font=("Segoe UI", 10, "bold"), fg=COLORS["text"], bg=COLORS["card"]
        )
        grid_frame = tk.Frame(popup, bg=COLORS["surface"], padx=10, pady=8)
        grid_frame.pack()

        def render_month() -> None:
            for w in grid_frame.winfo_children():
                w.destroy()

            title_lbl.configure(text=f"{calendar.month_name[state['month']]} {state['year']}")

            for col, day_name in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
                tk.Label(
                    grid_frame,
                    text=day_name,
                    font=("Segoe UI", 8, "bold"),
                    fg=COLORS["muted"],
                    bg=COLORS["surface"],
                    width=4,
                ).grid(row=0, column=col, pady=(0, 4))

            cal = calendar.monthcalendar(state["year"], state["month"])
            for r_idx, week in enumerate(cal, start=1):
                for c_idx, day_num in enumerate(week):
                    if day_num == 0:
                        tk.Label(grid_frame, text="", bg=COLORS["surface"], width=4).grid(row=r_idx, column=c_idx)
                        continue

                    d_obj = date(state["year"], state["month"], day_num)
                    is_selected = d_obj == selected
                    btn = tk.Button(
                        grid_frame,
                        text=str(day_num),
                        width=3,
                        font=("Segoe UI", 9, "bold" if is_selected else "normal"),
                        bg=COLORS["accent"] if is_selected else COLORS["card"],
                        fg="white" if is_selected else COLORS["text"],
                        relief="flat",
                        cursor="hand2",
                        command=lambda val=d_obj: choose(val),
                    )
                    btn.grid(row=r_idx, column=c_idx, padx=2, pady=2)

        def shift_month(delta: int) -> None:
            m = state["month"] + delta
            y = state["year"]
            if m < 1:
                m, y = 12, y - 1
            elif m > 12:
                m, y = 1, y + 1
            state["month"], state["year"] = m, y
            render_month()

        def choose(d_obj: date) -> None:
            self._current_date = d_obj
            self.var.set(d_obj.strftime("%Y-%m-%d"))
            popup.destroy()

        tk.Button(
            header, text="<", command=lambda: shift_month(-1),
            bg=COLORS["card_alt"], fg="white", relief="flat", width=3, cursor="hand2"
        ).pack(side="left", padx=8)
        title_lbl.pack(side="left", expand=True)
        tk.Button(
            header, text=">", command=lambda: shift_month(1),
            bg=COLORS["card_alt"], fg="white", relief="flat", width=3, cursor="hand2"
        ).pack(side="right", padx=8)

        footer = tk.Frame(popup, bg=COLORS["surface"], pady=6)
        footer.pack(fill="x")
        tk.Button(
            footer, text="Today", command=lambda: choose(date.today()),
            bg=COLORS["present"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, cursor="hand2"
        ).pack()

        render_month()


class AttendanceTrackerApp:
    """Main desktop application window."""

    def __init__(self, root: tk.Tk, db: AttendanceDatabase, student_file: str | Path = "student.txt") -> None:
        self.root = root
        self.db = db
        self.student_file = Path(student_file)

        self.root.title("Attendance Tracker — Classroom & Analytics Suite")
        self.root.geometry("1280x840+80+40")
        self.root.minsize(1060, 700)
        self.root.configure(bg=COLORS["bg"])

        if self.db.count_students() == 0 and self.student_file.exists():
            self.db.import_students_from_file(self.student_file)

        self.selected_rolls: set[int] = set()
        self.pending_statuses: dict[int, str] = {}
        self.pending_notes: dict[int, str] = {}
        self.theme_name = "dark"
        self.active_tab = "attendance"
        self.status_var = tk.StringVar(value="Ready")

        self._configure_styles()
        self._build_layout()
        self._bind_shortcuts()
        self.load_attendance_roster()
        self.refresh_analytics_cards()
        self.refresh_students_list()

    def toggle_theme(self) -> str:
        """Switch between dark and light color palettes and rebuild widgets cleanly."""
        saved_tab = self.active_tab
        saved_subject = self.subject_var.get() if hasattr(self, "subject_var") else None
        saved_date = self.att_date_picker.get_date_str() if hasattr(self, "att_date_picker") else None

        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        COLORS.update(THEMES[self.theme_name])
        self.root.configure(bg=COLORS["bg"])
        for child in self.root.winfo_children():
            child.destroy()

        self._configure_styles()
        self._build_layout()
        if saved_subject:
            self.subject_var.set(saved_subject)
        if saved_date:
            self.att_date_picker.var.set(saved_date)
        self.load_attendance_roster()
        self.refresh_analytics_cards()
        self.refresh_students_list()
        self.switch_tab(saved_tab)
        self.status_var.set(f"Switched to {self.theme_name} theme")
        return self.theme_name

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=28,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["card"],
            foreground=COLORS["text"],
            borderwidth=0,
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Treeview", background=[("selected", COLORS["accent"])], foreground=[("selected", "white")])
        style.configure(
            "TCombobox",
            fieldbackground=COLORS["surface"],
            background=COLORS["card"],
            foreground=COLORS["text"],
            arrowcolor=COLORS["text"],
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", COLORS["surface"])],
            foreground=[("readonly", COLORS["text"])],
            background=[("readonly", COLORS["card"])],
            selectbackground=[("readonly", COLORS["surface"])],
            selectforeground=[("readonly", COLORS["text"])],
        )

    def _build_layout(self) -> None:
        # Top Header
        header = tk.Frame(self.root, bg=COLORS["surface"], height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="ATTENDANCE TRACKER",
            font=("Segoe UI", 16, "bold"),
            fg=COLORS["text"],
            bg=COLORS["surface"],
        ).pack(side="left", padx=22)

        tk.Label(
            header,
            text="SQLite Desktop Suite",
            font=("Segoe UI", 10),
            fg=COLORS["muted"],
            bg=COLORS["surface"],
        ).pack(side="left", padx=4)

        # Navigation tabs in header right
        nav = tk.Frame(header, bg=COLORS["surface"])
        nav.pack(side="right", padx=18)

        self.nav_buttons: dict[str, tk.Button] = {}
        for key, label in [("attendance", "Attendance"), ("students", "Students"), ("reports", "Reports & Analytics")]:
            btn = tk.Button(
                nav,
                text=label,
                command=lambda k=key: self.switch_tab(k),
                bg=COLORS["card"],
                fg=COLORS["text"],
                font=("Segoe UI", 10, "bold"),
                relief="flat",
                padx=14,
                pady=7,
                cursor="hand2",
            )
            btn.pack(side="left", padx=4)
            self.nav_buttons[key] = btn

        self.theme_btn = tk.Button(
            nav,
            text="Dark Mode" if self.theme_name == "light" else "Light Mode",
            command=self.toggle_theme,
            bg=COLORS["card"],
            fg=COLORS["text"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=7,
            cursor="hand2",
        )
        self.theme_btn.pack(side="left", padx=(10, 0))

        tk.Button(
            nav,
            text="Backup DB",
            command=self.backup_database_dialog,
            bg=COLORS["card"],
            fg=COLORS["text"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=7,
            cursor="hand2",
        ).pack(side="left", padx=(6, 0))

        # Analytics KPI Strip
        kpi_strip = tk.Frame(self.root, bg=COLORS["bg"])
        kpi_strip.pack(fill="x", padx=20, pady=(14, 10))

        self.kpi_labels: dict[str, tuple[tk.Label, tk.Label]] = {}
        kpi_specs = [
            ("students", "Total Students", COLORS["accent"]),
            ("present", "Present Rate", COLORS["present"]),
            ("absent", "Absent Rate", COLORS["absent"]),
            ("late", "Late Rate", COLORS["late"]),
        ]
        for idx, (key, title, accent) in enumerate(kpi_specs):
            card = tk.Frame(kpi_strip, bg=COLORS["card"], highlightbackground=COLORS["border"], highlightthickness=1)
            card.grid(row=0, column=idx, sticky="nsew", padx=5)
            kpi_strip.grid_columnconfigure(idx, weight=1)

            tk.Frame(card, bg=accent, height=3).pack(fill="x")
            tk.Label(card, text=title.upper(), font=("Segoe UI", 8, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(anchor="w", padx=14, pady=(8, 2))
            val_lbl = tk.Label(card, text="—", font=("Consolas", 18, "bold"), fg=COLORS["text"], bg=COLORS["card"])
            val_lbl.pack(anchor="w", padx=14)
            sub_lbl = tk.Label(card, text="All sessions", font=("Segoe UI", 9), fg=COLORS["muted"], bg=COLORS["card"])
            sub_lbl.pack(anchor="w", padx=14, pady=(0, 10))
            self.kpi_labels[key] = (val_lbl, sub_lbl)

        # Tab Container
        self.content = tk.Frame(self.root, bg=COLORS["bg"])
        self.content.pack(fill="both", expand=True, padx=20, pady=(0, 8))

        self.tabs = {
            "attendance": self._build_attendance_tab(),
            "students": self._build_students_tab(),
            "reports": self._build_reports_tab(),
        }

        # Status bar
        status_bar = tk.Frame(self.root, bg=COLORS["surface"], height=28)
        status_bar.pack(fill="x", side="bottom")
        tk.Label(
            status_bar,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            fg=COLORS["muted"],
            bg=COLORS["surface"],
            anchor="w",
            padx=16,
        ).pack(fill="x", pady=4)

        self.switch_tab("attendance")

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-s>", lambda _e: self.save_attendance() if self.active_tab == "attendance" else None)
        self.root.bind("<Control-f>", lambda _e: self._focus_active_search())

    def _focus_active_search(self) -> None:
        if self.active_tab == "attendance" and hasattr(self, "att_search_entry"):
            self.att_search_entry.focus_set()

    def backup_database_dialog(self) -> None:
        filename = filedialog.asksaveasfilename(
            title="Save SQLite Database Backup",
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")],
        )
        if not filename:
            return
        dest = self.db.backup_to(filename)
        self.status_var.set(f"Database backed up to {dest}")
        messagebox.showinfo("Backup Complete", f"Saved SQLite backup to:\n{dest}")

    def switch_tab(self, name: str) -> None:
        self.active_tab = name
        for key, frame in self.tabs.items():
            frame.pack_forget()
            self.nav_buttons[key].configure(bg=COLORS["accent"] if key == name else COLORS["card"])
        self.tabs[name].pack(fill="both", expand=True)

        if name == "students":
            self.refresh_students_list()
        elif name == "reports":
            self.refresh_student_filter()
            self.generate_report()

    # ---------------- Attendance Tab ----------------
    def _build_attendance_tab(self) -> tk.Frame:
        frame = tk.Frame(self.content, bg=COLORS["bg"])

        controls = tk.Frame(frame, bg=COLORS["card"], padx=14, pady=10)
        controls.pack(fill="x", pady=(0, 10))

        subjects = self.db.list_subjects() or list(DEFAULT_SUBJECTS)
        tk.Label(controls, text="Subject", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 6))
        self.subject_var = tk.StringVar(value=subjects[0])
        self.subj_box = ttk.Combobox(controls, textvariable=self.subject_var, values=subjects, width=18, state="readonly")
        self.subj_box.pack(side="left", padx=(0, 6))
        self.subj_box.bind("<<ComboboxSelected>>", lambda _e: self.load_attendance_roster())

        tk.Button(
            controls,
            text="+",
            command=self.add_subject_dialog,
            bg=COLORS["card_alt"],
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=7,
            pady=2,
            cursor="hand2",
        ).pack(side="left", padx=(0, 14))

        tk.Label(controls, text="Date", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 6))
        self.att_date_picker = DatePickerField(controls)
        self.att_date_picker.pack(side="left", padx=(0, 14))

        tk.Label(controls, text="Filter", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 6))
        self.att_search_var = tk.StringVar()
        self.att_search_var.trace_add("write", lambda *_: self.load_attendance_roster())
        self.att_search_entry = tk.Entry(
            controls,
            textvariable=self.att_search_var,
            width=22,
            font=("Segoe UI", 10),
            bg=COLORS["surface"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief="flat",
            bd=4,
        )
        self.att_search_entry.pack(side="left")

        tk.Button(
            controls, text="Save Session", command=self.save_attendance,
            bg=COLORS["present"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=14, pady=6, cursor="hand2"
        ).pack(side="right", padx=(6, 0))
        tk.Button(
            controls, text="Reload", command=self.load_attendance_roster,
            bg=COLORS["accent"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=6, cursor="hand2"
        ).pack(side="right")

        # Table
        table_wrap = tk.Frame(frame, bg=COLORS["card"], padx=6, pady=6)
        table_wrap.pack(fill="both", expand=True)

        cols = ("roll", "selected", "name", "status", "notes")
        self.att_tree = ttk.Treeview(table_wrap, columns=cols, show="headings", selectmode="none")
        self.att_tree.heading("roll", text="Roll No")
        self.att_tree.heading("selected", text="Select")
        self.att_tree.heading("name", text="Student Name")
        self.att_tree.heading("status", text="Status")
        self.att_tree.heading("notes", text="Notes")

        self.att_tree.column("roll", width=80, anchor="center")
        self.att_tree.column("selected", width=70, anchor="center")
        self.att_tree.column("name", width=360, anchor="w")
        self.att_tree.column("status", width=130, anchor="center")
        self.att_tree.column("notes", width=260, anchor="w")

        self.att_tree.tag_configure("PRESENT", foreground=COLORS["present"])
        self.att_tree.tag_configure("ABSENT", foreground=COLORS["absent"])
        self.att_tree.tag_configure("LATE", foreground=COLORS["late"])

        scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.att_tree.yview)
        self.att_tree.configure(yscrollcommand=scroll.set)
        self.att_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.att_tree.bind("<Button-1>", self._on_attendance_click)
        self.att_tree.bind("<Double-1>", self._on_attendance_double_click)

        # Batch Action Bar
        actions = tk.Frame(frame, bg=COLORS["bg"], pady=10)
        actions.pack(fill="x")

        batch_btns = [
            ("Select All", COLORS["accent"], self.select_all_visible),
            ("Clear Selection", COLORS["card_alt"], self.clear_selection),
            ("Mark Present", COLORS["present"], lambda: self.mark_selected(AttendanceStatus.PRESENT.value)),
            ("Mark Absent", COLORS["absent"], lambda: self.mark_selected(AttendanceStatus.ABSENT.value)),
            ("Mark Late", COLORS["late"], lambda: self.mark_selected(AttendanceStatus.LATE.value)),
            ("Add Note", COLORS["purple"], self.edit_note_for_selected),
        ]
        for label, color, cmd in batch_btns:
            tk.Button(
                actions, text=label, command=cmd, bg=color, fg="white",
                font=("Segoe UI", 9, "bold"), relief="flat", padx=14, pady=7, cursor="hand2"
            ).pack(side="left", padx=(0, 8))

        return frame

    def refresh_subjects(self, select_subject: str | None = None) -> None:
        subjects = self.db.list_subjects() or list(DEFAULT_SUBJECTS)
        self.subj_box["values"] = subjects
        if hasattr(self, "rep_subject_combo"):
            self.rep_subject_combo["values"] = ["All Subjects", *subjects]
        if select_subject and select_subject in subjects:
            self.subject_var.set(select_subject)

    def add_subject_dialog(self) -> None:
        dlg = tk.Toplevel(self.root)
        dlg.title("Add Subject")
        dlg.geometry("340x160")
        dlg.configure(bg=COLORS["surface"])
        dlg.transient(self.root)
        dlg.grab_set()

        name_var = tk.StringVar()
        tk.Label(dlg, text="Subject Name", fg=COLORS["muted"], bg=COLORS["surface"], font=("Segoe UI", 9, "bold")).pack(pady=(16, 4))
        entry = tk.Entry(dlg, textvariable=name_var, bg=COLORS["card"], fg=COLORS["text"], relief="flat", bd=5, width=28)
        entry.pack()
        entry.focus_set()

        def submit() -> None:
            try:
                added = self.db.add_subject(name_var.get())
                dlg.destroy()
                self.refresh_subjects(select_subject=added)
                self.load_attendance_roster()
                self.status_var.set(f"Added subject: {added}")
            except Exception as exc:
                messagebox.showerror("Error", str(exc), parent=dlg)

        tk.Button(
            dlg, text="Save Subject", command=submit, bg=COLORS["present"], fg="white",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=16, pady=6, cursor="hand2"
        ).pack(pady=16)

    def load_attendance_roster(self) -> None:
        date_str = self.att_date_picker.get_date_str()
        subject = self.subject_var.get()
        search = self.att_search_var.get()
        roster = self.db.get_session_roster(date_str, subject, search)

        for item in self.att_tree.get_children():
            self.att_tree.delete(item)

        for entry in roster:
            status = self.pending_statuses.get(entry.roll_no, entry.status) or "UNMARKED"
            note = self.pending_notes.get(entry.roll_no, entry.notes)
            checked = "[X]" if entry.roll_no in self.selected_rolls else "[ ]"
            tags = (status,) if status in ("PRESENT", "ABSENT", "LATE") else ()
            self.att_tree.insert(
                "", "end", iid=str(entry.roll_no), values=(entry.roll_no, checked, entry.name, status, note), tags=tags
            )

        self.status_var.set(f"Loaded {len(roster)} students for {subject} on {date_str}")

    def _on_attendance_click(self, event: tk.Event) -> None:
        row_id = self.att_tree.identify_row(event.y)
        if not row_id:
            return
        roll_no = int(row_id)
        if roll_no in self.selected_rolls:
            self.selected_rolls.remove(roll_no)
        else:
            self.selected_rolls.add(roll_no)

        vals = list(self.att_tree.item(row_id, "values"))
        vals[1] = "[X]" if roll_no in self.selected_rolls else "[ ]"
        self.att_tree.item(row_id, values=vals)

    def _on_attendance_double_click(self, event: tk.Event) -> None:
        row_id = self.att_tree.identify_row(event.y)
        if row_id:
            self._open_note_dialog([int(row_id)])

    def edit_note_for_selected(self) -> None:
        if not self.selected_rolls:
            messagebox.showinfo("No Selection", "Select at least one student to attach a note.")
            return
        self._open_note_dialog(sorted(self.selected_rolls))

    def set_note_for_students(self, roll_nos: list[int], note: str) -> None:
        cleaned = note.strip()
        for roll_no in roll_nos:
            self.pending_notes[roll_no] = cleaned
            iid = str(roll_no)
            if self.att_tree.exists(iid):
                vals = list(self.att_tree.item(iid, "values"))
                vals[4] = cleaned
                self.att_tree.item(iid, values=vals)
        self.status_var.set(f"Updated note for {len(roll_nos)} student(s)")

    def _open_note_dialog(self, roll_nos: list[int]) -> None:
        dlg = tk.Toplevel(self.root)
        dlg.title("Attendance Note")
        dlg.geometry("380x160")
        dlg.configure(bg=COLORS["surface"])
        dlg.transient(self.root)
        dlg.grab_set()

        existing = self.pending_notes.get(roll_nos[0], "")
        if not existing and self.att_tree.exists(str(roll_nos[0])):
            existing = str(self.att_tree.item(str(roll_nos[0]), "values")[4])
        note_var = tk.StringVar(value=existing)

        label_text = f"Note for Roll {roll_nos[0]}" if len(roll_nos) == 1 else f"Note for {len(roll_nos)} selected students"
        tk.Label(dlg, text=label_text, fg=COLORS["muted"], bg=COLORS["surface"], font=("Segoe UI", 9, "bold")).pack(pady=(16, 4))
        entry = tk.Entry(dlg, textvariable=note_var, bg=COLORS["card"], fg=COLORS["text"], relief="flat", bd=5, width=36)
        entry.pack()
        entry.focus_set()

        def submit() -> None:
            self.set_note_for_students(roll_nos, note_var.get())
            dlg.destroy()

        tk.Button(
            dlg, text="Apply Note", command=submit, bg=COLORS["purple"], fg="white",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=16, pady=6, cursor="hand2"
        ).pack(pady=16)

    def select_all_visible(self) -> None:
        for row_id in self.att_tree.get_children():
            roll_no = int(row_id)
            self.selected_rolls.add(roll_no)
            vals = list(self.att_tree.item(row_id, "values"))
            vals[1] = "[X]"
            self.att_tree.item(row_id, values=vals)
        self.status_var.set(f"Selected {len(self.selected_rolls)} students")

    def clear_selection(self) -> None:
        self.selected_rolls.clear()
        for row_id in self.att_tree.get_children():
            vals = list(self.att_tree.item(row_id, "values"))
            vals[1] = "[ ]"
            self.att_tree.item(row_id, values=vals)
        self.status_var.set("Selection cleared")

    def mark_selected(self, status: str) -> None:
        if not self.selected_rolls:
            messagebox.showinfo("No Selection", "Click rows or 'Select All' to choose students first.")
            return

        updated = 0
        for row_id in self.att_tree.get_children():
            roll_no = int(row_id)
            if roll_no in self.selected_rolls:
                self.pending_statuses[roll_no] = status
                vals = list(self.att_tree.item(row_id, "values"))
                vals[3] = status
                self.att_tree.item(row_id, values=vals, tags=(status,))
                updated += 1

        self.status_var.set(f"Staged {updated} student(s) as {status} — click 'Save Session' to commit")

    def save_attendance(self) -> None:
        date_str = self.att_date_picker.get_date_str()
        subject = self.subject_var.get()
        records: list[tuple[int, str, str]] = []

        for row_id in self.att_tree.get_children():
            roll_no = int(row_id)
            vals = self.att_tree.item(row_id, "values")
            status = vals[3] if vals[3] in ("PRESENT", "ABSENT", "LATE") else AttendanceStatus.PRESENT.value
            note = str(vals[4]) if len(vals) > 4 else ""
            records.append((roll_no, status, note))

        count = self.db.save_attendance_batch(date_str, subject, records)
        self.pending_statuses.clear()
        self.pending_notes.clear()
        self.load_attendance_roster()
        self.refresh_analytics_cards()
        self.status_var.set(f"Saved {count} attendance records for {subject} ({date_str})")
        messagebox.showinfo("Session Saved", f"Saved {count} attendance records for {subject} on {date_str}.")

    # ---------------- Students Tab ----------------
    def _build_students_tab(self) -> tk.Frame:
        frame = tk.Frame(self.content, bg=COLORS["bg"])

        top = tk.Frame(frame, bg=COLORS["card"], padx=14, pady=10)
        top.pack(fill="x", pady=(0, 10))

        tk.Label(top, text="Search Student", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 8))
        self.stud_search_var = tk.StringVar()
        self.stud_search_var.trace_add("write", lambda *_: self.refresh_students_list())
        tk.Entry(
            top, textvariable=self.stud_search_var, width=28, font=("Segoe UI", 10),
            bg=COLORS["surface"], fg=COLORS["text"], insertbackground=COLORS["text"], relief="flat", bd=4
        ).pack(side="left")

        self.at_risk_only_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            top,
            text="At-Risk Only (<75%)",
            variable=self.at_risk_only_var,
            command=self.refresh_students_list,
            bg=COLORS["card"],
            fg=COLORS["late"],
            selectcolor=COLORS["surface"],
            activebackground=COLORS["card"],
            activeforeground=COLORS["late"],
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side="left", padx=(14, 0))

        for label, color, cmd in [
            ("Import File", COLORS["purple"], self.import_students_dialog),
            ("Delete Selected", COLORS["absent"], self.delete_selected_student),
            ("Edit Selected", COLORS["accent"], self.edit_selected_student_dialog),
            ("Add Student", COLORS["present"], self.add_student_dialog),
        ]:
            tk.Button(
                top, text=label, command=cmd, bg=color, fg="white",
                font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=6, cursor="hand2"
            ).pack(side="right", padx=(6, 0))

        table_wrap = tk.Frame(frame, bg=COLORS["card"], padx=6, pady=6)
        table_wrap.pack(fill="both", expand=True)

        cols = ("roll", "name", "present", "absent", "late", "rate")
        self.students_tree = ttk.Treeview(table_wrap, columns=cols, show="headings")
        for col_id, heading, width, anchor in [
            ("roll", "Roll No", 90, "center"),
            ("name", "Student Name", 400, "w"),
            ("present", "Present", 90, "center"),
            ("absent", "Absent", 90, "center"),
            ("late", "Late", 90, "center"),
            ("rate", "Attendance %", 120, "center"),
        ]:
            self.students_tree.heading(col_id, text=heading)
            self.students_tree.column(col_id, width=width, anchor=anchor)

        scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=scroll.set)
        self.students_tree.tag_configure("AT_RISK", foreground=COLORS["absent"])
        self.students_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.students_tree.bind("<Double-1>", lambda _e: self.edit_selected_student_dialog())

        return frame

    def refresh_students_list(self) -> None:
        search = self.stud_search_var.get().strip().lower()
        at_risk_only = bool(self.at_risk_only_var.get()) if hasattr(self, "at_risk_only_var") else False
        analytics = self.db.get_analytics()

        for item in self.students_tree.get_children():
            self.students_tree.delete(item)

        for stat in analytics.student_stats:
            if search and search not in stat.name.lower() and search not in str(stat.roll_no):
                continue
            is_at_risk = stat.total > 0 and stat.attendance_rate < 75.0
            if at_risk_only and not is_at_risk:
                continue
            rate_str = f"{stat.attendance_rate:.1f}%" if stat.total > 0 else "—"
            tags = ("AT_RISK",) if is_at_risk else ()
            self.students_tree.insert(
                "", "end", values=(stat.roll_no, stat.name, stat.present, stat.absent, stat.late, rate_str), tags=tags
            )

    def add_student_dialog(self) -> None:
        dlg = tk.Toplevel(self.root)
        dlg.title("Add Student")
        dlg.geometry("360x220")
        dlg.configure(bg=COLORS["surface"])
        dlg.transient(self.root)
        dlg.grab_set()

        students = self.db.list_students()
        next_roll = (students[-1].roll_no + 1) if students else 1
        roll_var = tk.StringVar(value=str(next_roll))
        name_var = tk.StringVar()

        tk.Label(dlg, text="Roll Number", fg=COLORS["muted"], bg=COLORS["surface"], font=("Segoe UI", 9, "bold")).pack(pady=(16, 4))
        tk.Entry(dlg, textvariable=roll_var, bg=COLORS["card"], fg=COLORS["text"], relief="flat", bd=5, width=28).pack()

        tk.Label(dlg, text="Full Name", fg=COLORS["muted"], bg=COLORS["surface"], font=("Segoe UI", 9, "bold")).pack(pady=(12, 4))
        name_entry = tk.Entry(dlg, textvariable=name_var, bg=COLORS["card"], fg=COLORS["text"], relief="flat", bd=5, width=28)
        name_entry.pack()
        name_entry.focus_set()

        def submit() -> None:
            try:
                roll = int(roll_var.get().strip())
                student = self.db.add_student(roll, name_var.get())
                dlg.destroy()
                self.refresh_students_list()
                self.load_attendance_roster()
                self.refresh_analytics_cards()
                self.status_var.set(f"Added student {student.name} (Roll {student.roll_no})")
            except Exception as exc:
                messagebox.showerror("Error", str(exc), parent=dlg)

        tk.Button(
            dlg, text="Save Student", command=submit, bg=COLORS["present"], fg="white",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=16, pady=6, cursor="hand2"
        ).pack(pady=18)

    def edit_selected_student_dialog(self) -> None:
        sel = self.students_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a student row to edit.")
            return
        vals = self.students_tree.item(sel[0], "values")
        roll_no, current_name = int(vals[0]), str(vals[1])

        dlg = tk.Toplevel(self.root)
        dlg.title(f"Edit Student — Roll {roll_no}")
        dlg.geometry("360x170")
        dlg.configure(bg=COLORS["surface"])
        dlg.transient(self.root)
        dlg.grab_set()

        name_var = tk.StringVar(value=current_name)
        tk.Label(dlg, text=f"Update Name (Roll {roll_no})", fg=COLORS["muted"], bg=COLORS["surface"], font=("Segoe UI", 9, "bold")).pack(pady=(16, 4))
        entry = tk.Entry(dlg, textvariable=name_var, bg=COLORS["card"], fg=COLORS["text"], relief="flat", bd=5, width=30)
        entry.pack()
        entry.focus_set()

        def submit() -> None:
            try:
                updated = self.db.update_student(roll_no, name_var.get())
                dlg.destroy()
                self.refresh_students_list()
                self.load_attendance_roster()
                self.status_var.set(f"Updated student Roll {roll_no} to {updated.name}")
            except Exception as exc:
                messagebox.showerror("Error", str(exc), parent=dlg)

        tk.Button(
            dlg, text="Update Name", command=submit, bg=COLORS["accent"], fg="white",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=16, pady=6, cursor="hand2"
        ).pack(pady=16)

    def delete_selected_student(self) -> None:
        sel = self.students_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a student row to delete.")
            return
        vals = self.students_tree.item(sel[0], "values")
        roll_no, name = int(vals[0]), vals[1]
        if messagebox.askyesno("Confirm Delete", f"Delete {name} (Roll {roll_no}) and their attendance records?"):
            self.db.delete_student(roll_no)
            self.selected_rolls.discard(roll_no)
            self.refresh_students_list()
            self.load_attendance_roster()
            self.refresh_analytics_cards()
            self.status_var.set(f"Deleted student {name}")

    def import_students_dialog(self) -> None:
        filename = filedialog.askopenfilename(
            title="Select Student Roster Text File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not filename:
            return
        res = self.db.import_students_from_file(filename)
        self.refresh_students_list()
        self.load_attendance_roster()
        self.refresh_analytics_cards()
        messagebox.showinfo("Import Complete", f"Imported {res['imported']} new student(s). Total: {res['total']}.")

    # ---------------- Reports Tab ----------------
    def _build_reports_tab(self) -> tk.Frame:
        frame = tk.Frame(self.content, bg=COLORS["bg"])

        bar = tk.Frame(frame, bg=COLORS["card"], padx=14, pady=10)
        bar.pack(fill="x", pady=(0, 10))

        row1 = tk.Frame(bar, bg=COLORS["card"])
        row1.pack(fill="x")

        tk.Label(row1, text="From", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 5))
        self.rep_from_picker = DatePickerField(row1, initial_date=date.today().replace(day=1))
        self.rep_from_picker.pack(side="left", padx=(0, 12))

        tk.Label(row1, text="To", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 5))
        self.rep_to_picker = DatePickerField(row1)
        self.rep_to_picker.pack(side="left", padx=(0, 12))

        tk.Label(row1, text="Subject", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 5))
        self.rep_subject_var = tk.StringVar(value="All Subjects")
        self.rep_subject_combo = ttk.Combobox(
            row1, textvariable=self.rep_subject_var, values=["All Subjects", *(self.db.list_subjects() or DEFAULT_SUBJECTS)], width=16, state="readonly"
        )
        self.rep_subject_combo.pack(side="left", padx=(0, 12))

        tk.Label(row1, text="Student", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 5))
        self.rep_student_var = tk.StringVar(value="All Students")
        self.rep_student_combo = ttk.Combobox(row1, textvariable=self.rep_student_var, width=20, state="readonly")
        self.rep_student_combo.pack(side="left", padx=(0, 12))

        tk.Label(row1, text="Status", font=("Segoe UI", 9, "bold"), fg=COLORS["muted"], bg=COLORS["card"]).pack(side="left", padx=(0, 5))
        self.rep_status_var = tk.StringVar(value="ALL")
        ttk.Combobox(
            row1, textvariable=self.rep_status_var, values=["ALL", "PRESENT", "ABSENT", "LATE"], width=10, state="readonly"
        ).pack(side="left", padx=(0, 10))

        row2 = tk.Frame(bar, bg=COLORS["card"])
        row2.pack(fill="x", pady=(8, 0))

        tk.Button(
            row2, text="Run Report", command=self.generate_report,
            bg=COLORS["accent"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=14, pady=6, cursor="hand2"
        ).pack(side="left")

        tk.Button(
            row2, text="Export JSON", command=self.export_json_dialog,
            bg=COLORS["card_alt"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=6, cursor="hand2"
        ).pack(side="right", padx=(6, 0))
        tk.Button(
            row2, text="Export PDF", command=self.export_pdf_dialog,
            bg=COLORS["purple"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=6, cursor="hand2"
        ).pack(side="right", padx=(6, 0))
        tk.Button(
            row2, text="Export CSV", command=self.export_csv_dialog,
            bg=COLORS["present"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=6, cursor="hand2"
        ).pack(side="right")

        table_wrap = tk.Frame(frame, bg=COLORS["card"], padx=6, pady=6)
        table_wrap.pack(fill="both", expand=True)

        cols = ("date", "subject", "roll", "name", "status", "notes")
        self.reports_tree = ttk.Treeview(table_wrap, columns=cols, show="headings")
        for col_id, heading, width, anchor in [
            ("date", "Date", 110, "center"),
            ("subject", "Subject", 160, "w"),
            ("roll", "Roll No", 80, "center"),
            ("name", "Student Name", 280, "w"),
            ("status", "Status", 110, "center"),
            ("notes", "Notes", 200, "w"),
        ]:
            self.reports_tree.heading(col_id, text=heading)
            self.reports_tree.column(col_id, width=width, anchor=anchor)

        scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.reports_tree.yview)
        self.reports_tree.configure(yscrollcommand=scroll.set)
        self.reports_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        return frame

    def refresh_student_filter(self) -> None:
        students = self.db.list_students()
        self.student_name_to_roll = {f"{s.roll_no} - {s.name}": s.roll_no for s in students}
        self.rep_student_combo["values"] = ["All Students", *self.student_name_to_roll.keys()]

    def _current_report_filters(self) -> dict[str, object]:
        roll_no = self.student_name_to_roll.get(self.rep_student_var.get()) if hasattr(self, "student_name_to_roll") else None
        return {
            "from_date": self.rep_from_picker.get_date_str(),
            "to_date": self.rep_to_picker.get_date_str(),
            "subject": self.rep_subject_var.get(),
            "roll_no": roll_no,
            "status": self.rep_status_var.get() if hasattr(self, "rep_status_var") else "ALL",
        }

    def generate_report(self) -> None:
        filters = self._current_report_filters()
        records = self.db.query_records(**filters)

        for item in self.reports_tree.get_children():
            self.reports_tree.delete(item)

        for rec in records:
            self.reports_tree.insert("", "end", values=(rec.date, rec.subject, rec.roll_no, rec.student_name, rec.status, rec.notes))

        self.status_var.set(f"Report generated: {len(records)} matching record(s)")

    def export_json_dialog(self) -> None:
        filename = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON File", "*.json")])
        if not filename:
            return
        filters = self._current_report_filters()
        records = self.db.query_records(**filters)
        analytics = self.db.get_analytics(
            from_date=str(filters["from_date"]),
            to_date=str(filters["to_date"]),
            subject=str(filters["subject"]),
        )
        count = export_attendance_json(filename, records, analytics=analytics)
        messagebox.showinfo("JSON Exported", f"Exported {count} attendance record(s) to:\n{filename}")

    def export_csv_dialog(self) -> None:
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV File", "*.csv")])
        if not filename:
            return
        records = self.db.query_records(**self._current_report_filters())
        count = export_attendance_csv(filename, records)
        messagebox.showinfo("CSV Exported", f"Exported {count} attendance record(s) to:\n{filename}")

    def export_pdf_dialog(self) -> None:
        filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Report", "*.pdf")])
        if not filename:
            return
        filters = self._current_report_filters()
        records = self.db.query_records(**filters)
        analytics = self.db.get_analytics(
            from_date=str(filters["from_date"]),
            to_date=str(filters["to_date"]),
            subject=str(filters["subject"]),
        )
        count = export_attendance_pdf(filename, records, analytics=analytics)
        messagebox.showinfo("PDF Exported", f"Exported {count} attendance record(s) to:\n{filename}")

    def refresh_analytics_cards(self) -> None:
        stats = self.db.get_analytics()
        self.kpi_labels["students"][0].configure(text=str(stats.total_students))
        self.kpi_labels["students"][1].configure(text=f"{stats.session_count} recorded session(s)")

        self.kpi_labels["present"][0].configure(text=f"{stats.present_pct:.1f}%")
        self.kpi_labels["present"][1].configure(text=f"{stats.present_count} mark(s)")

        self.kpi_labels["absent"][0].configure(text=f"{stats.absent_pct:.1f}%")
        self.kpi_labels["absent"][1].configure(text=f"{stats.absent_count} mark(s)")

        self.kpi_labels["late"][0].configure(text=f"{stats.late_pct:.1f}%")
        self.kpi_labels["late"][1].configure(text=f"{stats.late_count} mark(s)")


def launch_app(db_path: str | Path = "attendance_system.db", student_file: str | Path = "student.txt") -> None:
    root = tk.Tk()
    db = AttendanceDatabase(db_path)
    AttendanceTrackerApp(root, db, student_file=student_file)
    root.mainloop()
