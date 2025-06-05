
![img_1](images/img_1.png)




# 🧠 Crypto-Tracker: A Python-Based Cryptocurrency Analysis App

**Author:** Raoul Elevitsky  
**Course:** Python Data Developer 2025  
**Final Submission Date:** June 20, 2025  
**GitHub:** [Final-Project-2025](https://github.com/raoul135/Final-Project-2025.git)

---

## 📌 Project Summary

**Crypto-Tracker** is a full-stack Python application built for analyzing, visualizing, and interacting with real-world cryptocurrency data. Powered by data from **CoinGecko** and **Binance**, the app processes and enriches this data with technical indicators and presents it through a dynamic **Tkinter GUI** and insightful **matplotlib** plots.

This project serves as an educational tool for exploring key programming and data analysis concepts while offering a functional, user-friendly crypto tracker.

---

## 🎯 Objectives

This project was created to:

- Apply the full range of skills learned in the Python Data Developer course.
- Work with real-world cryptocurrency APIs.
- Practice end-to-end data processing with pandas and NumPy.
- Design a GUI application with interactive charts.
- Store and manage historical data using PostgreSQL and Pickle.
- Explore personal interest in crypto markets through programming.

---

## 🛠️ Features

✅ **API Integration**  
Fetches metadata and OHLC (Open, High, Low, Close) prices using:
- **CoinGecko API** – metadata, price, volume, market cap
- **Binance API** – historical OHLC prices

✅ **Financial Indicators**
- Percentage price change
- 3-day and 7-day moving averages
- Rolling volatility
- RSI and volume spikes
- Bullish/Bearish crossovers
- Strength score with breakdown

✅ **Visualization**
- Time series plots of price and volatility
- MA crossovers with signal markers
- Descriptive price statistics

✅ **Storage**
- Save and load coins with `.pkl` files
- Insert into normalized PostgreSQL tables with conflict handling

✅ **GUI Interface (Tkinter)**
- Dropdown for coin selection
- Real-time score reports
- Buttons to visualize indicators
- Input to search and process new coins
- Expandable window layout

---

## 🧱 Technologies

| Category       | Stack Used |
|----------------|------------|
| **Language**   | Python 3    |
| **APIs**       | CoinGecko, Binance |
| **Data Analysis** | pandas, NumPy |
| **Visualization** | matplotlib |
| **GUI**        | Tkinter |
| **Database**   | PostgreSQL, psycopg2 |
| **Storage**    | Pickle files |
| **Version Control** | Git + GitHub |

---

## 🧩 Architecture Overview

### 🧠 `CryptoCoin` Class
- Central class that integrates:
  - API handling (`CoinAPIHandler`)
  - Data processing (`CoinDataProcessor`)
- Key Methods:
  - `process_and_store()`
  - `store_to_db()`, `load_from_pickle()`
  - `apply_strength_scores()`

### 🗃️ Database Design
- **`coins` table**: stores metadata
- **`crypto_prices` table**: composite PK (`coin_id`, `date`), includes prices, indicators, and crossover flags
- **`coin_metrics` table**: includes supply and developer/social scores
- **Conflict handling**: partial updates using `COALESCE()` to retain existing values

### 📊 Plotting Functions
- `plot_volatility()`
- `plot_crossover()`
- `describe_price_stats()`

### 🧪 GUI Layout
- Live display of recent data and scores
- Scrollable and dynamic layout
- Event-driven updates with real-time feedback

---
## 📁 Project Structure





## 📁 Folder Overview

```
final-project/
├── G_U_I/
│ ├── Gui_Test.py # Main GUI logic
│ └── images/ # Project images and logo assets
├── Pickle Files/ # Pickled DataFrames (local cache)
├── pg_pass/
│ └── pgpass.config # Local DB credentials
├── Source_Code/
│ ├── data_analysis/
│ │ └── data_analysis.py # Strength score, RSI, volatility logic
│ ├── Json-Files/
│ │ └── binance_map.json # Symbol mappings (Binance ↔ CoinGecko)
│ └── process_coin/
│ ├── oopversion.py # CryptoCoin class (core logic)
│ ├── db_utils.py # PostgreSQL interaction helpers
│ ├── process_coin.py # End-to-end coin processing script
│ └── build_binance_map.py
├── Testfiles/
│ ├── analysis_test.py
│ ├── pickle_upload_test.py
│ └── test_crypto_functions.ipynb
├── requirements.txt
├── README.md                 
```

---

## ▶️ How to Use It

## ⚙️ Setup and Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
   ```
2. Set up your DB login info inside:
   ```
   /pg_pass/pgpass.config
   ```
📄 Create a file named `pgpass.config` and include the following layout:

```ini
[Database]
host=localhost
port=5432
dbname=your_database_name
user=your_username
password=your_password
```
3. Process and Store Data
To fetch and save the latest coin data:
python Source_Code/process_coin/process_coin.py
```
```
4.Launch the GUI
To load, view, and analyze stored coin data:
python G_U_I/Gui_Test.py

   ```bash
   python G_U_I/Crypto_Gui.py
   ```

---

## 🔧 Tools and Libraries Used

Python 3.12

pandas – data manipulation

matplotlib – plotting and visualization

psycopg2 – PostgreSQL integration

tkinter – graphical user interface

requests – API calls

configparser – config file management

pickle – data serialization
---

## 🧱 Future Plans

- [ ] Add better error handling and logging
- [ ] Show analysis directly in the GUI
- [ ] Allow multi-coin comparison in GUI
- [ ] Add basic price prediction using time-series forecasting
- [ ] Add more advanced stats
- [ ] Integrate with Telegram or mail ,sms for notification alert
- [ ] Embed summary reports and visualizations directly into the GUI

---

## 🧑‍🎓 About This Project

This is a solo college project developed during a 1-year adult education course in Python and data development (1 day/week).  
The goal is to apply everything i learned into a real working app — from fetching data to plotting and storing it.

---

## 🚫 Note

This is a **work in progress** and might still have bugs.  
Feel free to use, learn from, or improve it.


