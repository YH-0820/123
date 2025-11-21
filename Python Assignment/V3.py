import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# --- Data Handling Helper Functions ---
# We use JSON files to store data persistently so it remains after closing the app.

DATA_FILES = {
    "wellness": "wellness_log.json",
    "medication": "medications.json",
    "steps": "step_log.json"
}

def load_data(key):
    """Loads data from a JSON file."""
    filename = DATA_FILES.get(key)
    if not filename or not os.path.exists(filename):
        return [] if key == "medication" else {} # Return appropriate empty structure
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except:
        return [] if key == "medication" else {}

def save_data(key, data):
    """Saves data to a JSON file."""
    filename = DATA_FILES.get(key)
    if filename:
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)

# --- Main Application Class ---

class HealthWellnessApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Health & Wellness Assistant")
        self.geometry("800x600")
        self.configure(bg="#f0f0f0")

        # Style Configuration
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0', font=('Arial', 11))
        style.configure('TButton', font=('Arial', 10, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 18, 'bold'), foreground="#2c3e50")

        # Container for switching frames
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        
        self.frames = {}
        
        # Initialize all pages
        for F in (MainMenu, WellnessLog, BMICalculator, MedicationReminder, StepCounter):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("MainMenu")

    def show_frame(self, page_name):
        """Brings the specified frame to the front."""
        frame = self.frames[page_name]
        frame.tkraise()
        # Refresh data if the frame has a refresh method
        if hasattr(frame, "refresh_data"):
            frame.refresh_data()

# --- Page 1: Main Menu ---

class MainMenu(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Title
        label = ttk.Label(self, text="Health & Wellness Dashboard", style="Header.TLabel")
        label.pack(pady=40)

        # Navigation Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)

        buttons = [
            ("Daily Wellness Log", "WellnessLog"),
            ("BMI & Calorie Calculator", "BMICalculator"),
            ("Medication Reminder", "MedicationReminder"),
            ("Step Counter Log", "StepCounter")
        ]

        for text, page in buttons:
            btn = ttk.Button(btn_frame, text=text, command=lambda p=page: controller.show_frame(p), width=30)
            btn.pack(pady=10, ipady=5)

        # Exit Button
        exit_btn = ttk.Button(self, text="Exit Application", command=controller.quit, width=30)
        exit_btn.pack(pady=20)

# --- Page 2: Daily Wellness Log ---

class WellnessLog(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="Daily Wellness Log", style="Header.TLabel").pack(pady=20)
        
        form_frame = ttk.Frame(self)
        form_frame.pack(pady=10)

        # Inputs
        ttk.Label(form_frame, text="Sleep (hours):").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.sleep_var = tk.DoubleVar()
        ttk.Entry(form_frame, textvariable=self.sleep_var).grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(form_frame, text="Hydration (glasses):").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.water_var = tk.IntVar()
        ttk.Entry(form_frame, textvariable=self.water_var).grid(row=1, column=1, padx=10, pady=5)

        ttk.Label(form_frame, text="Mood:").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.mood_var = tk.StringVar()
        mood_combo = ttk.Combobox(form_frame, textvariable=self.mood_var, state="readonly")
        mood_combo['values'] = ('Happy', 'Energetic', 'Calm', 'Tired', 'Stressed', 'Sad')
        mood_combo.grid(row=2, column=1, padx=10, pady=5)

        ttk.Label(form_frame, text="Reflection / Notes:").grid(row=3, column=0, sticky="nw", padx=10, pady=5)
        self.notes_text = tk.Text(form_frame, height=5, width=30)
        self.notes_text.grid(row=3, column=1, padx=10, pady=5)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Save Entry", command=self.save_entry).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Back to Menu", command=lambda: controller.show_frame("MainMenu")).pack(side="left", padx=10)

    def save_entry(self):
        try:
            # Validate inputs by trying to get the values
            sleep_val = self.sleep_var.get()
            water_val = self.water_var.get()

            # Check for negative numbers
            if sleep_val < 0 or water_val < 0:
                raise ValueError("Negative values not allowed")

            date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            entry = {
                "date": date_str,
                "sleep": sleep_val,
                "hydration": water_val,
                "mood": self.mood_var.get(),
                "notes": self.notes_text.get("1.0", tk.END).strip()
            }
            
            # Load existing, append, save
            data = load_data("wellness")
            if not isinstance(data, list): data = [] # Ensure list format for logs
            data.append(entry)
            save_data("wellness", data)
            
            messagebox.showinfo("Success", "Wellness log saved successfully!")
            self.clear_form()

        except (tk.TclError, ValueError):
            messagebox.showerror("Input Error", "Please enter valid positive numbers for Sleep and Hydration.")

    def clear_form(self):
        self.sleep_var.set(0.0)
        self.water_var.set(0)
        self.mood_var.set('')
        self.notes_text.delete("1.0", tk.END)

