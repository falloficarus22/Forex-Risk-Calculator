import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import csv
from datetime import datetime

# ================================
# CFD PIP + VALUE TABLE (PRO)
# ================================

CFD_TABLE = {
    # Forex Majors
    "EURUSD": (10000, 10),
    "GBPUSD": (10000, 10),
    "USDCHF": (10000, 10),
    "AUDUSD": (10000, 10),
    "NZDUSD": (10000, 10),
    "USDCAD": (10000, 10),

    # JPY Pairs
    "USDJPY": (100, 9.1),
    "EURJPY": (100, 9.1),
    "GBPJPY": (100, 9.1),

    # Metals
    "XAUUSD": (10, 1),     # Gold
    "XAGUSD": (10, 0.5),   # Silver

    # Indices
    "US30": (1, 1),
    "US100": (1, 1),
    "GER40": (1, 1),
    "UK100": (1, 1),

    # Crypto CFDs
    "BTCUSD": (1, 1),
    "ETHUSD": (1, 1),
}

HISTORY_PATH = "data/history.json"


# ================================
# Load & Save History
# ================================

def load_history():
    if not os.path.exists("data"):
        os.makedirs("data")

    if not os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "w") as f:
            json.dump([], f)

    with open(HISTORY_PATH, "r") as f:
        return json.load(f)


def save_history(entry):
    history = load_history()
    history.insert(0, entry)  # Most recent first
    history = history[:10]    # Last 10 trades only

    with open(HISTORY_PATH, "w") as f:
        json.dump(history, f, indent=4)


# ================================
# Core Calculation Logic
# ================================

def calculate_single(balance, risk_pct, entry, sl, tp, pair):
    pip_mult, pip_value = CFD_TABLE[pair]

    risk_amount = balance * (risk_pct / 100)
    sl_pips = abs(entry - sl) * pip_mult
    tp_pips = abs(tp - entry) * pip_mult

    if sl_pips == 0:
        return None, "SL cannot equal Entry."

    lot_size = risk_amount / (sl_pips * pip_value)
    reward = tp_pips * pip_value * lot_size
    rr_ratio = reward / risk_amount if risk_amount != 0 else 0

    # required leverage:
    notional_value = lot_size * 100000 if pip_mult == 10000 else lot_size * 100
    leverage_required = notional_value / balance

    result = {
        "Pair": pair,
        "Balance": balance,
        "Risk %": risk_pct,
        "Entry": entry,
        "SL": sl,
        "TP": tp,
        "SL Pips": sl_pips,
        "TP Pips": tp_pips,
        "Lot Size": round(lot_size, 3),
        "Risk Amount": round(risk_amount, 2),
        "Reward": round(reward, 2),
        "R:R": round(rr_ratio, 2),
        "Required Leverage": round(leverage_required, 1)
    }

    return result, None


# ================================
# Export to Excel/CSV
# ================================

def export_to_csv(data):
    if not os.path.exists("exports"):
        os.makedirs("exports")

    filename = f"exports/trade_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    with open(filename, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(data.keys())
        writer.writerow(data.values())

    messagebox.showinfo("Exported", f"File saved:\n{filename}")


# ================================
# GUI Application
# ================================

root = tk.Tk()
root.iconbitmap('icon.ico')
root.title("Forex & CFD Risk Manager PRO")
root.geometry("550x750")
root.resizable(False, False)

tk.Label(root, text="Forex & CFD Risk Management PRO",
         font=("Arial", 18, "bold")).pack(pady=10)

frame = tk.Frame(root)
frame.pack(pady=10)

# User Inputs
labels = [
    "Account Balance:",
    "Risk Percentage (%):",
    "Entry Price:",
    "Stop Loss Price:",
    "Take Profit Price:",
    "Trading Pair:"
]

entry_balance = ttk.Entry(frame, width=25)
entry_risk = ttk.Entry(frame, width=25)
entry_entry = ttk.Entry(frame, width=25)
entry_sl = ttk.Entry(frame, width=25)
entry_tp = ttk.Entry(frame, width=25)

pair_var = tk.StringVar()
pair_dropdown = ttk.Combobox(frame, textvariable=pair_var, width=23, state="readonly")
pair_dropdown["values"] = list(CFD_TABLE.keys())
pair_dropdown.set("EURUSD")

widgets = [
    entry_balance,
    entry_risk,
    entry_entry,
    entry_sl,
    entry_tp,
    pair_dropdown
]

for i, (label_text, widget) in enumerate(zip(labels, widgets)):
    tk.Label(frame, text=label_text, font=("Arial", 12)).grid(row=i, column=0, pady=5, sticky="w")
    widget.grid(row=i, column=1, pady=5)


# ================================
# Calculate Button
# ================================

def on_calculate():
    try:
        balance = float(entry_balance.get())
        risk_pct = float(entry_risk.get())
        entry = float(entry_entry.get())
        sl = float(entry_sl.get())
        tp = float(entry_tp.get())
        pair = pair_var.get()

        result, error = calculate_single(balance, risk_pct, entry, sl, tp, pair)

        if error:
            messagebox.showerror("Error", error)
            return

        save_history(result)

        # Display Results
        text = "\n".join([f"{k}: {v}" for k, v in result.items()])
        result_box.delete("1.0", tk.END)
        result_box.insert(tk.END, text)

    except ValueError:
        messagebox.showerror("Error", "Please enter numeric values.")


tk.Button(root, text="Calculate",
          font=("Arial", 14), bg="#4CAF50", fg="white",
          width=20, command=on_calculate).pack(pady=10)

# Results Box
result_box = tk.Text(root, width=60, height=15, font=("Consolas", 11))
result_box.pack(pady=10)

# Export Button
tk.Button(root, text="Export to Excel (CSV)",
          font=("Arial", 12), bg="#2196F3", fg="white",
          command=lambda: export_to_csv(load_history()[0])
          ).pack(pady=5)

root.mainloop()
