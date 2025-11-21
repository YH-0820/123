#!/usr/bin/env python3
"""
health_assistant.py

Health & Wellness Assistant Prototype
- A: Daily Wellness Log (simple)
- B: BMI & Calorie Calculator (main requested feature)
- C: Medication Reminder (simple)

Single-file console application with JSON persistence.

Usage:
    python health_assistant.py

Files created (in same folder):
    - wellness_logs.json
    - bmi_history.json
    - meds.json

Author:
    Your group (edit header before submission if required)
"""

import json
import os
import datetime
from typing import Optional, Dict, Any, List

# ---------------------------
# Helper functions
# ---------------------------

def load_json(filename: str) -> Any:
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_json(filename: str, data: Any) -> None:
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def safe_input(prompt: str, required: bool = True) -> str:
    while True:
        val = input(prompt).strip()
        if not val and required:
            print("Input required — please try again.")
            continue
        return val

def parse_float(prompt: str, min_val: Optional[float] = None, max_val: Optional[float] = None) -> float:
    while True:
        s = input(prompt).strip()
        try:
            v = float(s)
            if min_val is not None and v < min_val:
                print(f"Value must be >= {min_val}.")
                continue
            if max_val is not None and v > max_val:
                print(f"Value must be <= {max_val}.")
                continue
            return v
        except ValueError:
            print("Please enter a valid number (e.g., 70.5).")

def parse_int(prompt: str, min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
    while True:
        s = input(prompt).strip()
        try:
            v = int(s)
            if min_val is not None and v < min_val:
                print(f"Value must be >= {min_val}.")
                continue
            if max_val is not None and v > max_val:
                print(f"Value must be <= {max_val}.")
                continue
            return v
        except ValueError:
            print("Please enter a valid integer (e.g., 30).")

# ---------------------------
# A: Daily Wellness Log
# ---------------------------

WELLNESS_FILE = "wellness_logs.json"

def add_wellness_entry():
    print("\n--- Add Daily Wellness Log ---")
    date = safe_input("Date (YYYY-MM-DD) [leave empty for today]: ", required=False)
    if not date:
        date = datetime.date.today().isoformat()
    sleep_hours = parse_float("How many hours did you sleep? ", min_val=0, max_val=24)
    meals = safe_input("Briefly describe meals (or type 'none'): ", required=False)
    hydration = parse_float("Total water intake today (liters): ", min_val=0)
    mood = safe_input("Mood (e.g., happy, tired, anxious): ", required=False)
    notes = safe_input("Notes / reflection (optional): ", required=False)

    entry = {
        "date": date,
        "sleep_hours": sleep_hours,
        "meals": meals,
        "hydration_l": hydration,
        "mood": mood,
        "notes": notes,
        "created_at": datetime.datetime.now().isoformat()
    }

    logs = load_json(WELLNESS_FILE)
    logs.append(entry)
    save_json(WELLNESS_FILE, logs)
    print("Wellness entry saved.")

def view_wellness_entries():
    logs = load_json(WELLNESS_FILE)
    if not logs:
        print("\nNo wellness logs found.")
        return
    print("\n--- Wellness Logs ---")
    for i, e in enumerate(reversed(logs), start=1):
        print(f"[{i}] {e['date']}: Sleep {e['sleep_hours']}h | Hydration {e['hydration_l']}L | Mood: {e.get('mood','')}")
        if e.get("notes"):
            print("    Notes:", e["notes"])

# ---------------------------
# B: BMI & Calorie Calculator
# ---------------------------

BMI_FILE = "bmi_history.json"

def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    # BMI = weight (kg) / (height (m))^2
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m * height_m)
    return bmi

