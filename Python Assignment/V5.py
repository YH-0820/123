import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random
from datetime import datetime

# --- Configuration & Colors ---
COLORS = {
    "bg_main": "#E0F7FA",       # Light Cyan background
    "bg_card": "#FFFFFF",       # White card background
    "primary": "#00695C",       # Dark Teal for headers/buttons
    "secondary": "#00897B",     # Lighter Teal for accents
    "text": "#37474F",          # Dark Blue-Grey for text
    "highlight": "#B2DFDB",     # Light Teal highlight
    "white": "#FFFFFF",
    "error": "#D32F2F"
}

DATA_FILES = {
    "wellness": "wellness_log.json",
    "medication": "medications.json",
    "vitals": "vitals_log.json"  # Changed from steps to vitals
}

HEALTH_TIPS = [
    "💡 Tip: Drink a glass of water before every meal.",
    "💡 Tip: Take a 5-minute stretch break every hour.",
    "💡 Tip: Aim for 7-9 hours of sleep tonight.",
    "💡 Tip: Replace soda with herbal tea or infused water.",
    "💡 Tip: A 10-minute walk can boost your mood instantly.",
    "💡 Tip: Eat a rainbow of fruits and vegetables today.",
    "💡 Tip: Practice deep breathing when you feel stressed."
]

# --- Data Helpers ---
def load_data(key):
    filename = DATA_FILES.get(key)
    if not filename or not os.path.exists(filename):
        return [] if key == "medication" else {}
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except:
        return [] if key == "medication" else {}

def save_data(key, data):
    filename = DATA_FILES.get(key)
    if filename:
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)

# --- Main Application ---
class HealthWellnessApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Health & Wellness Assistant")
        self.geometry("900x750")
        self.configure(bg=COLORS["bg_main"])

        # --- Style Configuration ---
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # General styles
        self.style.configure("TFrame", background=COLORS["bg_main"])
        self.style.configure("Card.TFrame", background=COLORS["bg_card"], relief="flat")
        
        # Label styles
        self.style.configure("TLabel", background=COLORS["bg_card"], foreground=COLORS["text"], font=("Segoe UI", 11))
        self.style.configure("Header.TLabel", background=COLORS["bg_main"], foreground=COLORS["primary"], font=("Segoe UI", 24, "bold"))
        self.style.configure("CardHeader.TLabel", background=COLORS["bg_card"], foreground=COLORS["primary"], font=("Segoe UI", 18, "bold"))
        self.style.configure("SubHeader.TLabel", background=COLORS["bg_card"], foreground=COLORS["secondary"], font=("Segoe UI", 12, "bold"))
        self.style.configure("Tip.TLabel", background=COLORS["bg_main"], foreground=COLORS["secondary"], font=("Segoe UI", 12, "italic"))

        # Button styles
        self.style.configure("Primary.TButton", 
                             font=("Segoe UI", 11, "bold"), 
                             background=COLORS["primary"], 
                             foreground=COLORS["white"], 
                             borderwidth=0, 
                             focuscolor="none")
        self.style.map("Primary.TButton", background=[("active", COLORS["secondary"])])

        self.style.configure("Secondary.TButton", 
                             font=("Segoe UI", 10), 
                             background=COLORS["highlight"], 
                             foreground=COLORS["text"], 
                             borderwidth=0)
        self.style.map("Secondary.TButton", background=[("active", "#80CBC4")])

        # Input styles
        self.style.configure("TEntry", fieldbackground=COLORS["bg_main"], padding=5)
        self.style.configure("TCombobox", fieldbackground=COLORS["bg_main"], padding=5)

        # Container for pages
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.frames = {}
        # Updated list of frames (replaced StepCounter with VitalsTracker)
        for F in (MainMenu, WellnessLog, BMICalculator, MedicationReminder, VitalsTracker):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        self.show_frame("MainMenu")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        if hasattr(frame, "refresh_data"):
            frame.refresh_data()

