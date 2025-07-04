![img_1](images/img_1.png)

# 🧠 Crypto-Tracker: A Python-Based Cryptocurrency Analysis App

**Author:** Raoul Elevitsky  
**Course:** Python Data Developer 2025  
**Final Submission Date:** June 20, 2025  
**GitHub:** [Final-Project-2025](https://github.com/raoul135/Final-Project-2025.git)

---

## 📌 Project Summary

**Crypto-Tracker** is a full-stack Python application that fetches, analyzes, and visualizes real-time and historical cryptocurrency data using APIs from **CoinGecko** and **Binance**. It combines Python’s core data libraries with a user-friendly **Tkinter GUI**, offering detailed technical analysis through dynamic plots and computed strength scores.

The app demonstrates modular software development using APIs, object-oriented design, pandas-based data enrichment, PostgreSQL integration, and interactive visual feedback.

---

## 🎯 Objectives

- Build an end-to-end Python app using real cryptocurrency market data  
- Practice key course concepts including APIs, pandas, NumPy, and GUI design  
- Create reusable, testable components (OOP)  
- Store data both locally (Pickle) and relationally (PostgreSQL)  
- Enable users to explore coin trends with minimal technical knowledge  
- Apply project structure, data validation, and clean visualization  

---

## 🛠️ Key Features

✅ **API Integration**  
- CoinGecko: metadata, prices, volume, market cap  
- Binance: OHLC data  

✅ **Data Enrichment & Indicators**  
- Percentage change, moving averages  
- RSI, volatility, volume spikes  
- Bullish/bearish crossovers  
- Composite strength score with breakdown  

✅ **Visualization (Matplotlib)**  
- Volatility + price dual-axis plots  
- MA crossovers with signal markers  
- RSI and volume spike charts  
- Descriptive statistics  

✅ **Data Storage**  
- `.pkl` files for fast local testing  
- PostgreSQL (normalized schema with COALESCE updates)  
- Conflict handling on key updates  

✅ **Tkinter GUI**  
- Dropdown for coin selection  
- Scrollable output with score breakdown  
- Buttons for real-time plots  
- Input field to add new coins  
- Integrated date picker for historical analysis  

---

## 🧱 Technologies Used

| Category        | Tools & Libraries           |
|-----------------|-----------------------------|
| Programming     | Python 3.12                 |
| Data Analysis   | pandas, NumPy               |
| APIs            | CoinGecko, Binance          |
| Visualization   | matplotlib                  |
| GUI             | Tkinter                     |
| Storage         | Pickle                      |
| Database        | PostgreSQL, psycopg2        |
| Config Handling | configparser                |
| Scheduling      | schedule                    |
| Version Control | Git + GitHub                |

---

## 🧩 Architecture Overview

### 🔧 `CryptoCoin` Class
The core object in the system — inherits from:
- `CoinAPIHandler`: API communication
- `CoinDataProcessor`: indicator generation

Key methods:
- `process_and_store()`  
- `connect_to_db()`, `store_to_db()`  
- `save_to_pickle()`, `load_from_pickle()`  
- `apply_strength_scores()`  

### 🗄️ Database Design (PostgreSQL)
- `coins`: metadata for each coin  
- `crypto_prices`: daily data with indicators (composite PK: `coin_id`, `date`)  
- `coin_metrics`: supply and social scores  
- All updates handled with `ON CONFLICT` and `COALESCE()` to preserve existing values

### 📈 Plotting Toolkit
- `plot_volatility()`, `plot_volume_spikes()`  
- `plot_rsi()`, `plot_crossover()`  
- `plot_data()` (combined OHLC and indicators)  
- `describe_price_stats()` for terminal summary  

### 🖥️ GUI Layout (`Crypto_Gui.py`)
- Dropdown: select stored coins  
- Input: fetch & process new coin on-demand  
- Scrollable frame: shows strength score + data  
- Buttons: visualize volatility, crossovers, etc.
- Integrated calendar widget: allows historical date selection for backdated analysis  
- Real-time interaction with stored data (from database or pickle files)  
- Strength score breakdown shown live in a scrollable text window  

---
```bash
## 📁 Project Structure

final-project/
├── G_U_I/
│ └── Crypto_Gui.py # Main GUI script
├── Pickle Files/ # Locally stored coin data (.pkl)
├── pg_pass/
│ └── pgpass.config # Secure DB config file
├── Source_Code/
│ ├── coin_api_handler.py # Handles API calls (Binance + CoinGecko)
│ ├── coin_dataframe_builder.py # Data enrichment and indicator logic
│ ├── coin_class.py # Main CryptoCoin class
│ ├── coin_visuals.py # All matplotlib plotting functions
│ ├── db_utils.py # PostgreSQL operations (insert/update)
│ └── process_coin.py # Script to fetch, enrich, store coins
├── Json-Files/
│ └── binance_map.json # Maps CoinGecko coin names to Binance symbols
├── Testfiles/
│ └── test_crypto_functions.ipynb # Notebook for testing data/logic
├── requirements.txt
└── README.md



```




## ▶️ How to Use It

### ⚙️ Setup Instructions



1. Install dependencies from the provided requirements file:
   pip install -r requirements.txt

2. Add PostgreSQL credentials to /pg_pass/pgpass.config:

   [Database]
   host=localhost
   port=5432
   dbname=your_database_name
   user=your_username
   password=your_password

3. Process and store new coin data via:
   python Source_Code/process_coin.py

4. Launch the GUI to interact with the app:
   python G_U_I/Crypto_Gui.py

```


## 🧪 Testing & Validation

The `Testfiles/` directory contains scripts and notebooks to test:

- API response structure and transformation  
- Dataframe enrichment logic (RSI, volatility, etc.)  
- Pickle and database I/O integrity  
- Visualization functions and output quality  

---

## 🚀 Future Development Ideas

- [ ] Add predictive models using time-series algorithms  
- [ ] Compare multiple coins side by side in GUI  
- [ ] Add user settings and session preferences  
- [ ] Improve performance for large datasets  
- [ ] Automate daily fetch with scheduler or cron  
- [ ] Embed PDF or HTML export of analysis reports  
- [ ] Add mobile/tablet responsiveness (via web-based GUI)  

---

## 👨‍🎓 About This Project

This project was developed independently during a one-year adult education course on Python and Data Development.  
It brings together all covered topics—from OOP and data analysis to GUI and database management—into one cohesive tool.  
Its purpose is both educational and practical, serving as a springboard for future freelance or professional projects.

---

## 📢 Disclaimer

This project is for educational purposes and is under active development.  
Some features may be incomplete, and users are encouraged to contribute or fork the repo.  
Not intended for live financial decision-making.




