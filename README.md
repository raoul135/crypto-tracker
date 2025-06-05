
![img_1](images/img_1.png)




# 🪙 CryptoCoin Data Tracker – Python-Powered Market Intelligence

**CryptoCoin Data Tracker** is a robust, Python-based application for retrieving, analyzing, storing, and visualizing cryptocurrency data.  
It integrates live market feeds from CoinGecko and Binance, leverages PostgreSQL for structured storage, and provides an intuitive GUI for interactive exploration and analysis.

---

## 🚀 Key Features

- 🔗 **Real-Time Data Integration**  
  Fetches daily price, volume, and market cap from CoinGecko  
  Pulls OHLC (open, high, low, close) data directly from Binance when available

- 📊 **Technical Analysis Indicators**  
  - Daily % change  
  - 3-day and 7-day Simple Moving Averages (SMA)  
  - Rolling volatility  
  - RSI (Relative Strength Index)  
  - Bullish/Bearish crossover detection  
  - Volume spike detection  
  - Multi-metric strength scoring system

- 💾 **Persistent Storage**  
  - Data is stored in a PostgreSQL database  
  - Pickle-based local caching for fast reloads

- 🖥 **Interactive GUI (Tkinter)**  
  - Select and visualize coins from dropdown  
  - Plot trends, crossover points, RSI, volatility, and strength score  
  - Retrieve past data for specific dates  
  - Modern styling with integrated visuals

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