def bmi_category(bmi: float) -> str:
    # Standard WHO categories (adult)
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 25:
        return "Normal (Healthy weight)"
    elif 25 <= bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def bmr_mifflin(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """
    Mifflin-St Jeor equation:
    For men:    BMR = 10*weight + 6.25*height - 5*age + 5
    For women:  BMR = 10*weight + 6.25*height - 5*age - 161
    For other/non-binary: we compute both and average (simple approach)
    """
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    if sex.lower() in ("m", "male"):
        return base + 5
    elif sex.lower() in ("f", "female"):
        return base - 161
    else:
        # average of male and female formula results
        male = base + 5
        female = base - 161
        return (male + female) / 2.0

def activity_multiplier_description() -> str:
    return (
        "Activity levels:\n"
        "  1. Sedentary (little or no exercise) — multiplier 1.2\n"
        "  2. Lightly active (light exercise 1-3 days/week) — multiplier 1.375\n"
        "  3. Moderately active (moderate exercise 3-5 days/week) — multiplier 1.55\n"
        "  4. Very active (hard exercise 6-7 days/week) — multiplier 1.725\n"
        "  5. Extra active (very hard exercise/physical job) — multiplier 1.9\n"
    )

def get_activity_multiplier(choice: int) -> float:
    mapping = {1: 1.2, 2: 1.375, 3: 1.55, 4: 1.725, 5: 1.9}
    return mapping.get(choice, 1.2)

def bmi_calorie_calculator_interface():
    print("\n--- BMI & Calorie Calculator ---")
    name = safe_input("Name (optional): ", required=False)
    age = parse_int("Age (years): ", min_val=5, max_val=120)
    sex = safe_input("Sex (M/F/Other): ", required=True)
    weight = parse_float("Weight (kg): ", min_val=1)
    height = parse_float("Height (cm): ", min_val=30)
    bmi = calculate_bmi(weight, height)
    bmi_rounded = round(bmi, 2)
    category = bmi_category(bmi)

    print(f"\n{name + ' — ' if name else ''}BMI: {bmi_rounded} ({category})")
    # Show a little explanation of BMI calculation steps (digit-by-digit style)
    print("Calculation steps:")
    height_m = height / 100.0
    print(f"  Height in meters = {height} cm / 100 = {height_m:.3f} m")
    print(f"  BMI = weight_kg / (height_m)^2 = {weight} / ({height_m:.3f}^2) = {bmi_rounded}")

    # BMR
    bmr = bmr_mifflin(weight, height, age, sex)
    bmr_rounded = round(bmr, 1)
    print(f"\nEstimated BMR (Mifflin–St Jeor): {bmr_rounded} kcal/day")

    # Activity multiplier
    print("\n" + activity_multiplier_description())
    activity_choice = parse_int("Choose activity level (1-5): ", min_val=1, max_val=5)
    multiplier = get_activity_multiplier(activity_choice)
    maintenance = bmr * multiplier
    maintenance_rounded = round(maintenance, 1)
    print(f"\nEstimated daily calories to MAINTAIN weight: {maintenance_rounded} kcal/day (multiplier {multiplier})")

    # Simple weight loss/gain guidance
    loss_500 = maintenance - 500  # ~0.45 kg/week
    gain_500 = maintenance + 500
    print("\nApproximate targets:")
    print(f"  - Mild weight loss (~0.45 kg/week): ~{round(loss_500,1)} kcal/day")
    print(f"  - Mild weight gain (~0.45 kg/week): ~{round(gain_500,1)} kcal/day")
    print("  (These are rough estimates — consult a professional for personalized plans.)")

    # Save record
    record = {
        "timestamp": datetime.datetime.now().isoformat(),
        "name": name,
        "age": age,
        "sex": sex,
        "weight_kg": weight,
        "height_cm": height,
        "bmi": bmi_rounded,
        "bmi_category": category,
        "bmr": round(bmr,1),
        "activity_multiplier": multiplier,
        "calories_maintenance": maintenance_rounded,
        "calories_loss_approx": round(loss_500,1),
        "calories_gain_approx": round(gain_500,1)
    }

    history = load_json(BMI_FILE)
    history.append(record)
    save_json(BMI_FILE, history)
    print("\nRecord saved to bmi_history.json.")

def view_bmi_history():
    history = load_json(BMI_FILE)
    if not history:
        print("\nNo BMI history found.")
        return
    print("\n--- BMI History (most recent first) ---")
    for i, rec in enumerate(reversed(history), start=1):
        ts = rec.get("timestamp", "unknown")
        print(f"[{i}] {ts} — BMI: {rec.get('bmi')} ({rec.get('bmi_category')}) | Maintenance: {rec.get('calories_maintenance')} kcal")

# ---------------------------
# C: Medication Reminder (simple)
# ---------------------------

MEDS_FILE = "meds.json"

def add_medication():
    print("\n--- Add Medication ---")
    name = safe_input("Medication name: ")
    dose = safe_input("Dose (e.g., 500 mg): ")
    schedule = safe_input("Schedule (e.g., '08:00, 14:00, 20:00' or 'once daily'): ")
    notes = safe_input("Notes (optional): ", required=False)
    med = {
        "id": int(datetime.datetime.now().timestamp()),
        "name": name,
        "dose": dose,
        "schedule": schedule,
        "notes": notes,
        "added_at": datetime.datetime.now().isoformat()
    }
    meds = load_json(MEDS_FILE)
    meds.append(med)
    save_json(MEDS_FILE, meds)
    print("Medication added.")

def view_meds():
    meds = load_json(MEDS_FILE)
    if not meds:
        print("\nNo medications saved.")
        return
    print("\n--- Medication List ---")
    for m in meds:
        print(f"ID: {m['id']} | {m['name']} {m['dose']} | Schedule: {m['schedule']}")
        if m.get("notes"):
            print("   Notes:", m["notes"])

def remove_med():
    meds = load_json(MEDS_FILE)
    if not meds:
        print("\nNo medications to remove.")
        return
    view_meds()
    mid = parse_int("Enter ID of medication to remove: ")
    meds2 = [m for m in meds if m.get("id") != mid]
    if len(meds2) == len(meds):
        print("Medication ID not found.")
    else:
        save_json(MEDS_FILE, meds2)
        print("Medication removed.")

# ---------------------------
# Main menu and app orchestration
# ---------------------------

def app_a_menu():
    while True:
        print("\n--- A: Daily Wellness Log ---")
        print("1) Add entry")
        print("2) View entries")
        print("0) Back to main menu")
        choice = safe_input("Choose: ")
        if choice == "1":
            add_wellness_entry()
        elif choice == "2":
            view_wellness_entries()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")

def app_b_menu():
    while True:
        print("\n--- B: BMI & Calorie Calculator ---")
        print("1) Calculate BMI & calories (new)")
        print("2) View BMI history")
        print("0) Back to main menu")
        choice = safe_input("Choose: ")
        if choice == "1":
            bmi_calorie_calculator_interface()
        elif choice == "2":
            view_bmi_history()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")

def app_c_menu():
    while True:
        print("\n--- C: Medication Reminder ---")
        print("1) Add medication")
        print("2) View medications")
        print("3) Remove medication")
        print("0) Back to main menu")
        choice = safe_input("Choose: ")
        if choice == "1":
            add_medication()
        elif choice == "2":
            view_meds()
        elif choice == "3":
            remove_med()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")

def main_menu():
    print("Welcome to Health & Wellness Assistant (Prototype)")
    while True:
        print("\nMain menu — choose an application:")
        print("A) Daily Wellness Log")
        print("B) BMI & Calorie Calculator")
        print("C) Medication Reminder")
        print("Q) Quit")
        choice = safe_input("Choose (A/B/C/Q): ").strip().lower()
        if choice == "a":
            app_a_menu()
        elif choice == "b":
            app_b_menu()
        elif choice == "c":
            app_c_menu()
        elif choice == "q":
            print("Goodbye — stay healthy!")
            break
        else:
            print("Invalid choice. Please select A, B, C, or Q.")

if __name__ == "__main__":
    main_menu()