# --- Page 3: BMI & Calorie Calculator ---

class BMICalculator(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="BMI & Calorie Calculator", style="Header.TLabel").pack(pady=20)
        
        form_frame = ttk.Frame(self)
        form_frame.pack(pady=10)

        # Inputs
        ttk.Label(form_frame, text="Weight (kg):").grid(row=0, column=0, sticky="w", pady=5)
        self.weight_var = tk.DoubleVar()
        ttk.Entry(form_frame, textvariable=self.weight_var).grid(row=0, column=1, pady=5)

        ttk.Label(form_frame, text="Height (cm):").grid(row=1, column=0, sticky="w", pady=5)
        self.height_var = tk.DoubleVar()
        ttk.Entry(form_frame, textvariable=self.height_var).grid(row=1, column=1, pady=5)

        ttk.Label(form_frame, text="Age:").grid(row=2, column=0, sticky="w", pady=5)
        self.age_var = tk.IntVar()
        ttk.Entry(form_frame, textvariable=self.age_var).grid(row=2, column=1, pady=5)

        ttk.Label(form_frame, text="Gender:").grid(row=3, column=0, sticky="w", pady=5)
        self.gender_var = tk.StringVar(value="Male")
        gender_frame = ttk.Frame(form_frame)
        gender_frame.grid(row=3, column=1, sticky="w")
        ttk.Radiobutton(gender_frame, text="Male", variable=self.gender_var, value="Male").pack(side="left")
        ttk.Radiobutton(gender_frame, text="Female", variable=self.gender_var, value="Female").pack(side="left")

        ttk.Label(form_frame, text="Activity Level:").grid(row=4, column=0, sticky="w", pady=5)
        self.activity_var = tk.StringVar()
        activity_combo = ttk.Combobox(form_frame, textvariable=self.activity_var, state="readonly", width=25)
        activity_combo['values'] = (
            "Sedentary (little exercise)",
            "Lightly active (1-3 days/week)",
            "Moderately active (3-5 days/week)",
            "Very active (6-7 days/week)"
        )
        activity_combo.current(0)
        activity_combo.grid(row=4, column=1, pady=5)

        # Calculate Button
        ttk.Button(self, text="Calculate", command=self.calculate).pack(pady=10)
        
        # Results Area
        self.result_label = ttk.Label(self, text="", font=('Arial', 12))
        self.result_label.pack(pady=10)

        # Back Button
        ttk.Button(self, text="Back to Menu", command=lambda: controller.show_frame("MainMenu")).pack(pady=10)

    def calculate(self):
        try:
            # get() raises TclError if input is not a number (e.g., "abc")
            w = self.weight_var.get()
            h = self.height_var.get()
            age = self.age_var.get()
            gender = self.gender_var.get()
            activity = self.activity_var.get()

            if w <= 0 or h <= 0 or age <= 0:
                raise ValueError
            
            # BMI Calculation
            bmi = w / ((h/100) ** 2)
            
            # BMR Calculation (Mifflin-St Jeor Equation)
            if gender == "Male":
                bmr = (10 * w) + (6.25 * h) - (5 * age) + 5
            else:
                bmr = (10 * w) + (6.25 * h) - (5 * age) - 161

            # TDEE Calculation
            multipliers = {
                "Sedentary (little exercise)": 1.2,
                "Lightly active (1-3 days/week)": 1.375,
                "Moderately active (3-5 days/week)": 1.55,
                "Very active (6-7 days/week)": 1.725
            }
            tdee = bmr * multipliers.get(activity, 1.2)

            result_text = (f"BMI: {bmi:.2f}\n"
                           f"Maintenance Calories: {tdee:.0f} kcal/day\n"
                           f"For Weight Loss: {tdee - 500:.0f} kcal/day")
            
            self.result_label.config(text=result_text, foreground="blue")

        except (ValueError, tk.TclError):
            messagebox.showerror("Input Error", "Please enter valid positive numbers for Weight, Height, and Age.")

# --- Page 4: Medication Reminder ---

