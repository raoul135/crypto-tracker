import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import json
from datetime import datetime
from Source_Code.process_coin.coin_class import CryptoCoin
from Source_Code.coin_insights.coin_visuals import plot_volatility, plot_crossover,calculate_strength_score,plot_rsi,plot_volume_spikes,plot_data,plot_volume_bar
from Source_Code.process_coin.db_utils import load_db_config
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg



PICKLE_DIR = "../Pickle Files"
BINANCE_MAP_PATH = "../Source_Code/Json-Files/binance_map.json"

def get_saved_coin_names(pickle_dir=PICKLE_DIR):
    try:
        files = os.listdir(pickle_dir)
        coin_names = []
        for f in files:
            if f.endswith(".pkl") and "_data" in f:
                name = f.replace("_data2.pkl", "").replace("_data.pkl", "")
                if name not in coin_names:
                    coin_names.append(name)
        return sorted(coin_names)
    except FileNotFoundError:
        return []

def get_all_coins_from_json(json_path=BINANCE_MAP_PATH):
    try:
        with open(json_path, "r") as f:
            coin_map = json.load(f)
        return set(coin_map.keys())
    except Exception as e:
        print(f"Error loading JSON coin map: {e}")
        return set()

class CryptoGUI(tk.Tk):
    def __init__(self, db_config):
        super().__init__()
        self.title("🔥 Crypto Coin Viewer 🔥")
        self.geometry("1100x850")
        self.minsize(1000, 700)
        self.resizable(True, True)
        self.configure(bg="#121212")

        self.db_config = db_config
        self.all_coins = get_all_coins_from_json()
        self.coin_obj = None
        self.coin_var = tk.StringVar()
        self.coin_names = get_saved_coin_names()

        self.plot_canvas = None

        self.create_widgets()

    def create_widgets(self):
        style = ttk.Style(self)
        style.theme_use('clam')

        # Colors
        bg_color = "#121212"
        fg_color = "#E0F7FA"  # light teal
        btn_bg = "#004D40"    # dark teal
        btn_active_bg = "#00796B"
        status_bg = "#004D40"
        status_fg = "#B2DFDB"

        style.configure("TLabel", background=bg_color, foreground=fg_color, font=("Segoe UI", 11))
        style.configure("TButton", font=("Segoe UI Semibold", 11), background=btn_bg, foreground="white")
        style.map("TButton",
                  foreground=[('pressed', 'white'), ('active', status_fg)],
                  background=[('pressed', btn_active_bg), ('active', btn_bg)])
        style.configure("TCombobox", font=("Segoe UI", 11))

        self.configure(bg=bg_color)

        # Top frame with dropdown and refresh
        top_frame = ttk.Frame(self, padding=10)
        top_frame.pack(fill='x')

        ttk.Label(top_frame, text="Select Coin:").grid(row=0, column=0, sticky='w')

        self.dropdown = ttk.Combobox(top_frame, textvariable=self.coin_var, values=self.coin_names, state="readonly", width=25)
        self.dropdown.grid(row=0, column=1, padx=5)
        self.dropdown.bind("<<ComboboxSelected>>", self.on_coin_select)

        refresh_btn = ttk.Button(top_frame, text="🔄 Refresh Coins", command=self.refresh_coin_list)
        refresh_btn.grid(row=0, column=2, padx=5)

        # Search frame
        search_frame = ttk.Frame(self, padding=10)
        search_frame.pack(fill='x')

        ttk.Label(search_frame, text="Type coin name:").grid(row=0, column=0, sticky='w')
        self.search_entry = ttk.Entry(search_frame, width=25)
        self.search_entry.grid(row=0, column=1, padx=5)

        check_btn = ttk.Button(search_frame, text="Check Coin", command=self.check_coin)
        check_btn.grid(row=0, column=2, padx=5)

        process_btn = ttk.Button(search_frame, text="Process Coin", command=self.process_coin)
        process_btn.grid(row=0, column=3, padx=5)

        # Button frame
        btn_frame = ttk.Frame(self, padding=10)
        btn_frame.pack(fill='x')

        plot_btn = ttk.Button(btn_frame, text="📈 Plot Price Data", command=self.plot_selected_coin)
        plot_btn.grid(row=0, column=0, padx=5, pady=5)

        crossover_btn = ttk.Button(btn_frame, text="🔀 Plot Crossover", command=self.plot_crossover)
        crossover_btn.grid(row=0, column=1, padx=5, pady=5)

        volatility_btn = ttk.Button(btn_frame, text="🌪️ Plot Volatility", command=self.plot_volatility)
        volatility_btn.grid(row=0, column=2, padx=5, pady=5)

        print_btn = ttk.Button(btn_frame, text="📝 Show DataFrame", command=self.show_dataframe)
        print_btn.grid(row=0, column=3, padx=5, pady=5)

        strength_btn = ttk.Button(btn_frame, text="💪 Show Strength Score", command=self.show_strength_score)
        strength_btn.grid(row=0, column=4, padx=5, pady=5)

        rsi_btn = ttk.Button(btn_frame, text="📉 Show RSI Chart", command=self.plot_rsi)
        rsi_btn.grid(row=0, column=5, padx=5, pady=5)

        volume_spike_btn = ttk.Button(btn_frame, text="📊 Plot Volume Spikes", command=self.plot_volume_spikes)
        volume_spike_btn.grid(row=0, column=6, padx=5, pady=5)

        plot_volume_bar_btn = ttk.Button(btn_frame, text="📊 Plot Volume Bar", command=self.plot_volume_bar)
        plot_volume_bar_btn.grid(row=0, column=7, padx=5, pady=5)

        # Date filter frame
        date_frame = ttk.Frame(self, padding=10)
        date_frame.pack(fill='x')

        ttk.Label(date_frame, text="Enter date (YYYY-MM-DD):").grid(row=0, column=0, sticky='w')
        self.date_entry = ttk.Entry(date_frame, width=15)
        self.date_entry.grid(row=0, column=1, padx=5)

        date_btn = ttk.Button(date_frame, text="Show Data for Date", command=self.show_data_for_date)
        date_btn.grid(row=0, column=2, padx=5)

        # Selected coin label
        self.selection_label = ttk.Label(self, text="Select a coin from the dropdown above", font=("Segoe UI", 12, "bold"))
        self.selection_label.pack(pady=(10, 5))

        # Content frame for plot and dataframe
        content_frame = ttk.Frame(self)
        content_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Left: plot frame
        self.plot_frame = ttk.Frame(content_frame)
        self.plot_frame.pack(side='left', fill='both', expand=True)

        # Right: text frame for dataframe preview with more width
        right_frame = ttk.Frame(content_frame, width=650)  # increased width from 400 to 550
        right_frame.pack(side='right', fill='y')

        ttk.Label(right_frame, text="DataFrame Preview (last 50 rows):",
                  font=("Segoe UI", 11, "underline"), background=bg_color, foreground=fg_color).pack(anchor='w', pady=(0, 5))

        self.text_box = tk.Text(right_frame, width=80, height=35, font=("Consolas", 10), bg="#2e2e2e", fg="white", wrap='none')  # increased width from 50 to 65
        self.text_box.pack(fill='both', expand=True)
        self.text_box.tag_configure("green", foreground="lightgreen")
        self.text_box.tag_configure("red", foreground="salmon")
        self.text_box.tag_configure("yellow", foreground="khaki")
        self.text_box.tag_configure("bold", font=("Consolas", 12, "bold"))
        self.text_box.tag_configure("header", foreground="cyan", font=("Consolas", 13, "bold"))

        scroll_y = ttk.Scrollbar(right_frame, orient='vertical', command=self.text_box.yview)
        scroll_y.pack(side='right', fill='y')
        self.text_box.configure(yscrollcommand=scroll_y.set)

        scroll_x = ttk.Scrollbar(right_frame, orient='horizontal', command=self.text_box.xview)
        scroll_x.pack(fill='x')
        self.text_box.configure(xscrollcommand=scroll_x.set)

        self.text_box.config(state='disabled')

        # Status bar at bottom
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(self, textvariable=self.status_var, relief='sunken', anchor='w',
                               background=status_bg, foreground=status_fg)
        status_bar.pack(fill='x', side='bottom')

    def get_saved_coin_names(pickle_dir=PICKLE_DIR):
        try:
            files = os.listdir(pickle_dir)
            coin_names = []
            for f in files:
                if f.endswith(".pkl") and "_data" in f:
                    name = f.replace("_data2.pkl", "").replace("_data.pkl", "")
                    if name not in coin_names:
                        coin_names.append(name)
            return sorted(coin_names)
        except FileNotFoundError:
            return []

    def get_all_coins_from_json(json_path=BINANCE_MAP_PATH):
        try:
            with open(json_path, "r") as f:
                coin_map = json.load(f)
            return set(coin_map.keys())
        except Exception as e:
            print(f"Error loading JSON coin map: {e}")
            return set()


    def check_coin(self):
        coin_name = self.search_entry.get().strip().lower()
        if not coin_name:
            messagebox.showwarning("Input Error", "Please enter a coin name.")
            return
        if coin_name in self.all_coins:
            messagebox.showinfo("Coin Available", f"'{coin_name}' is available.\nClick 'Process Coin' to fetch data.")
            self.status_var.set(f"Coin '{coin_name}' found in database.")
        else:
            messagebox.showerror("Coin Not Found", f"'{coin_name}' is NOT available in the database.")
            self.status_var.set(f"Coin '{coin_name}' not found.")

    def process_coin(self):
        coin_name = self.search_entry.get().strip().lower()
        if not coin_name:
            messagebox.showwarning("Input Error", "Please enter a coin name.")
            return
        if coin_name not in self.all_coins:
            messagebox.showerror("Coin Not Found", f"'{coin_name}' is NOT available in the database.")
            self.status_var.set(f"Coin '{coin_name}' not found. Cannot process.")
            return

        self.status_var.set(f"Processing coin '{coin_name}'... Please wait.")
        self.update_idletasks()
        try:
            crypto_coin = CryptoCoin(coin_name, self.db_config)
            crypto_coin.process_and_store(days=365)
            self.status_var.set(f"Processed and saved data for '{coin_name}'. Refreshing list...")

            self.refresh_coin_list()
            self.dropdown.set(coin_name)
            self.coin_obj = crypto_coin
            self.selection_label.config(text=f"Selected coin: {coin_name}")
            self.show_dataframe()
        except Exception as e:
            messagebox.showerror("Processing Error", f"Failed to process coin '{coin_name}':\n{e}")
            self.status_var.set(f"Error processing '{coin_name}'.")

    def refresh_coin_list(self):
        self.coin_names = get_saved_coin_names()
        self.dropdown['values'] = self.coin_names
        self.status_var.set(f"Coin list refreshed: {len(self.coin_names)} coins found.")

    def on_coin_select(self, event=None):
        selected = self.coin_var.get()
        self.selection_label.config(text=f"Selected coin: {selected}")
        self.status_var.set(f"Coin selected: {selected}")
        self.text_box.config(state='normal')
        self.text_box.delete(1.0, tk.END)
        self.text_box.config(state='disabled')
        self.coin_obj = None

    def load_coin_object(self):
        coin = self.coin_var.get()
        if not coin:
            messagebox.showwarning("No Selection", "Please select a coin first.")
            return None
        if self.coin_obj is None or self.coin_obj.coin_name != coin:
            try:
                self.coin_obj = CryptoCoin(coin, self.db_config)
                self.coin_obj.load_from_pickle()
                self.status_var.set(f"Loaded data for {coin}.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load data for {coin}:\n{e}")
                self.status_var.set(f"Failed to load data for {coin}.")
                return None
        return self.coin_obj

    def embed_plot(self, fig):
        if self.plot_canvas:
            self.plot_canvas.get_tk_widget().destroy()

        self.plot_canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.plot_canvas.draw()
        self.plot_canvas.get_tk_widget().pack(fill='both', expand=True)

    def plot_selected_coin(self):
        coin_obj = self.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            try:
                fig = plot_data(coin_obj.df, coin_obj.coin_name, return_figure=True)
                if fig:
                    self.embed_plot(fig)
                    self.status_var.set(f"Plotted price data for {coin_obj.coin_name}.")
                else:
                    messagebox.showwarning("Plot Error", "Plot function did not return a figure.")
            except Exception as e:
                messagebox.showerror("Plot Error", f"Failed to plot data:\n{e}")
                self.status_var.set("Plotting failed.")
        else:
            messagebox.showwarning("No Data", "No data available to plot.")
            self.status_var.set("No data to plot.")

    def plot_crossover(self):
        coin_obj = self.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            try:
                fig = plot_crossover(coin_obj.df, coin_obj.coin_name, return_figure=True)
                if fig:
                    self.embed_plot(fig)
                    self.status_var.set(f"Plotted crossover for {coin_obj.coin_name}.")
                else:
                    messagebox.showwarning("Plot Error", "Plot function did not return a figure.")
            except Exception as e:
                messagebox.showerror("Plot Error", f"Failed to plot crossover:\n{e}")
                self.status_var.set("Plotting crossover failed.")
        else:
            messagebox.showwarning("No Data", "No data available to plot crossover.")
            self.status_var.set("No data for crossover.")

    def plot_volatility(self):
        coin_obj = self.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            try:
                fig = plot_volatility(coin_obj.df, coin_obj.coin_name, return_figure=True)  # update plot_volatility to return figure
                if fig:
                    self.embed_plot(fig)
                    self.status_var.set(f"Plotted volatility for {coin_obj.coin_name}.")
                else:
                    messagebox.showwarning("Plot Error", "Plot function did not return a figure.")
            except Exception as e:
                messagebox.showerror("Plot Error", f"Failed to plot volatility:\n{e}")
                self.status_var.set("Plotting volatility failed.")
        else:
            messagebox.showwarning("No Data", "No data available to plot volatility.")
            self.status_var.set("No data for volatility.")

    def plot_volume_bar(self):
        coin_obj = app.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            try:
                fig = plot_volume_bar(coin_obj.df, coin_obj.coin_name, return_figure=True)
                if fig:
                    app.embed_plot(fig)
                    app.status_var.set(f"Plotted volume bar chart for {coin_obj.coin_name}.")
                else:
                    messagebox.showwarning("Plot Error", "Plot function did not return a figure.")
            except Exception as e:
                messagebox.showerror("Plot Error", f"Failed to plot volume bar:\n{e}")
                app.status_var.set("Volume bar plot failed.")
        else:
            messagebox.showwarning("No Data", "No data available to plot volume bar.")
            app.status_var.set("No data to plot volume bar.")

    def plot_rsi(self):
        coin_obj = self.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            if 'rsi' not in coin_obj.df.columns:
                messagebox.showwarning("Missing Data", "RSI has not been calculated for this coin.")
                return

            try:
                fig = plot_rsi(coin_obj.df, coin_obj.coin_name, return_figure=True)
                if fig:
                    self.embed_plot(fig)
                    self.status_var.set(f"Plotted RSI for {coin_obj.coin_name}.")
                else:
                    messagebox.showwarning("Plot Error", "Could not create RSI plot.")
            except Exception as e:
                messagebox.showerror("Plot Error", f"Failed to plot RSI:\n{e}")
                self.status_var.set("RSI plot failed.")
        else:
            messagebox.showwarning("No Data", "No data available to plot RSI.")
            self.status_var.set("No data to plot RSI.")

    from termcolor import colored
    from colorama import init
    init()

    def show_strength_score(self):
        coin_obj = self.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            try:
                df = coin_obj.df.dropna(subset=['ma_3', 'ma_7', 'volatility', 'rsi'])
                if len(df) < 7:
                    raise ValueError("Not enough recent rows with complete data to calculate strength score.")

                score, label, breakdown = calculate_strength_score(df)

                max_score = 5
                bar_width = 50
                filled = int((score / max_score) * bar_width)
                bar_visual = "█" * filled + "-" * (bar_width - filled)

                self.text_box.config(state='normal')
                self.text_box.delete(1.0, "end")

                self.text_box.insert("end", "🧠  STRENGTH SCORE REPORT FOR: ", "header")
                self.text_box.insert("end", f"{coin_obj.coin_name.upper()}\n", "bold")
                self.text_box.insert("end",
                                     "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n",
                                     "header")
                self.text_box.insert("end", f"📊 Score: {score}   |  🔥 Label: {label}\n", "bold")
                self.text_box.insert("end", f"📈 Visual Score Bar: [{bar_visual}]  ({score:.2f} / 5)\n", "green")
                self.text_box.insert("end",
                                     "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n",
                                     "header")

                def insert_metric(text, tag=""):
                    self.text_box.insert("end", text + "\n", tag)

                insert_metric(
                    f"📉 Avg % Change    ➜  {breakdown['avg_pct_change']}%    ➜  {breakdown['pct_change_contrib']}",
                    "green")

                insert_metric(
                    f"📊 Price > MA7     ➜  {breakdown['last_price']} > {breakdown['ma_7']}   ➜  {breakdown['ma_7_contrib']}",
                    "red" if "below" in breakdown['ma_7_contrib'] else "green")

                insert_metric(
                    f"📊 Price > MA3     ➜  {breakdown['last_price']} > {breakdown['ma_3']}   ➜  {breakdown['ma_3_contrib']}",
                    "red" if "below" in breakdown['ma_3_contrib'] else "green")

                insert_metric(
                    f"🌪  Volatility      ➜  {breakdown['avg_volatility']}   ➜  {breakdown['volatility_contrib']}",
                    "green")

                insert_metric(
                    f"📈 Bullish Crosses ➜  {breakdown['bullish_crosses']}   ➜  {breakdown['bullish_contrib']}",
                    "green")

                insert_metric(
                    f"📉 Bearish Crosses ➜  {breakdown['bearish_crosses']}   ➜  {breakdown['bearish_contrib']}",
                    "red")

                insert_metric(f"📏 RSI             ➜  {breakdown['rsi']}   ➜  {breakdown['rsi_contrib']}", "green")

                insert_metric(
                    f"📍 Price Percentile ➜  {breakdown['price_percentile']}%   ➜  {breakdown['percentile_contrib']}",
                    "green" if "low" in breakdown['percentile_contrib'] else "red" if "high" in breakdown[
                        'percentile_contrib'] else "orange")

                insert_metric(
                    f"🔊 Volume Spikes   ➜  {breakdown['volume_spike_days']}   ➜  {breakdown['volume_spike_contrib']}",
                    "green")

                self.text_box.insert("end",
                                     "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n",
                                     "header")
                self.text_box.config(state='disabled')

                self.status_var.set(f"Strength score for {coin_obj.coin_name}: {score} ({label})")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to calculate strength score:\n{e}")
                self.status_var.set("Error calculating strength score.")
        else:
            messagebox.showwarning("No Data", "Please load a coin first.")
            self.status_var.set("No data to calculate strength.")

    def show_dataframe(self):
        coin_obj = self.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            # Show last 50 rows but including high, low, open, close if available
            df = coin_obj.df.tail(50)
            display_cols = ['date', 'price', 'open', 'high', 'low', 'close', 'ma_3', 'ma_7', 'pct_change']
            # Keep only columns that exist
            df_display = df[[c for c in display_cols if c in df.columns]]
            df_str = df_display.to_string(index=False)
            self.text_box.config(state='normal')
            self.text_box.delete(1.0, tk.END)
            self.text_box.insert(tk.END, df_str)
            self.text_box.config(state='disabled')
            self.status_var.set(f"Showing last 50 rows of DataFrame for {coin_obj.coin_name}.")
        else:
            messagebox.showwarning("No Data", "No data available to display.")
            self.status_var.set("No data to display.")

    def plot_volume_spikes(self):
        coin_obj = self.load_coin_object()
        if coin_obj and coin_obj.df is not None and not coin_obj.df.empty:
            if 'volume_spike' not in coin_obj.df.columns:
                messagebox.showwarning("Missing Data", "Volume spikes not calculated for this coin.")
                return

            try:
                fig = plot_volume_spikes(coin_obj.df, coin_obj.coin_name, return_figure=True)
                if fig:
                    self.embed_plot(fig)
                    self.status_var.set(f"Plotted volume spikes for {coin_obj.coin_name}.")
                else:
                    messagebox.showwarning("Plot Error", "Could not generate volume spike plot.")
            except Exception as e:
                messagebox.showerror("Plot Error", f"Failed to plot volume spikes:\n{e}")
                self.status_var.set("Volume spike plot failed.")
        else:
            messagebox.showwarning("No Data", "No data available to plot volume.")
            self.status_var.set("No data to plot volume.")

    def show_data_for_date(self):
        date_str = self.date_entry.get().strip()
        if not date_str:
            messagebox.showwarning("Input Error", "Please enter a date in YYYY-MM-DD format.")
            return

        try:
            query_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Input Error", "Invalid date format. Use YYYY-MM-DD.")
            return

        coin_obj = self.load_coin_object()
        if coin_obj is None or coin_obj.df is None or coin_obj.df.empty:
            messagebox.showwarning("No Data", "No data loaded to search.")
            return

        df_date = coin_obj.df[coin_obj.df['date'] == query_date]

        if df_date.empty:
            messagebox.showinfo("No Data", f"No data found for {query_date}.")
            self.text_box.config(state='normal')
            self.text_box.delete(1.0, tk.END)
            self.text_box.config(state='disabled')
            self.status_var.set(f"No data for {query_date}.")
        else:
            display_cols = ['date', 'price', 'open', 'high', 'low', 'close', 'ma_3', 'ma_7', 'pct_change']
            df_display = df_date[[c for c in display_cols if c in df_date.columns]]
            df_str = df_display.to_string(index=False)
            self.text_box.config(state='normal')
            self.text_box.delete(1.0, tk.END)
            self.text_box.insert(tk.END, df_str)
            self.text_box.config(state='disabled')
            self.status_var.set(f"Showing data for {query_date}.")

if __name__ == "__main__":
    # Load DB config here
    db_config = load_db_config('../pg_pass/pgpass.config')

    app = CryptoGUI(db_config=db_config)
    app.mainloop()







