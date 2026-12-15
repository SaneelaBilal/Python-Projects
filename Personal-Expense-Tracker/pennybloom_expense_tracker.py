"""

PennyBloom Expense Tracker — redesigned CustomTkinter desktop app



Install:  pip install customtkinter

Run:      python pennybloom_expense_tracker.py



Expenses are stored in expenses.json beside this script.

"""



import json

import math
import re

import tkinter as tk

from tkinter import messagebox

from pathlib import Path

from datetime import date, datetime





import customtkinter as ctk





# Exact requested palette

BEIGE = "#F5EBDD"

CORAL = "#E96B6B"

BLUE = "#315B8C"

BROWN = "#413333"

WHITE = "#FFFCF7"

INPUT = "#F4EBDD"

MUTED = "#A18F83"

LINE = "#E8DACA"

PALE_BLUE = "#E6EEF6"

PALE_CORAL = "#FCE5DF"



CATEGORIES = ("Food", "Transport", "Education", "Shopping", "Bills", "Other")

DATA_FILE = Path(__file__).with_name("expenses.json")



ctk.set_appearance_mode("light")

ctk.set_default_color_theme("blue")





class Expense:

    def __init__(self, title, amount, category, expense_date=None, expense_id=None):

        self.id = expense_id or datetime.now().strftime("%Y%m%d%H%M%S%f")

        self.title = title.strip()

        self.amount = float(amount)

        self.category = category

        self.date = expense_date or date.today().isoformat()



    def to_dict(self):

        return {"id": self.id, "title": self.title, "amount": self.amount,

                "category": self.category, "date": self.date}



    @classmethod

    def from_dict(cls, data):

        return cls(data.get("title", "Untitled"), data.get("amount", 0),

                   data.get("category", "Other"), data.get("date"), data.get("id"))





class ExpenseTrackerApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("PennyBloom | Personal Finance Journal")

        self.geometry("1120x780")

        self.minsize(900, 650)

        self.configure(fg_color=BEIGE)



        self.expenses = self.load_expenses()

        self.editing_id = None

        self.sort_descending = True

        self.category_filter = "All"

        self.search_text = tk.StringVar()



        self.grid_columnconfigure(0, weight=1)

        self.grid_rowconfigure(1, weight=1)



        self.create_header()

        self.create_dashboard()

        self.refresh_dashboard()

        self.protocol("WM_DELETE_WINDOW", self.on_close)



    # -------------------- Persistence --------------------

    def load_expenses(self):
        if not DATA_FILE.exists():
            return []
        try:
            with DATA_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("The expenses file must contain a JSON list.")
            expenses = []
            for record in data:
                if not isinstance(record, dict):
                    continue
                try:
                    title = str(record.get("title", "Untitled")).strip()
                    amount = float(record.get("amount", 0))
                    category = record.get("category", "Other")
                    expense_date = record.get("date", date.today().isoformat())
                    if not title or not math.isfinite(amount) or amount <= 0:
                        continue
                    if category not in CATEGORIES:
                        category = "Other"
                    datetime.strptime(expense_date, "%Y-%m-%d")
                    expenses.append(Expense(title, amount, category, expense_date, record.get("id")))
                except (TypeError, ValueError, AttributeError):
                    continue
            return expenses
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
            messagebox.showwarning("Load warning", f"Could not read expenses.json. Starting with an empty journal.\n\nDetails: {exc}")
            return []

    def save_expenses(self, show_message=False):
        temp_file = DATA_FILE.with_suffix(DATA_FILE.suffix + ".tmp")
        try:
            with temp_file.open("w", encoding="utf-8") as f:
                json.dump([e.to_dict() for e in self.expenses], f, indent=4, ensure_ascii=False, allow_nan=False)
            temp_file.replace(DATA_FILE)
            if show_message:
                self.toast("Your expenses have been saved.")
            return True
        except (OSError, TypeError, ValueError) as exc:
            try:
                if temp_file.exists():
                    temp_file.unlink()
            except OSError:
                pass
            messagebox.showerror("Save error", f"Unable to save your expenses.\n\nDetails: {exc}")
            return False

    # -------------------- Small UI helpers --------------------

    def label(self, parent, text, size=12, color=BROWN, bold=False, font=None, **kwargs):

        return ctk.CTkLabel(

            parent, text=text, text_color=color,

            font=font or ctk.CTkFont(size=size, weight="bold" if bold else "normal"),

            **kwargs

        )



    def button(self, parent, text, command, color=BLUE, hover=None,

               text_color=WHITE, width=120, height=38):

        return ctk.CTkButton(

            parent, text=text, command=command, width=width, height=height,

            corner_radius=10, fg_color=color, hover_color=hover or color,

            text_color=text_color, font=ctk.CTkFont(size=12, weight="bold")

        )



    def card(self, parent, **kwargs):

        return ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=16,

                            border_width=0, **kwargs)



    def money(self, value):

        return f"Rs {value:,.2f}"



    def toast(self, message):

        if getattr(self, "toast_label", None) is not None:

            try:

                self.toast_label.destroy()

            except tk.TclError:

                pass

        self.toast_label = ctk.CTkLabel(

            self, text=message, fg_color=BROWN, text_color=WHITE,

            corner_radius=10, padx=16, pady=9,

            font=ctk.CTkFont(size=12, weight="bold")

        )

        self.toast_label.place(relx=.5, rely=.975, anchor="s")

        self.after(2200, lambda: self.toast_label.destroy()

                   if self.toast_label.winfo_exists() else None)



    # -------------------- Header / hero --------------------

    def create_header(self):

        hero = ctk.CTkFrame(self, fg_color=BROWN, corner_radius=17)

        hero.grid(row=0, column=0, sticky="ew", padx=10, pady=(15, 9))

        hero.grid_columnconfigure(0, weight=1)



        top = ctk.CTkFrame(hero, fg_color="transparent")

        top.grid(row=0, column=0, sticky="ew", padx=18, pady=(15, 0))

        top.grid_columnconfigure(1, weight=1)



        logo = ctk.CTkFrame(top, fg_color="#E96B6B", corner_radius=5, width=24, height=24)

        logo.grid(row=0, column=0, padx=(0, 10), sticky="w")

        logo.grid_propagate(False)

        self.label(logo, "✳", 18, WHITE, bold=True).place(relx=.5, rely=.48, anchor="center")



        self.label(top, "PENNY BLOOM", 24, WHITE, bold=True,

                   font=ctk.CTkFont(family="Arial", size=23, weight="bold")).grid(

                       row=0, column=1, sticky="w")

        self.button(top, "Desktop app", lambda: None, color=CORAL,

                    hover=CORAL, width=94, height=25).grid(row=0, column=2, sticky="e")



        self.label(hero, "PERSONAL FINANCE JOURNAL", 12, WHITE).grid(

            row=1, column=0, sticky="w", padx=18, pady=(8, 0))

        self.label(hero, "A clearer view of your spending.", 24, WHITE, bold=True,

                   font=ctk.CTkFont(family="Arial", size=26, weight="bold")).grid(

                       row=2, column=0, sticky="w", padx=18, pady=(9, 14))



    # -------------------- Main dashboard --------------------

    def create_dashboard(self):

        body = ctk.CTkFrame(self, fg_color=BEIGE, corner_radius=0)

        body.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        body.grid_columnconfigure(0, weight=1)

        body.grid_rowconfigure(1, weight=1)



        stats = ctk.CTkFrame(body, fg_color="transparent")

        stats.grid(row=0, column=0, sticky="ew", pady=(2, 10))

        for i in range(3):

            stats.grid_columnconfigure(i, weight=1, uniform="stat")



        self.stat_total = self.stat_card(stats, 0, "TOTAL SPENDING", BROWN)

        self.stat_count = self.stat_card(stats, 1, "TRANSACTIONS", BROWN)

        self.stat_highest = self.stat_card(stats, 2, "HIGHEST EXPENSE", BROWN)



        panels = ctk.CTkFrame(body, fg_color="transparent")

        panels.grid(row=1, column=0, sticky="nsew")

        panels.grid_columnconfigure(0, weight=1, uniform="panel")

        panels.grid_columnconfigure(1, weight=1, uniform="panel")

        panels.grid_rowconfigure(0, weight=1)



        self.create_expenses_panel(panels)

        self.create_form_panel(panels)



    def stat_card(self, parent, col, heading, accent):

        box = self.card(parent)

        box.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 6, 6 if col < 2 else 0))

        self.label(box, heading, 11, accent, bold=False).pack(anchor="w", padx=12, pady=(11, 3))

        value = self.label(box, "Rs 0" if col != 1 else "0", 18, BROWN, bold=True)

        value.pack(anchor="w", padx=12, pady=(0, 10))

        return value



    # -------------------- Expense list --------------------

    def create_expenses_panel(self, parent):

        panel = self.card(parent)

        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        panel.grid_columnconfigure(0, weight=1)

        panel.grid_rowconfigure(3, weight=1)



        heading = ctk.CTkFrame(panel, fg_color="transparent")

        heading.grid(row=0, column=0, sticky="ew", padx=13, pady=(13, 8))

        heading.grid_columnconfigure(0, weight=1)

        self.label(heading, "Your expenses", 20, "#0E0D0D", bold=True).grid(row=0, column=0, sticky="w")

        self.label(heading, "Every purchase, thoughtfully accounted for.", 14, MUTED).grid(

            row=1, column=0, sticky="w", pady=(2, 0))



        tools = ctk.CTkFrame(panel, fg_color="transparent")

        tools.grid(row=1, column=0, sticky="ew", padx=13, pady=(0, 8))

        tools.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(

            tools, textvariable=self.search_text, placeholder_text="Search expenses...",

            height=33, fg_color=WHITE, border_color=LINE, text_color="#274A70",

            corner_radius=9, font=ctk.CTkFont(size=11)

        )

        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.search_text.trace_add("write", lambda *_: self.render_expenses())



        self.filter_menu = ctk.CTkOptionMenu(

        tools,

        values=["All"] + list(CATEGORIES),

        command=self.change_filter,

        width=95,

        height=33,

        fg_color=PALE_BLUE,

        button_color=BLUE,

        button_hover_color=BLUE,

        text_color=BLUE,

        dropdown_fg_color=WHITE,

        dropdown_text_color=BROWN,

        corner_radius=8,

        font=ctk.CTkFont(size=10)

        )



        self.filter_menu.set("All")

        self.filter_menu.grid(row=0, column=1)



        # Make only the dropdown arrow white

        self.filter_menu._canvas.itemconfig(

        "dropdown_arrow",

        fill=WHITE

        )



        sortrow = ctk.CTkFrame(panel, fg_color="transparent")

        sortrow.grid(row=2, column=0, sticky="ew", padx=13, pady=(0, 4))

        self.sort_button = self.button(sortrow, "Sort: amount ↓", self.toggle_sort,

                                       color=PALE_BLUE, hover="#D6E3EF",

                                       text_color=BLUE, width=112, height=28)

        self.sort_button.pack(side="right")



        self.rows_frame = ctk.CTkScrollableFrame(

            panel, fg_color="transparent", corner_radius=0,

            scrollbar_button_color="#D8CBBB", scrollbar_button_hover_color=BLUE

        )

        self.rows_frame.grid(row=3, column=0, sticky="nsew", padx=9, pady=(0, 9))

        self.rows_frame.grid_columnconfigure(0, weight=1)



    def change_filter(self, value):

        self.category_filter = value

        self.render_expenses()



    def toggle_sort(self):

        self.sort_descending = not self.sort_descending

        self.sort_button.configure(text="Sort: amount ↓" if self.sort_descending else "Sort: amount ↑")

        self.render_expenses()



    def render_expenses(self):

        if not hasattr(self, "rows_frame"):

            return

        for child in self.rows_frame.winfo_children():

            child.destroy()



        query = self.search_text.get().strip().lower()

        items = [e for e in self.expenses

                 if (self.category_filter == "All" or e.category == self.category_filter)

                 and (query in e.title.lower() or query in e.category.lower() or query in e.date.lower())]

        items.sort(key=lambda e: e.amount, reverse=self.sort_descending)



        if not items:

            self.label(self.rows_frame, "✳", 27, CORAL).pack(pady=(35, 4))

            self.label(self.rows_frame, "Your journal is waiting.", 17, BROWN, bold=True).pack(pady=3)

            self.label(self.rows_frame, "Add an expense or adjust your search.", 11, MUTED).pack(pady=(0, 20))

            return



        for expense in items:

            row = ctk.CTkFrame(self.rows_frame, fg_color="#DEDED5",

                               corner_radius=9, border_width=1, border_color=LINE)

            row.pack(fill="x", pady=3, padx=2)

            row.grid_columnconfigure(0, weight=1)

            info = ctk.CTkFrame(row, fg_color="transparent")

            info.grid(row=0, column=0, sticky="w", padx=10, pady=8)

            self.label(info, expense.title.title(), 14, BROWN, bold=True).pack(anchor="w")

            self.label(info, f"{expense.category}  ·  {expense.date}", 12, MUTED).pack(anchor="w", pady=(2, 0))

            self.label(row, self.money(expense.amount), 12, BLUE, bold=True).grid(

                row=0, column=1, padx=8)

            actions = ctk.CTkFrame(row, fg_color="transparent")

            actions.grid(row=0, column=2, padx=(0, 7))

            ctk.CTkButton(actions, text="Edit", width=45, height=30, corner_radius=7,

                          fg_color=PALE_BLUE, hover_color="#D6E3EF", text_color=BLUE,

                          command=lambda i=expense.id: self.edit_expense(i)).pack(side="left", padx=2)

            ctk.CTkButton(actions, text="×", width=30, height=30, corner_radius=7,

                          fg_color=PALE_CORAL, hover_color="#F7D5CD", text_color=CORAL,

                          command=lambda i=expense.id: self.delete_expense(i)).pack(side="left", padx=2)



    # -------------------- Add / edit form --------------------

    def create_form_panel(self, parent):

        panel = self.card(parent)

        panel.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        panel.grid_columnconfigure(0, weight=1)



        self.form_heading = self.label(panel, "Add an expense", 20, "#100F0F", bold=True)

        self.form_heading.pack(anchor="w", padx=13, pady=(13, 2))

        self.label(panel, "Capture a new transaction.", 12, MUTED).pack(

            anchor="w", padx=13, pady=(0, 12))



        form = ctk.CTkFrame(panel, fg_color="transparent")

        form.pack(fill="x", padx=13, pady=(0, 12))

        form.grid_columnconfigure(0, weight=1)



        self.title_var = tk.StringVar()

        self.amount_var = tk.StringVar()

        self.category_var = tk.StringVar(value="Select Category")

        self.date_var = tk.StringVar(value=date.today().isoformat())



        self.title_entry = self.form_entry(form, 0, "EXPENSE TITLE", "Expense title", self.title_var)

        self.amount_entry = self.form_entry(form, 1, "AMOUNT (RS)", "Amount (Rs)", self.amount_var)



        self.label(form, "CATEGORY", 11, BLUE, bold=True).grid(row=4, column=0, sticky="w", pady=(9, 4))

        self.category_option = ctk.CTkOptionMenu(

            form, values=list(CATEGORIES), variable=self.category_var,

            height=34, fg_color=INPUT, button_color=BLUE, button_hover_color="#274A70",

            text_color=BROWN, dropdown_fg_color=WHITE, dropdown_text_color=BROWN,

            corner_radius=8, font=ctk.CTkFont(size=11)

        )

        self.category_option._canvas.itemconfig(

        "dropdown_arrow",

        fill=WHITE

        )

        self.category_option.grid(row=5, column=0, sticky="ew")



        self.label(form, "DATE", 11, BLUE, bold=True).grid(row=6, column=0, sticky="w", pady=(9, 4))

        self.date_entry = ctk.CTkEntry(

            form, textvariable=self.date_var, placeholder_text="YYYY-MM-DD",

            height=34, fg_color=INPUT, border_color=LINE, text_color=BROWN,

            corner_radius=8, font=ctk.CTkFont(size=11)

        )

        self.date_entry.grid(row=7, column=0, sticky="ew")



        self.submit_button = self.button(form, "＋  Add expense", self.submit_expense,

                                         color=CORAL, hover="#EE7D6A", width=140, height=38)

        self.submit_button.grid(row=8, column=0, sticky="ew", pady=(12, 0))

        self.cancel_button = self.button(form, "Cancel editing", self.reset_form,

                                         color=PALE_BLUE, hover="#D6E3EF",

                                         text_color=BLUE, width=140, height=32)

        self.cancel_button.grid(row=9, column=0, sticky="ew", pady=(6, 0))

        self.cancel_button.grid_remove()



        breakdown = self.card(panel)

        breakdown.pack(fill="x", padx=13, pady=(0, 12))

        self.label(breakdown, "Spending by category", 14, BROWN, bold=True).pack(

            anchor="w", padx=11, pady=(9, 5))

        self.breakdown_frame = ctk.CTkFrame(breakdown, fg_color="transparent")

        self.breakdown_frame.pack(fill="x", padx=11, pady=(0, 8))



    def form_entry(self, parent, row, caption, placeholder, variable):

        self.label(parent, caption, 11, BLUE, bold=True).grid(

            row=row * 2, column=0, sticky="w", pady=(0 if row == 0 else 9, 4))

        entry = ctk.CTkEntry(

            parent, textvariable=variable, placeholder_text=placeholder,

            height=34, fg_color=INPUT, border_color=LINE, text_color=BROWN,

            corner_radius=8, font=ctk.CTkFont(size=11)

        )

        entry.grid(row=row * 2 + 1, column=0, sticky="ew")

        return entry



    # -------------------- Expense actions --------------------

    def submit_expense(self):
        title = self.title_var.get().strip()
        amount_text = self.amount_var.get().strip()
        category = self.category_var.get()
        expense_date = self.date_var.get().strip()

        # A title must contain at least one letter. This rejects numeric-only
        # values (for example, "12345") and punctuation-only values.
        if (not title
                or any(ord(char) < 32 for char in title)
                or not any(char.isalpha() for char in title)):
            messagebox.showwarning(
                "Invalid title",
                "Expense title must contain at least one letter. Numbers-only titles are not allowed."
            )
            self.title_entry.focus()
            return

        # Accept only ordinary positive decimals; reject commas, underscores,
        # signs, scientific notation, and other malformed numeric input.
        if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", amount_text):
            messagebox.showwarning(
                "Invalid amount",
                "Enter a valid positive amount using digits only, with an optional decimal point (e.g. 250 or 250.50)."
            )
            self.amount_entry.focus()
            return
        try:
            amount = float(amount_text)
            if not math.isfinite(amount) or amount <= 0:
                raise ValueError
        except (ValueError, TypeError, OverflowError):
            messagebox.showwarning("Invalid amount", "Amount must be a finite number greater than zero.")
            self.amount_entry.focus()
            return

        if category not in CATEGORIES:
            messagebox.showwarning("Invalid category", "Please select a valid expense category.")
            return

        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", expense_date):
            messagebox.showwarning("Invalid date", "Enter the date in exact YYYY-MM-DD format.")
            self.date_entry.focus()
            return
        try:
            parsed_date = datetime.strptime(expense_date, "%Y-%m-%d")
            if parsed_date.strftime("%Y-%m-%d") != expense_date:
                raise ValueError
        except (ValueError, TypeError):
            messagebox.showwarning("Invalid date", "Enter a real date in YYYY-MM-DD format.")
            self.date_entry.focus()
            return

        old_expenses = [Expense(e.title, e.amount, e.category, e.date, e.id) for e in self.expenses]
        if self.editing_id:
            item = next((e for e in self.expenses if e.id == self.editing_id), None)
            if item is None:
                messagebox.showwarning("Expense not found", "This expense no longer exists.")
                self.reset_form()
                return
            item.title, item.amount = title, amount
            item.category, item.date = category, expense_date
            notice = "Expense updated."
        else:
            self.expenses.append(Expense(title, amount, category, expense_date))
            notice = "Expense added."

        if not self.save_expenses():
            self.expenses = old_expenses
            return
        self.reset_form()
        self.refresh_dashboard()
        self.toast(notice)

    def edit_expense(self, expense_id):

        item = next((e for e in self.expenses if e.id == expense_id), None)

        if not item:

            return

        self.editing_id = expense_id

        self.title_var.set(item.title)

        self.amount_var.set(str(item.amount))

        self.category_var.set(item.category)

        self.date_var.set(item.date)

        self.form_heading.configure(text="Edit expense")

        self.submit_button.configure(text="Save changes")

        self.cancel_button.grid()

        self.title_entry.focus()



    def delete_expense(self, expense_id):

        item = next((e for e in self.expenses if e.id == expense_id), None)

        if item and messagebox.askyesno("Delete expense", f"Delete '{item.title}'?"):

            self.expenses = [e for e in self.expenses if e.id != expense_id]

            if self.editing_id == expense_id:

                self.reset_form()

            self.save_expenses()

            self.refresh_dashboard()

            self.toast("Expense deleted.")



    def reset_form(self):

        self.editing_id = None

        self.title_var.set("")

        self.amount_var.set("")

        self.category_var.set("Food")

        self.date_var.set(date.today().isoformat())

        self.form_heading.configure(text="Add an expense")

        self.submit_button.configure(text="＋  Add expense")

        self.cancel_button.grid_remove()



    # -------------------- Dashboard updates --------------------

    def refresh_dashboard(self):

        total = sum(e.amount for e in self.expenses)

        highest = max(self.expenses, key=lambda e: e.amount, default=None)

        self.stat_total.configure(text=self.money(total))

        self.stat_count.configure(text=str(len(self.expenses)))

        self.stat_highest.configure(text=self.money(highest.amount) if highest else "Rs 0")

        self.render_expenses()

        self.render_breakdown()



    def render_breakdown(self):

        for child in self.breakdown_frame.winfo_children():

            child.destroy()

        totals = {cat: sum(e.amount for e in self.expenses if e.category == cat)

                  for cat in CATEGORIES}

        max_value = max(totals.values(), default=0)

        for category, amount in totals.items():

            line = ctk.CTkFrame(self.breakdown_frame, fg_color="transparent")

            line.pack(fill="x", pady=2)

            self.label(line, category, 10, BROWN).pack(side="left")

            self.label(line, self.money(amount), 9, MUTED).pack(side="right")

            bar = ctk.CTkProgressBar(line, height=5, fg_color=LINE,

                                     progress_color=CORAL if amount else BLUE)

            bar.pack(fill="x", pady=(3, 0))

            bar.set(amount / max_value if max_value else 0)



    def on_close(self):

        self.save_expenses()

        self.destroy()





if __name__ == "__main__":

    app = ExpenseTrackerApp()

    app.mainloop()
