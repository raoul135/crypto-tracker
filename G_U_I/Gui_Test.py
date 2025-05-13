import tkinter as tk
from tkinter import ttk, messagebox
import os
from Source_Code.process_coin.oopversion import CryptoCoin
from Source_Code.data_analysis.data_analysis import *

# Directory where .pkl files are stored
PICKLE_DIR = "../Pickle Files"

# Get coin names from the pickle filenames
def get_saved_coin_names(pickle_dir=PICKLE_DIR):
    try:
        files = os.listdir(pickle_dir)
        coin_names = []
        for f in files:
            if f.endswith(".pkl") and "_data" in f:
                name = f.replace("_data2.pkl", "").replace("_data.pkl", "")
                if name not in coin_names:
                    coin_names.append(name)
        return coin_names
    except FileNotFoundError:
        return []

# Event handler for dropdown selection
def on_coin_select(event):
    selected = coin_var.get()
    label.config(text=f"You selected: {selected}")

# Global variable to store the current coin object
coin_obj = None

# Button: Plot basic price data
def plot_selected_coin():
    global coin_obj
    coin = coin_var.get()
    if not coin:
        messagebox.showwarning("No Selection", "Please select a coin first.")
        return
    try:
        if coin_obj is None or coin_obj.coin_name != coin:
            coin_obj = CryptoCoin(coin)
            coin_obj.load_from_pickle()

        if coin_obj.df is not None and not coin_obj.df.empty:
            coin_obj.plot_data()
        else:
            messagebox.showwarning("No Data", f"No data found for {coin}.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to plot data:\n{e}")
        print(e)

# Button: Print DataFrame
def print_coin_df():
    global coin_obj
    coin = coin_var.get()
    if not coin:
        messagebox.showwarning("No Selection", "Please select a coin first.")
        return
    try:
        if coin_obj is None or coin_obj.coin_name != coin:
            coin_obj = CryptoCoin(coin)
            coin_obj.load_from_pickle()

        if coin_obj.df is not None and not coin_obj.df.empty:
            print(f"\n📄 DataFrame for {coin}:\n")
            print(coin_obj.df)
        else:
            print(f"⚠️ No data available for {coin}.")
    except Exception as e:
        print(f"⚠️ Failed to print DataFrame: {e}")

# 🔴 NEW Button: Plot Volatility
def plot_volatility_gui():
    global coin_obj
    coin = coin_var.get()
    if not coin:
        messagebox.showwarning("No Selection", "Please select a coin first.")
        return
    try:
        if coin_obj is None or coin_obj.coin_name != coin:
            coin_obj = CryptoCoin(coin)
            coin_obj.load_from_pickle()

        if coin_obj.df is not None and not coin_obj.df.empty:
            plot_volatility(coin_obj.df, coin_obj.coin_name)  # Calls your plot_volatility function
        else:
            messagebox.showwarning("No Data", f"No data found for {coin}.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to plot volatility:\n{e}")
        print(e)


def plot_crossover_gui():
    global coin_obj
    coin = coin_var.get()
    if not coin:
        messagebox.showwarning("No Selection", "Please select a coin first.")
        return
    try:
        if coin_obj is None or coin_obj.coin_name != coin:
            coin_obj = CryptoCoin(coin)
            coin_obj.load_from_pickle()

        if coin_obj.df is not None and not coin_obj.df.empty:
            plot_crossover(coin_obj.df, coin_obj.coin_name)  # ✅ updated!
        else:
            messagebox.showwarning("No Data", f"No data found for {coin}.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to plot crossover:\n{e}")
        print(e)

# GUI Setup
root = tk.Tk()
root.title("Crypto Coin Viewer")
root.geometry("340x300")

coin_var = tk.StringVar()
coin_names = get_saved_coin_names()

dropdown = ttk.Combobox(root, textvariable=coin_var, values=coin_names, state="readonly")
dropdown.pack(pady=10)
dropdown.bind("<<ComboboxSelected>>", on_coin_select)

label = tk.Label(root, text="Select a coin from the list")
label.pack()

plot_button = tk.Button(root, text="Plot Coin Data", command=plot_selected_coin)
plot_button.pack(pady=5)

print_button = tk.Button(root, text="Print DataFrame to Console", command=print_coin_df)
print_button.pack(pady=5)

crossover_button = tk.Button(root, text="Plot Crossover", command=plot_crossover_gui)
crossover_button.pack(pady=5)
# 🔴 New Button
volatility_button = tk.Button(root, text="Plot Volatility", command=plot_volatility_gui)
volatility_button.pack(pady=5)

root.mainloop()