# --- Helper: create a centered card frame ---
def create_card_frame(parent):
    """Creates a white card-like frame centered in the parent."""
    outer_frame = ttk.Frame(parent, style="TFrame")
    outer_frame.pack(fill="both", expand=True)
    
    # Center the card using grid weights
    outer_frame.grid_rowconfigure(0, weight=1)
    outer_frame.grid_columnconfigure(0, weight=1)
    
    card = ttk.Frame(outer_frame, style="Card.TFrame", padding=30)
    card.grid(row=0, column=0, sticky="nsew", padx=50, pady=50)
    
    # Make card content expandable
    card.columnconfigure(1, weight=1)
    
    return outer_frame, card

# --- Pages ---

class MainMenu(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        center_frame = ttk.Frame(self)
        center_frame.grid(row=0, column=0)
        
        # Header
        header_lbl = ttk.Label(center_frame, text="🌿 Health & Wellness Assistant", style="Header.TLabel")
        header_lbl.pack(pady=(0, 30))

        # Random Health Tip
        self.tip_label = ttk.Label(center_frame, text=random.choice(HEALTH_TIPS), style="Tip.TLabel")
        self.tip_label.pack(pady=(0, 30))

        # Buttons Grid
        btn_frame = ttk.Frame(center_frame)
        btn_frame.pack()

        buttons = [
            ("📝 Daily Wellness Log", "WellnessLog"),
            ("⚖️ BMI & Calorie Calc", "BMICalculator"),
            ("💊 Medication Reminder", "MedicationReminder"),
            ("❤️ Vitals Tracker (BP & HR)", "VitalsTracker") # Changed from Step Counter
        ]

        for text, page in buttons:
            btn = ttk.Button(btn_frame, text=text, style="Primary.TButton", 
                             command=lambda p=page: controller.show_frame(p), width=35)
            btn.pack(pady=10, ipady=8)

        # Exit
        exit_btn = ttk.Button(center_frame, text="Exit Application", style="Secondary.TButton", 
                              command=controller.quit, width=20)
        exit_btn.pack(pady=30)

    def refresh_data(self):
        # Update tip when returning to menu
        self.tip_label.config(text=random.choice(HEALTH_TIPS))

class WellnessLog(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        outer, self.card = create_card_frame(self)
        
        ttk.Label(self.card, text="📝 Daily Wellness Log", style="CardHeader.TLabel").pack(pady=(0, 20))
        
        form_frame = ttk.Frame(self.card, style="Card.TFrame")
        form_frame.pack(fill="x", pady=10)
        form_frame.columnconfigure(1, weight=1)

        self.create_row(form_frame, 0, "Sleep (hours):", "sleep_var", is_num=True)
        self.create_row(form_frame, 1, "Hydration (glasses):", "water_var", is_num=True)
        
        ttk.Label(form_frame, text="Mood:", style="TLabel").grid(row=2, column=0, sticky="w", pady=10)
        self.mood_var = tk.StringVar()
        mood_combo = ttk.Combobox(form_frame, textvariable=self.mood_var, state="readonly", font=("Segoe UI", 11))
        mood_combo['values'] = ('😊 Happy', '⚡ Energetic', '😌 Calm', '😴 Tired', '😫 Stressed', '😢 Sad')
        mood_combo.grid(row=2, column=1, sticky="ew", padx=10)

        ttk.Label(form_frame, text="Reflection:", style="TLabel").grid(row=3, column=0, sticky="nw", pady=10)
        self.notes_text = tk.Text(form_frame, height=4, width=30, font=("Segoe UI", 10), bg=COLORS["bg_main"], relief="flat", padx=5, pady=5)
        self.notes_text.grid(row=3, column=1, sticky="ew", padx=10)

        btn_frame = ttk.Frame(self.card, style="Card.TFrame")
        btn_frame.pack(pady=30, fill="x")
        ttk.Button(btn_frame, text="💾 Save Entry", style="Primary.TButton", command=self.save_entry).pack(side="right")
        ttk.Button(btn_frame, text="⬅ Back", style="Secondary.TButton", command=lambda: controller.show_frame("MainMenu")).pack(side="left")

    def create_row(self, parent, row, label, var_name, is_num=False):
        ttk.Label(parent, text=label, style="TLabel").grid(row=row, column=0, sticky="w", pady=10)
        if is_num:
            var = tk.DoubleVar() if "sleep" in var_name else tk.IntVar()
        else:
            var = tk.StringVar()
        setattr(self, var_name, var)
        ttk.Entry(parent, textvariable=var, font=("Segoe UI", 11)).grid(row=row, column=1, sticky="ew", padx=10)

    def save_entry(self):
        try:
            sleep = self.sleep_var.get()
            water = self.water_var.get()
            if sleep < 0 or water < 0: raise ValueError

            entry = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "sleep": sleep,
                "hydration": water,
                "mood": self.mood_var.get(),
                "notes": self.notes_text.get("1.0", tk.END).strip()
            }
            
            data = load_data("wellness")
            if not isinstance(data, list): data = []
            data.append(entry)
            save_data("wellness", data)
            
            messagebox.showinfo("Success", "Entry Saved! Keep it up! 🌿")
            self.clear_form()
        except (tk.TclError, ValueError):
            messagebox.showerror("Input Error", "Please enter valid positive numbers.")

    def clear_form(self):
        self.sleep_var.set(0.0)
        self.water_var.set(0)
        self.mood_var.set('')
        self.notes_text.delete("1.0", tk.END)

class BMICalculator(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        outer, self.card = create_card_frame(self)
        
        ttk.Label(self.card, text="⚖️ BMI & Calorie Calculator", style="CardHeader.TLabel").pack(pady=(0, 20))

        form_frame = ttk.Frame(self.card, style="Card.TFrame")
        form_frame.pack(fill="x", pady=10)
        form_frame.columnconfigure(1, weight=1)
        form_frame.columnconfigure(3, weight=1)

        self.create_input(form_frame, 0, 0, "Weight (kg):", "weight_var")
        self.create_input(form_frame, 0, 2, "Height (cm):", "height_var")
        self.create_input(form_frame, 1, 0, "Age:", "age_var")
        
        ttk.Label(form_frame, text="Gender:", style="TLabel").grid(row=1, column=2, sticky="w", pady=10)
        self.gender_var = tk.StringVar(value="Male")
        gf = ttk.Frame(form_frame, style="Card.TFrame")
        gf.grid(row=1, column=3, sticky="w")
        ttk.Radiobutton(gf, text="Male", variable=self.gender_var, value="Male").pack(side="left", padx=5)
        ttk.Radiobutton(gf, text="Female", variable=self.gender_var, value="Female").pack(side="left")

        ttk.Label(form_frame, text="Activity:", style="TLabel").grid(row=2, column=0, sticky="w", pady=10)
        self.activity_var = tk.StringVar()
        ac = ttk.Combobox(form_frame, textvariable=self.activity_var, state="readonly", font=("Segoe UI", 11))
        ac['values'] = ("Sedentary", "Lightly active", "Moderately active", "Very active")
        ac.current(0)
        ac.grid(row=2, column=1, columnspan=3, sticky="ew", padx=10)

        ttk.Button(self.card, text="Calculate Metrics", style="Primary.TButton", command=self.calculate).pack(pady=20, fill="x")
        
        self.result_label = ttk.Label(self.card, text="Enter details to see results...", font=("Segoe UI", 12), background=COLORS["highlight"], anchor="center")
        self.result_label.pack(fill="x", ipady=10)

        ttk.Button(self.card, text="⬅ Back", style="Secondary.TButton", command=lambda: controller.show_frame("MainMenu")).pack(pady=20, anchor="w")

    def create_input(self, parent, r, c, label, var_name):
        ttk.Label(parent, text=label, style="TLabel").grid(row=r, column=c, sticky="w", pady=10)
        var = tk.DoubleVar() if "weight" in var_name or "height" in var_name else tk.IntVar()
        setattr(self, var_name, var)
        ttk.Entry(parent, textvariable=var, width=10, font=("Segoe UI", 11)).grid(row=r, column=c+1, sticky="w", padx=10)

    def calculate(self):
        try:
            w, h, age = self.weight_var.get(), self.height_var.get(), self.age_var.get()
            if w <= 0 or h <= 0 or age <= 0: raise ValueError
            
            bmi = w / ((h/100) ** 2)
            bmr = (10 * w) + (6.25 * h) - (5 * age) + (5 if self.gender_var.get() == "Male" else -161)
            
            multipliers = {"Sedentary": 1.2, "Lightly active": 1.375, "Moderately active": 1.55, "Very active": 1.725}
            tdee = bmr * multipliers.get(self.activity_var.get(), 1.2)

            res = f"BMI: {bmi:.2f}  |  Maintenance: {tdee:.0f} kcal  |  Weight Loss: {tdee - 500:.0f} kcal"
            self.result_label.config(text=res, foreground=COLORS["primary"])
        except:
            messagebox.showerror("Error", "Invalid inputs.")

class MedicationReminder(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        outer, self.card = create_card_frame(self)
        
        ttk.Label(self.card, text="💊 Medication Manager", style="CardHeader.TLabel").pack(pady=(0, 15))

        lb_frame = ttk.Frame(self.card, style="Card.TFrame")
        lb_frame.pack(fill="both", expand=True, pady=10)
        
        self.med_listbox = tk.Listbox(lb_frame, height=6, font=("Segoe UI", 11), bg=COLORS["bg_main"], borderwidth=0, highlightthickness=0)
        self.med_listbox.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(lb_frame, orient="vertical", command=self.med_listbox.yview)
        sb.pack(side="right", fill="y")
        self.med_listbox.config(yscrollcommand=sb.set)

        add_frame = ttk.LabelFrame(self.card, text="Add New Medication", padding=15, style="Card.TFrame")
        add_frame.pack(fill="x", pady=15)

        self.create_entry(add_frame, 0, "Name:", "med_name")
        self.create_entry(add_frame, 1, "Time:", "med_time")
        self.create_entry(add_frame, 2, "Dosage:", "med_dosage")
        
        ttk.Button(add_frame, text="Add (+)", style="Primary.TButton", command=self.add_med).grid(row=0, column=2, rowspan=3, padx=20, sticky="ns")

        act_frame = ttk.Frame(self.card, style="Card.TFrame")
        act_frame.pack(fill="x", pady=10)
        ttk.Button(act_frame, text="🗑 Delete Selected", style="Secondary.TButton", command=self.delete_med).pack(side="right")
        ttk.Button(act_frame, text="⬅ Back", style="Secondary.TButton", command=lambda: controller.show_frame("MainMenu")).pack(side="left")

    def create_entry(self, parent, r, label, var_name):
        ttk.Label(parent, text=label, style="TLabel").grid(row=r, column=0, sticky="w", pady=5)
        entry = ttk.Entry(parent, width=20, font=("Segoe UI", 10))
        entry.grid(row=r, column=1, sticky="w", padx=10)
        setattr(self, var_name, entry)

    def refresh_data(self):
        self.med_listbox.delete(0, tk.END)
        for m in load_data("medication"):
            self.med_listbox.insert(tk.END, f"⏰ {m['time']} - {m['name']} ({m['dosage']})")

    def add_med(self):
        n, t, d = self.med_name.get(), self.med_time.get(), self.med_dosage.get()
        if n and t:
            data = load_data("medication")
            data.append({"name": n, "time": t, "dosage": d})
            save_data("medication", data)
            self.med_name.delete(0, tk.END); self.med_time.delete(0, tk.END); self.med_dosage.delete(0, tk.END)
            self.refresh_data()

    def delete_med(self):
        sel = self.med_listbox.curselection()
        if sel:
            data = load_data("medication")
            del data[sel[0]]
            save_data("medication", data)
            self.refresh_data()

# --- NEW PAGE: Vitals Tracker (Replaces Step Counter) ---

class VitalsTracker(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        outer, self.card = create_card_frame(self)
        
        ttk.Label(self.card, text="❤️ Vitals Tracker", style="CardHeader.TLabel").pack(pady=(0, 15))

        # History List
        lb_frame = ttk.Frame(self.card, style="Card.TFrame")
        lb_frame.pack(fill="both", expand=True, pady=10)
        
        self.vitals_listbox = tk.Listbox(lb_frame, height=6, font=("Segoe UI", 11), bg=COLORS["bg_main"], borderwidth=0, highlightthickness=0)
        self.vitals_listbox.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(lb_frame, orient="vertical", command=self.vitals_listbox.yview)
        sb.pack(side="right", fill="y")
        self.vitals_listbox.config(yscrollcommand=sb.set)

        # Input Form
        add_frame = ttk.LabelFrame(self.card, text="Log New Reading", padding=15, style="Card.TFrame")
        add_frame.pack(fill="x", pady=15)

        # Systolic / Diastolic / Pulse
        self.create_entry(add_frame, 0, 0, "Systolic (Top):", "sys_var")
        self.create_entry(add_frame, 0, 2, "Diastolic (Bot):", "dia_var")
        self.create_entry(add_frame, 1, 0, "Pulse (BPM):", "pulse_var")
        
        ttk.Button(add_frame, text="Log Vitals", style="Primary.TButton", command=self.add_vitals).grid(row=1, column=2, padx=20, sticky="ew")

        # Actions
        act_frame = ttk.Frame(self.card, style="Card.TFrame")
        act_frame.pack(fill="x", pady=10)
        ttk.Button(act_frame, text="🗑 Delete Selected", style="Secondary.TButton", command=self.delete_vitals).pack(side="right")
        ttk.Button(act_frame, text="⬅ Back", style="Secondary.TButton", command=lambda: controller.show_frame("MainMenu")).pack(side="left")

    def create_entry(self, parent, r, c, label, var_name):
        ttk.Label(parent, text=label, style="TLabel").grid(row=r, column=c, sticky="w", pady=5)
        var = tk.IntVar()
        setattr(self, var_name, var)
        ttk.Entry(parent, textvariable=var, width=8, font=("Segoe UI", 11)).grid(row=r, column=c+1, sticky="w", padx=10)

    def refresh_data(self):
        self.vitals_listbox.delete(0, tk.END)
        data = load_data("vitals")
        if isinstance(data, list):
            for v in data:
                self.vitals_listbox.insert(tk.END, f"{v['date']} | BP: {v['sys']}/{v['dia']} | HR: {v['pulse']} bpm")

    def add_vitals(self):
        try:
            s = self.sys_var.get()
            d = self.dia_var.get()
            p = self.pulse_var.get()
            
            if s <= 0 or d <= 0 or p <= 0: raise ValueError
            
            entry = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "sys": s,
                "dia": d,
                "pulse": p
            }
            
            data = load_data("vitals")
            if not isinstance(data, list): data = []
            data.append(entry)
            save_data("vitals", data)
            
            # Clear
            self.sys_var.set(0)
            self.dia_var.set(0)
            self.pulse_var.set(0)
            self.refresh_data()
            messagebox.showinfo("Success", "Vitals logged.")
            
        except (ValueError, tk.TclError):
            messagebox.showerror("Error", "Please enter valid positive numbers.")

    def delete_vitals(self):
        sel = self.vitals_listbox.curselection()
        if sel:
            data = load_data("vitals")
            del data[sel[0]]
            save_data("vitals", data)
            self.refresh_data()

if __name__ == "__main__":
    app = HealthWellnessApp()
    app.mainloop()