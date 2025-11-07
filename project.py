import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# -----------------------
# Expense Tracker GUI App
# -----------------------
class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker App")
        self.root.geometry("1000x700")
        self.df = pd.DataFrame(columns=["Date", "Category", "Amount", "Note"])

        self.create_widgets()
        self.update_summary()

    def create_widgets(self):
        # Top frame for input
        frm_top = ttk.LabelFrame(self.root, text="Add New Expense", padding=10)
        frm_top.pack(fill="x", padx=10, pady=6)

        ttk.Label(frm_top, text="Date (YYYY-MM-DD):").grid(row=0, column=0, sticky="w")
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(frm_top, textvariable=self.date_var, width=15).grid(row=0, column=1, padx=6)

        ttk.Label(frm_top, text="Category:").grid(row=0, column=2, sticky="w")
        self.cat_var = tk.StringVar()
        ttk.Combobox(frm_top, textvariable=self.cat_var, values=["Food", "Travel", "Shopping", "Bills", "Other"], width=18).grid(row=0, column=3, padx=6)

        ttk.Label(frm_top, text="Amount:").grid(row=0, column=4, sticky="w")
        self.amount_var = tk.StringVar()
        ttk.Entry(frm_top, textvariable=self.amount_var, width=12).grid(row=0, column=5, padx=6)

        ttk.Label(frm_top, text="Note:").grid(row=1, column=0, sticky="w", pady=6)
        self.note_var = tk.StringVar()
        ttk.Entry(frm_top, textvariable=self.note_var, width=50).grid(row=1, column=1, columnspan=3, sticky="w", padx=6)

        ttk.Button(frm_top, text="Add Expense", command=self.add_expense).grid(row=1, column=4, padx=6)
        ttk.Button(frm_top, text="Load CSV", command=self.load_csv).grid(row=1, column=5, padx=6)

        # Middle frame: filters and table
        frm_mid = ttk.LabelFrame(self.root, text="Filter & View", padding=10)
        frm_mid.pack(fill="both", expand=True, padx=10, pady=6)

        # Filters
        ttk.Label(frm_mid, text="From:").grid(row=0, column=0, sticky="w")
        self.from_var = tk.StringVar()
        ttk.Entry(frm_mid, textvariable=self.from_var, width=12).grid(row=0, column=1, padx=6)

        ttk.Label(frm_mid, text="To:").grid(row=0, column=2, sticky="w")
        self.to_var = tk.StringVar()
        ttk.Entry(frm_mid, textvariable=self.to_var, width=12).grid(row=0, column=3, padx=6)

        ttk.Label(frm_mid, text="Category:").grid(row=0, column=4, sticky="w")
        self.filter_cat = tk.StringVar(value="All")
        ttk.Combobox(frm_mid, textvariable=self.filter_cat, values=["All", "Food", "Travel", "Shopping", "Bills", "Other"], width=15).grid(row=0, column=5, padx=6)

        ttk.Button(frm_mid, text="Apply Filters", command=self.apply_filters).grid(row=0, column=6, padx=6)
        ttk.Button(frm_mid, text="Export Filtered CSV", command=self.export_filtered).grid(row=0, column=7, padx=6)

        # Treeview for displaying expenses
        cols = ("Date", "Category", "Amount", "Note")
        self.tree = ttk.Treeview(frm_mid, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="w", width=120 if c != "Note" else 300)
        self.tree.grid(row=1, column=0, columnspan=8, pady=10, sticky="nsew")

        # Make the treeview expandable
        frm_mid.rowconfigure(1, weight=1)
        frm_mid.columnconfigure(7, weight=1)

        # Right frame: summary & chart
        frm_right = ttk.LabelFrame(self.root, text="Summary & Chart", padding=10)
        frm_right.pack(fill="both", padx=10, pady=6)

        # Summary labels
        self.total_label = ttk.Label(frm_right, text="Total: $0.00", font=("TkDefaultFont", 12, "bold"))
        self.total_label.pack(anchor="w", pady=4)
        self.avg_label = ttk.Label(frm_right, text="Average: $0.00", font=("TkDefaultFont", 12, "bold"))
        self.avg_label.pack(anchor="w", pady=4)
        self.records_label = ttk.Label(frm_right, text="Records: 0", font=("TkDefaultFont", 12))
        self.records_label.pack(anchor="w", pady=4)

        # Matplotlib figure for pie chart
        self.fig, self.ax = plt.subplots(figsize=(4, 3), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frm_right)
        self.canvas.get_tk_widget().pack()

        ttk.Button(frm_right, text="Show Pie Chart", command=self.show_pie_chart).pack(pady=6)
        ttk.Button(frm_right, text="Delete Selected", command=self.delete_selected).pack(pady=4)
        ttk.Button(frm_right, text="Clear All", command=self.clear_all).pack(pady=4)

    # --------- Data operations ----------
    def add_expense(self):
        date = self.date_var.get().strip()
        category = self.cat_var.get().strip() or "Other"
        note = self.note_var.get().strip()
        amt_text = self.amount_var.get().strip()

        # Validation
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except Exception:
            messagebox.showerror("Invalid Date", "Date must be in YYYY-MM-DD format.")
            return

        try:
            amount = float(amt_text)
            if amount <= 0:
                raise ValueError
        except Exception:
            messagebox.showerror("Invalid Amount", "Enter a positive numeric amount.")
            return

        # Append to dataframe
        new_row = {"Date": date, "Category": category, "Amount": amount, "Note": note}
        self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=True)
        self.df["Amount"] = self.df["Amount"].astype(float)

        self.refresh_table(self.df)
        self.update_summary()
        self.save_csv("expenses.csv")  # autosave
        # clear inputs
        self.amount_var.set("")
        self.note_var.set("")

    def refresh_table(self, df):
        # clear tree
        for r in self.tree.get_children():
            self.tree.delete(r)
        # insert rows
        for _, row in df.iterrows():
            self.tree.insert("", "end", values=(row["Date"], row["Category"], f"{row['Amount']:.2f}", row["Note"]))

    def apply_filters(self):
        df = self.df.copy()
        from_date = self.from_var.get().strip()
        to_date = self.to_var.get().strip()
        cat = self.filter_cat.get().strip()

        if from_date:
            try:
                fd = datetime.strptime(from_date, "%Y-%m-%d")
                df = df[pd.to_datetime(df["Date"]) >= fd]
            except Exception:
                messagebox.showerror("Invalid Date", "From date must be YYYY-MM-DD")
                return

        if to_date:
            try:
                td = datetime.strptime(to_date, "%Y-%m-%d")
                df = df[pd.to_datetime(df["Date"]) <= td]
            except Exception:
                messagebox.showerror("Invalid Date", "To date must be YYYY-MM-DD")
                return

        if cat and cat != "All":
            df = df[df["Category"] == cat]

        self.refresh_table(df)
        self.update_summary(df)

    def update_summary(self, df=None):
        if df is None:
            df = self.df
        total = np.round(df["Amount"].sum() if not df.empty else 0.0, 2)
        avg = np.round(df["Amount"].mean() if not df.empty else 0.0, 2)
        rec = len(df)
        self.total_label.config(text=f"Total: ${total:.2f}")
        self.avg_label.config(text=f"Average: ${avg:.2f}")
        self.records_label.config(text=f"Records: {rec}")

    def show_pie_chart(self):
        if self.df.empty:
            messagebox.showinfo("No Data", "No expense data to plot.")
            return

        grouped = self.df.groupby("Category")["Amount"].sum()
        if grouped.empty:
            messagebox.showinfo("No Data", "No category data to plot.")
            return

        self.ax.clear()
        labels = grouped.index.tolist()
        sizes = grouped.values.tolist()
        # autopct uses numpy formatting but we avoid specifying colors
        self.ax.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90)
        self.ax.set_title("Spending Distribution by Category")
        self.canvas.draw()

    # --------- File I/O ----------
    def load_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files","*.csv"), ("All files","*.*")])
        if not path:
            return
        try:
            df = pd.read_csv(path, parse_dates=["Date"], dayfirst=False)
            # Ensure columns exist
            expected = {"Date", "Category", "Amount"}
            if not expected.issubset(set(df.columns)):
                messagebox.showerror("Invalid CSV", "CSV must contain Date, Category, Amount columns.")
                return
            # Normalize
            df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
            if "Note" not in df.columns:
                df["Note"] = ""
            df = df[["Date", "Category", "Amount", "Note"]]
            df["Amount"] = df["Amount"].astype(float)
            self.df = df.copy()
            self.refresh_table(self.df)
            self.update_summary()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load CSV:\n{e}")

    def save_csv(self, path):
        try:
            self.df.to_csv(path, index=False)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save CSV:\n{e}")

    def export_filtered(self):
        # Export current view in tree to CSV
        rows = [self.tree.item(r)["values"] for r in self.tree.get_children()]
        if not rows:
            messagebox.showinfo("No Data", "No filtered data to export.")
            return
        df_out = pd.DataFrame(rows, columns=["Date", "Category", "Amount", "Note"])
        # Amount may be string formatted; ensure numeric
        df_out["Amount"] = df_out["Amount"].astype(float)
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")])
        if not path:
            return
        try:
            df_out.to_csv(path, index=False)
            messagebox.showinfo("Exported", f"Filtered data saved to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export:\n{e}")

    # --------- Edit / Delete ----------
    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select", "Select row(s) to delete.")
            return
        for item in selected:
            vals = self.tree.item(item)["values"]
            # Remove one matching row from df (first occurrence)
            cond = (self.df["Date"] == vals[0]) & (self.df["Category"] == vals[1]) & (np.isclose(self.df["Amount"].astype(float), float(vals[2])))
            # If note exists also match
            if "Note" in self.df.columns:
                cond = cond & (self.df["Note"] == vals[3])
            idx = self.df[cond].index
            if not idx.empty:
                self.df = self.df.drop(idx[0]).reset_index(drop=True)
        self.refresh_table(self.df)
        self.update_summary()
        self.save_csv("expenses.csv")

    def clear_all(self):
        if messagebox.askyesno("Clear All", "Are you sure you want to delete all expense records?"):
            self.df = pd.DataFrame(columns=["Date", "Category", "Amount", "Note"])
            self.refresh_table(self.df)
            self.update_summary()
            self.save_csv("expenses.csv")

# -------------------------
# Run the application
# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()
