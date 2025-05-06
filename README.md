# 📊 CryptoCoin Analyzer

A powerful crypto data analysis pipeline for tracking, processing, and visualizing cryptocurrency trends using real-time data from **CoinGecko** and **Binance** APIs. Built for a college project, now structured for real-world development and data science workflows.

---

## 🔧 Features

- 📥 Fetch historical crypto data from **CoinGecko**
- 🔄 Map token IDs to Binance symbols using **Binance API**
- 📈 Calculate:
  - Moving averages
  - Daily percentage changes
  - Market cap and volume trends
- 💾 Store and manage data with **PostgreSQL** via **pgAdmin**
- 📦 Save processed data with **Pickle** for quick reloading
- 📊 Plot historical trends using built-in visualization tools
- 🧱 Modular, Object-Oriented design using the `CryptoCoin` class
- 🧪 Includes test scripts and early GUI prototype

---

## 🗂 Project Structure

```bash
final-project/
├── Source-Code/
│   ├── main.py               # Entry point
│   ├── oopversion.py         # CryptoCoin class with processing methods
│   ├── db_utils.py           # DB configuration loader
│   └── build_binance_map.py  # Binance ID to symbol mapper
├── G_U_I/Gui_Test.py         # GUI testing prototype
├── Testfiles/test.py         # Demo/test script
├── Pickle Files/             # Stored processed data
├── pg_pass/pgpass.config     # PostgreSQL connection config
└── README.md                 # You're reading it!

