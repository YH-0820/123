#!/usr/bin/env python3
"""
Health & Wellness Assistant (GUI)
Includes:
 A) Daily Wellness Log (+ delete entry + CSV export)
 B) BMI & Calorie Calculator (+ delete history)
 C) Medication Reminder (+ delete entry + CSV export)
"""

import json
import os
import datetime
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# ---------------------------
# File paths
# ---------------------------

DATA_DIR = os.path.dirname(os.path.abspath(__file__))

WELLNESS_FILE = os.path.join(DATA_DIR, "wellness_logs.json")
BMI_FILE = os.path.join(DATA_DIR, "bmi_history.json")
MEDS_FILE = os.path.join(DATA_DIR, "meds.json")


# ---------------------------
# JSON helpers
# ---------------------------

def load_json(filename):
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------
# BMI & BMR calculations
# ---------------------------

def calculate_bmi(weight, height):
    height_m = height / 100
    if height_m <= 0:
        return 0
    return weight / (height_m ** 2)


def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def bmr_mifflin(weight, height, age, sex):
    base = 10 * weight + 6.25 * height - 5 * age
    if sex.lower() in ["m", "male"]:
        return base + 5
    elif sex.lower() in ["f", "female"]:
        return base - 161
    else:
        return base - 80  # average of male and female


ACTIVITY_MAP = {
    "Sedentary (little or no exercise)": 1.2,
    "Lightly active (1-3 days/week)": 1.375,
    "Moderately active (3-5 days/week)": 1.55,
    "Very active (6-7 days/week)": 1.725,
    "Extra active (physical job)": 1.9
}


# ---------------------------
# MAIN GUI CLASS
# ---------------------------

