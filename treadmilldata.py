import pandas as pd
import matplotlib.pyplot as plt
from tkinter import Tk, filedialog
import numpy as np

# --- File Selection ---
Tk().withdraw()
file_path = filedialog.askopenfilename(
    title="Select Excel File",
    filetypes=[("Excel files", "*.xlsx *.xls")]
)

if not file_path:
    raise ValueError("No file selected!")

# --- Load Raw Data ---
df_raw = pd.read_excel(file_path, header=None)

# Find row where column A contains "time"
time_row_index = df_raw[df_raw.iloc[:, 0].astype(str).str.lower().str.contains("time")].index
if len(time_row_index) == 0:
    raise ValueError("Could not find a row with 'time' in column A.")
time_row = time_row_index[0]

# Read data with correct header
df = pd.read_excel(file_path, header=time_row + 1)
df.columns = df.columns.str.strip()

# --- Extract Variables ---
time = df.iloc[:, 0]

# Foot 1 data
grf1_x = df.iloc[:, 1]
grf1_y = df.iloc[:, 2]
grf1_z = df.iloc[:, 3]
cop1_x = df.iloc[:, 4]
cop1_y = df.iloc[:, 5]
cop1_z = df.iloc[:, 6]

# Foot 2 data
grf2_x = df.iloc[:, 10]
grf2_y = df.iloc[:, 11]
grf2_z = df.iloc[:, 12]
cop2_x = df.iloc[:, 13]
cop2_y = df.iloc[:, 14]
cop2_z = df.iloc[:, 15]

# --- Compute Resultant Forces ---
res1 = np.sqrt(grf1_x**2 + grf1_y**2 + grf1_z**2)
res2 = np.sqrt(grf2_x**2 + grf2_y**2 + grf2_z**2)

# --- Plot GRF Foot 1 ---
plt.figure(figsize=(8, 5))
plt.plot(time, grf1_x, label='GRF1 X')
plt.plot(time, grf1_y, label='GRF1 Y')
plt.plot(time, grf1_z, label='GRF1 Z')
plt.title("Foot 1 - GRF Components")
plt.xlabel("Time (s)")
plt.ylabel("Force (N)")
plt.legend()
plt.grid(True)

# --- Plot GRF Foot 2 ---
plt.figure(figsize=(8, 5))
plt.plot(time, grf2_x, label='GRF2 X')
plt.plot(time, grf2_y, label='GRF2 Y')
plt.plot(time, grf2_z, label='GRF2 Z')
plt.title("Foot 2 - GRF Components")
plt.xlabel("Time (s)")
plt.ylabel("Force (N)")
plt.legend()
plt.grid(True)

# --- Plot Vertical GRFs (Foot 1 vs Foot 2) ---
plt.figure(figsize=(8, 5))
plt.plot(time, grf1_y, label='Foot 1 Vertical (Y)')
plt.plot(time, grf2_y, label='Foot 2 Vertical (Y)')
plt.title("Vertical GRF - Foot 1 vs Foot 2")
plt.xlabel("Time (s)")
plt.ylabel("Vertical Force (N)")
plt.legend()
plt.grid(True)

# --- Plot Resultant GRFs (Foot 1 vs Foot 2) ---
plt.figure(figsize=(8, 5))
plt.plot(time, res1, label='Foot 1 Resultant')
plt.plot(time, res2, label='Foot 2 Resultant')
plt.title("Resultant GRF - Foot 1 vs Foot 2")
plt.xlabel("Time (s)")
plt.ylabel("Resultant Force (N)")
plt.legend()
plt.grid(True)

# --- Helper Function: Find contact events ---
def find_contact_events(force_y, threshold=5):
    """Return list of (start_idx, end_idx) tuples for contact periods."""
    contact = force_y > threshold
    contact_diff = np.diff(contact.astype(int))
    starts = np.where(contact_diff == 1)[0] + 1
    ends = np.where(contact_diff == -1)[0] + 1

    # Handle edge cases where contact starts/ends at dataset edges
    if contact.iloc[0]:
        starts = np.insert(starts, 0, 0)
    if contact.iloc[-1]:
        ends = np.append(ends, len(contact) - 1)
    return list(zip(starts, ends))

# --- Plot CoP trajectories per contact for each foot ---
def plot_cop_per_contact(foot_label, cop_x, cop_z, grf_y):
    events = find_contact_events(grf_y)
    if not events:
        print(f"No contacts detected for {foot_label}.")
        return
    for i, (start, end) in enumerate(events, start=1):
        plt.figure(figsize=(6, 6))
        plt.plot(cop_x[start:end], cop_z[start:end], 'o-', markersize=3)
        plt.title(f"{foot_label} CoP Trajectory - Contact {i}")
        plt.xlabel("CoP X (mm)")
        plt.ylabel("CoP Z (mm)")
        plt.grid(True)
        plt.axis("equal")

# --- Foot 1 CoP contacts ---
plot_cop_per_contact("Foot 1", cop1_x, cop1_z, grf1_y)

# --- Foot 2 CoP contacts ---
plot_cop_per_contact("Foot 2", cop2_x, cop2_z, grf2_y)

plt.show()
