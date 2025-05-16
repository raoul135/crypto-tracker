# 🪙 CryptoCoin Data Tracker (College Project – Work in Progress)

This is a personal learning project built during a Python Developer course.  
It fetches cryptocurrency data from CoinGecko and Binance, stores it in a PostgreSQL database, and shows basic charts and analysis using a GUI and Matplotlib.

---

## 🧰 What It Does

- 📦 Gets price, volume, and market cap data from CoinGecko
- 📈 Gets OHLC (open/high/low/close) data from Binance (if available)
- 🧮 Calculates daily % change and simple moving averages (3 & 7 day)
- 🗃 Stores everything in a PostgreSQL database
- 💾 Saves and reloads data using pickle files
- 🖥 Has a basic GUI (Tkinter) to view and plot your saved coins

---

## 📊 Data Analysis (In Progress)

Some basic analysis functions have been added:
- See price trends, % changes, and moving averages
- Compare different coins (coming soon)
- Get a feel for market behavior over time

🧪 All analysis is done using `pandas` and `matplotlib`.

---

## 📁 Folder Overview

```
final-project/
├── Source_Code/
│   ├── process_coin/       # Main logic (classes, DB, API)
│   ├── Json-Files/         # Symbol map for Binance
│   └── data_analysis/      # Experimental analysis scripts
├── Pickle Files/           # Auto-saved coin data
├── pg_pass/pgpass.config   # DB login info (not pushed to Git)
├── GUI.py                  # Basic GUI for plotting
```

---

## ▶️ How to Use It

1. Clone the repo
2. Install the needed Python packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up your DB login info inside:
   ```
   /pg_pass/pgpass.config
   ```
   📄 Create a file named pgpass.config and include the following layout:

[Database]
host=localhost
port=5432
dbname=your_database_name
user=your_username
password=your_password
Replace each value with your actual PostgreSQL database settings.

4. Run the main process to fetch and store data:
   ```bash
   python Source_Code/process_coin/main.py
   ```

5. Or use the GUI to load and plot existing coin data:
   ```bash
   python GUI.py
   ```

---

## 🔧 Tools and Libraries Used

- Python 3.12
- pandas
- requests
- psycopg2
- matplotlib
- tkinter
- configparser
- pickle

---

## 🧱 Future Plans

- [ ] Add better error handling and logging
- [ ] Show analysis directly in the GUI
- [ ] Add CSV/JSON export
- [ ] Allow multi-coin comparison in GUI
- [ ] Add more advanced stats

---

## 🧑‍🎓 About This Project

This is a solo college project developed during a 1-year adult education course in Python and data development (1 day/week).  
The goal is to apply everything i learned into a real working app — from fetching data to plotting and storing it.

---

## 🚫 Note

This is a **work in progress** and might still have bugs.  
Feel free to use, learn from, or improve it.