class MedicationReminder(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="Medication Manager", style="Header.TLabel").pack(pady=20)

        # Listbox to show meds
        list_frame = ttk.Frame(self)
        list_frame.pack(pady=5, padx=20, fill="both", expand=True)
        
        self.med_listbox = tk.Listbox(list_frame, height=8)
        self.med_listbox.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.med_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.med_listbox.config(yscrollcommand=scrollbar.set)

        # Add New Medication Form
        input_frame = ttk.LabelFrame(self, text="Add New Medication")
        input_frame.pack(pady=10, padx=20, fill="x")

        ttk.Label(input_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5)
        self.med_name = ttk.Entry(input_frame)
        self.med_name.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Time (e.g., 08:00 AM):").grid(row=0, column=2, padx=5, pady=5)
        self.med_time = ttk.Entry(input_frame)
        self.med_time.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Dosage:").grid(row=0, column=4, padx=5, pady=5)
        self.med_dosage = ttk.Entry(input_frame)
        self.med_dosage.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(input_frame, text="Add", command=self.add_medication).grid(row=0, column=6, padx=10)

        # Bottom Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_medication).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Back to Menu", command=lambda: controller.show_frame("MainMenu")).pack(side="left", padx=10)

    def refresh_data(self):
        """Reloads the listbox with data from file."""
        self.med_listbox.delete(0, tk.END)
        meds = load_data("medication")
        for med in meds:
            display_text = f"{med['name']} - {med['dosage']} at {med['time']}"
            self.med_listbox.insert(tk.END, display_text)

    def add_medication(self):
        name = self.med_name.get()
        time = self.med_time.get()
        dosage = self.med_dosage.get()

        if name and time:
            meds = load_data("medication")
            meds.append({"name": name, "time": time, "dosage": dosage})
            save_data("medication", meds)
            
            self.med_name.delete(0, tk.END)
            self.med_time.delete(0, tk.END)
            self.med_dosage.delete(0, tk.END)
            self.refresh_data()
        else:
            messagebox.showwarning("Input Error", "Please enter Name and Time.")

    def delete_medication(self):
        selection = self.med_listbox.curselection()
        if selection:
            index = selection[0]
            meds = load_data("medication")
            del meds[index]
            save_data("medication", meds)
            self.refresh_data()

# --- Page 5: Step Counter Log ---

class StepCounter(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="Step Counter Log", style="Header.TLabel").pack(pady=20)

        # Goal Section
        goal_frame = ttk.Frame(self)
        goal_frame.pack(pady=10)
        
        ttk.Label(goal_frame, text="Daily Goal:").pack(side="left")
        self.goal_var = tk.IntVar(value=10000)
        self.goal_entry = ttk.Entry(goal_frame, textvariable=self.goal_var, width=10)
        self.goal_entry.pack(side="left", padx=5)
        ttk.Button(goal_frame, text="Set Goal", command=self.save_goal).pack(side="left")

        # Progress Display
        self.progress_label = ttk.Label(self, text="Steps Today: 0 / 10000", font=('Arial', 14, 'bold'))
        self.progress_label.pack(pady=20)

        self.progress_bar = ttk.Progressbar(self, orient="horizontal", length=400, mode="determinate")
        self.progress_bar.pack(pady=10)

        # Log Steps Section
        log_frame = ttk.Frame(self)
        log_frame.pack(pady=20)
        
        ttk.Label(log_frame, text="Add Steps:").pack(side="left")
        self.steps_input = ttk.Entry(log_frame, width=10)
        self.steps_input.pack(side="left", padx=5)
        ttk.Button(log_frame, text="Add", command=self.add_steps).pack(side="left")

        # Back Button
        ttk.Button(self, text="Back to Menu", command=lambda: controller.show_frame("MainMenu")).pack(pady=20)

    def refresh_data(self):
        today = datetime.now().strftime("%Y-%m-%d")
        data = load_data("steps")
        
        # Get today's data or initialize
        today_data = data.get(today, {"steps": 0, "goal": 10000})
        
        self.current_steps = today_data["steps"]
        self.current_goal = today_data["goal"]
        
        self.goal_var.set(self.current_goal)
        self.update_ui()

    def update_ui(self):
        self.progress_label.config(text=f"Steps Today: {self.current_steps} / {self.current_goal}")
        if self.current_goal > 0:
            percentage = (self.current_steps / self.current_goal) * 100
            self.progress_bar['value'] = percentage
        else:
            self.progress_bar['value'] = 0

    def save_goal(self):
        try:
            new_goal = self.goal_var.get()
            if new_goal <= 0:
                raise ValueError

            today = datetime.now().strftime("%Y-%m-%d")
            data = load_data("steps")
            
            if today not in data:
                data[today] = {"steps": 0, "goal": new_goal}
            else:
                data[today]["goal"] = new_goal
                
            save_data("steps", data)
            self.refresh_data()
            messagebox.showinfo("Success", "Daily goal updated!")
        except (ValueError, tk.TclError):
            messagebox.showerror("Input Error", "Please enter a valid positive integer for the goal.")

    def add_steps(self):
        try:
            added = int(self.steps_input.get())
            if added <= 0:
                raise ValueError
                
            today = datetime.now().strftime("%Y-%m-%d")
            data = load_data("steps")
            
            if today not in data:
                data[today] = {"steps": 0, "goal": 10000}
            
            data[today]["steps"] += added
            save_data("steps", data)
            
            self.steps_input.delete(0, tk.END)
            self.refresh_data()
        except ValueError:
            messagebox.showerror("Input Error", "Please enter a valid positive number of steps.")

if __name__ == "__main__":
    app = HealthWellnessApp()
    app.mainloop()