class HealthAssistant(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Health & Wellness Assistant")
        self.geometry("1000x650")
        self.minsize(900, 600)

        tab = ttk.Notebook(self)
        tab.pack(fill="both", expand=True)

        # Create 3 tabs
        self.page_a = ttk.Frame(tab)
        self.page_b = ttk.Frame(tab)
        self.page_c = ttk.Frame(tab)

        tab.add(self.page_a, text="A: Daily Wellness Log")
        tab.add(self.page_b, text="B: BMI & Calorie Calculator")
        tab.add(self.page_c, text="C: Medication Reminder")

        self.build_page_a()
        self.build_page_b()
        self.build_page_c()

    # ****************************************************************************************
    # A — Daily Wellness Log
    # ****************************************************************************************

    def build_page_a(self):
        left = ttk.Frame(self.page_a)
        left.pack(side="left", fill="y", padx=10, pady=10)

        right = ttk.Frame(self.page_a)
        right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        ttk.Label(left, text="Add Wellness Entry", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        self.a_date = tk.StringVar()
        self.a_sleep = tk.StringVar()
        self.a_meals = tk.StringVar()
        self.a_water = tk.StringVar()
        self.a_mood = tk.StringVar()

        def add_field(label, var):
            ttk.Label(left, text=label).pack(anchor="w")
            ttk.Entry(left, textvariable=var).pack(fill="x", pady=2)

        add_field("Date (YYYY-MM-DD):", self.a_date)
        add_field("Sleep hours:", self.a_sleep)
        add_field("Meals:", self.a_meals)
        add_field("Water intake (L):", self.a_water)
        add_field("Mood:", self.a_mood)

        ttk.Label(left, text="Notes:").pack(anchor="w")
        self.a_notes_text = tk.Text(left, height=5)
        self.a_notes_text.pack(fill="x")

        ttk.Button(left, text="Save Entry", command=self.save_wellness).pack(fill="x", pady=5)
        ttk.Button(left, text="Delete Selected Entry", command=self.delete_wellness).pack(fill="x", pady=5)
        ttk.Button(left, text="Export to CSV", command=self.export_wellness).pack(fill="x", pady=5)

        # Right side table
        columns = ("date", "sleep", "water", "mood", "meals", "notes", "created")
        self.tree_a = ttk.Treeview(right, columns=columns, show="headings")

        for c in columns:
            self.tree_a.heading(c, text=c.title())
            self.tree_a.column(c, width=120)

        self.tree_a.pack(fill="both", expand=True)
        self.refresh_wellness()

    def save_wellness(self):
        date = self.a_date.get().strip()
        if date == "":
            date = datetime.date.today().isoformat()

        try:
            datetime.date.fromisoformat(date)
        except:
            messagebox.showerror("Error", "Invalid date format.")
            return

        try:
            sleep = float(self.a_sleep.get())
            water = float(self.a_water.get())
        except:
            messagebox.showerror("Error", "Sleep and water must be numbers.")
            return

        entry = {
            "date": date,
            "sleep": sleep,
            "meals": self.a_meals.get(),
            "water": water,
            "mood": self.a_mood.get(),
            "notes": self.a_notes_text.get("1.0", "end").strip(),
            "created": datetime.datetime.now().isoformat()
        }

        data = load_json(WELLNESS_FILE)
        data.append(entry)
        save_json(WELLNESS_FILE, data)

        messagebox.showinfo("Saved", "Wellness entry saved.")
        self.refresh_wellness()

    def delete_wellness(self):
        selected = self.tree_a.selection()
        if not selected:
            messagebox.showinfo("Select", "Select a row to delete.")
            return

        if not messagebox.askyesno("Confirm", "Delete this entry?"):
            return

        vals = self.tree_a.item(selected[0], "values")
        created_at = vals[-1]  # last column

        data = load_json(WELLNESS_FILE)
        data = [d for d in data if d["created"] != created_at]
        save_json(WELLNESS_FILE, data)

        messagebox.showinfo("Deleted", "Entry deleted.")
        self.refresh_wellness()

    def refresh_wellness(self):
        for i in self.tree_a.get_children():
            self.tree_a.delete(i)

        for e in reversed(load_json(WELLNESS_FILE)):
            self.tree_a.insert("", "end", values=(
                e["date"], e["sleep"], e["water"], e["mood"],
                e["meals"], e["notes"], e["created"]
            ))

    def export_wellness(self):
        data = load_json(WELLNESS_FILE)
        if not data:
            messagebox.showinfo("No Data", "No entries to export.")
            return

        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if not path:
            return

        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date", "sleep", "meals", "water", "mood", "notes", "created"])
            for e in data:
                w.writerow([e["date"], e["sleep"], e["meals"], e["water"], e["mood"], e["notes"], e["created"]])

        messagebox.showinfo("Exported", "Wellness log exported.")

    # ****************************************************************************************
    # B — BMI & Calorie Calculator
    # ****************************************************************************************

    def build_page_b(self):
        left = ttk.Frame(self.page_b)
        left.pack(side="left", fill="y", padx=10, pady=10)

        right = ttk.Frame(self.page_b)
        right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        ttk.Label(left, text="BMI Calculator", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        self.b_name = tk.StringVar()
        self.b_age = tk.StringVar()
        self.b_sex = tk.StringVar(value="Male")
        self.b_weight = tk.StringVar()
        self.b_height = tk.StringVar()
        self.b_activity = tk.StringVar(value=list(ACTIVITY_MAP.keys())[0])

        def add_field(lbl, var):
            ttk.Label(left, text=lbl).pack(anchor="w")
            ttk.Entry(left, textvariable=var).pack(fill="x", pady=2)

        add_field("Name:", self.b_name)
        add_field("Age:", self.b_age)
        ttk.Label(left, text="Sex:").pack(anchor="w")
        ttk.Combobox(left, textvariable=self.b_sex, values=["Male", "Female", "Other"], state="readonly").pack(fill="x")

        add_field("Weight (kg):", self.b_weight)
        add_field("Height (cm):", self.b_height)

        ttk.Label(left, text="Activity:").pack(anchor="w")
        ttk.Combobox(left, textvariable=self.b_activity, values=list(ACTIVITY_MAP.keys()), state="readonly").pack(fill="x")

        ttk.Button(left, text="Calculate BMI", command=self.calculate_bmi).pack(fill="x", pady=5)
        ttk.Button(left, text="Delete Selected History", command=self.delete_bmi).pack(fill="x", pady=5)

        ttk.Label(right, text="Results:", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.b_output = tk.Text(right, height=8, state="disabled", wrap="word")
        self.b_output.pack(fill="x", pady=5)

        ttk.Label(right, text="BMI History:", font=("Segoe UI", 11, "bold")).pack(anchor="w")

        cols = ("timestamp", "name", "age", "sex", "weight", "height", "bmi", "category", "maintenance")
        self.tree_b = ttk.Treeview(right, columns=cols, show="headings")

        for c in cols:
            self.tree_b.heading(c, text=c.title())
            self.tree_b.column(c, width=110)

        self.tree_b.pack(fill="both", expand=True)
        self.refresh_bmi()

    def calculate_bmi(self):
        try:
            age = int(self.b_age.get())
            weight = float(self.b_weight.get())
            height = float(self.b_height.get())
        except:
            messagebox.showerror("Error", "Age, weight, height must be numbers.")
            return

        sex = self.b_sex.get()
        activity = ACTIVITY_MAP[self.b_activity.get()]

        bmi = calculate_bmi(weight, height)
        category = bmi_category(bmi)
        bmr = bmr_mifflin(weight, height, age, sex)
        maintenance = bmr * activity

        # Display
        self.b_output.config(state="normal")
        self.b_output.delete("1.0", "end")
        self.b_output.insert("end", f"BMI: {bmi:.2f} ({category})\n")
        self.b_output.insert("end", f"BMR: {bmr:.1f} kcal/day\n")
        self.b_output.insert("end", f"Maintenance Calories: {maintenance:.1f} kcal/day\n")
        self.b_output.insert("end", f"Weight Loss Target: {maintenance - 500:.1f} kcal/day\n")
        self.b_output.insert("end", f"Weight Gain Target: {maintenance + 500:.1f} kcal/day\n")
        self.b_output.config(state="disabled")

        record = {
            "timestamp": datetime.datetime.now().isoformat(),
            "name": self.b_name.get(),
            "age": age,
            "sex": sex,
            "weight": weight,
            "height": height,
            "bmi": round(bmi, 2),
            "category": category,
            "maintenance": round(maintenance, 1)
        }

        data = load_json(BMI_FILE)
        data.append(record)
        save_json(BMI_FILE, data)

        self.refresh_bmi()

    def delete_bmi(self):
        selected = self.tree_b.selection()
        if not selected:
            messagebox.showinfo("Select", "Select a row to delete.")
            return

        if not messagebox.askyesno("Confirm", "Delete this BMI entry?"):
            return

        timestamp = self.tree_b.item(selected[0], "values")[0]

        data = load_json(BMI_FILE)
        data = [d for d in data if d["timestamp"] != timestamp]
        save_json(BMI_FILE, data)

        self.refresh_bmi()

    def refresh_bmi(self):
        for i in self.tree_b.get_children():
            self.tree_b.delete(i)

        for r in reversed(load_json(BMI_FILE)):
            self.tree_b.insert("", "end", values=(
                r["timestamp"], r["name"], r["age"], r["sex"], r["weight"],
                r["height"], r["bmi"], r["category"], r["maintenance"]
            ))

    # ****************************************************************************************
    # C — Medication Reminder
    # ****************************************************************************************

    def build_page_c(self):
        top = ttk.Frame(self.page_c)
        top.pack(side="top", fill="x", padx=10, pady=10)

        bottom = ttk.Frame(self.page_c)
        bottom.pack(side="bottom", fill="both", expand=True, padx=10, pady=10)

        self.c_name = tk.StringVar()
        self.c_dose = tk.StringVar()
        self.c_sched = tk.StringVar()
        self.c_notes = tk.StringVar()

        ttk.Label(top, text="Name:").grid(row=0, column=0)
        ttk.Entry(top, textvariable=self.c_name).grid(row=0, column=1)

        ttk.Label(top, text="Dose:").grid(row=1, column=0)
        ttk.Entry(top, textvariable=self.c_dose).grid(row=1, column=1)

        ttk.Label(top, text="Schedule:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.c_sched).grid(row=0, column=3)

        ttk.Label(top, text="Notes:").grid(row=1, column=2)
        ttk.Entry(top, textvariable=self.c_notes).grid(row=1, column=3)

        ttk.Button(top, text="Add Medication", command=self.save_med).grid(row=0, column=4, padx=10)
        ttk.Button(top, text="Remove Selected", command=self.delete_med).grid(row=1, column=4, padx=10)
        ttk.Button(top, text="Export to CSV", command=self.export_med).grid(row=0, column=5, padx=10)

        cols = ("id", "name", "dose", "schedule", "notes", "added")
        self.tree_c = ttk.Treeview(bottom, columns=cols, show="headings")

        for c in cols:
            self.tree_c.heading(c, text=c.title())
            self.tree_c.column(c, width=150)

        self.tree_c.pack(fill="both", expand=True)
        self.refresh_med()

    def save_med(self):
        name = self.c_name.get()
        if name.strip() == "":
            messagebox.showerror("Error", "Medication name required.")
            return

        med = {
            "id": int(datetime.datetime.now().timestamp()),
            "name": name,
            "dose": self.c_dose.get(),
            "schedule": self.c_sched.get(),
            "notes": self.c_notes.get(),
            "added": datetime.datetime.now().isoformat()
        }

        data = load_json(MEDS_FILE)
        data.append(med)
        save_json(MEDS_FILE, data)

        messagebox.showinfo("Saved", "Medication added.")
        self.refresh_med()

    def delete_med(self):
        selection = self.tree_c.selection()
        if not selection:
            messagebox.showinfo("Select", "Select a medication to delete.")
            return

        if not messagebox.askyesno("Confirm", "Delete this medication?"):
            return

        med_id = self.tree_c.item(selection[0], "values")[0]

        data = load_json(MEDS_FILE)
        data = [d for d in data if str(d["id"]) != str(med_id)]
        save_json(MEDS_FILE, data)

        self.refresh_med()

    def export_med(self):
        data = load_json(MEDS_FILE)
        if not data:
            messagebox.showinfo("No Data", "Nothing to export.")
            return

        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if not path:
            return

        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "name", "dose", "schedule", "notes", "added"])
            for m in data:
                w.writerow([m["id"], m["name"], m["dose"], m["schedule"], m["notes"], m["added"]])

        messagebox.showinfo("Exported", "Medication list exported.")

    def refresh_med(self):
        for row in self.tree_c.get_children():
            self.tree_c.delete(row)

        for m in load_json(MEDS_FILE):
            self.tree_c.insert("", "end", values=(
                m["id"], m["name"], m["dose"], m["schedule"], m["notes"], m["added"]
            ))


# ---------------------------
# MAIN
# ---------------------------

def ensure_files():
    for f in [WELLNESS_FILE, BMI_FILE, MEDS_FILE]:
        if not os.path.exists(f):
            save_json(f, [])


if __name__ == "__main__":
    ensure_files()
    app = HealthAssistant()
    app.mainloop()
