🪙 Crypto Data Pipeline – Final Python Project
This project builds a modular, class-based Python pipeline for analyzing cryptocurrency price data using the CoinGecko API.

✅ Features
📥 Data Fetching
Retrieves historical price data for cryptocurrencies via the CoinGecko API.

📊 Data Processing
Calculates daily percentage change and computes moving averages (3-day, 7-day) using NumPy and pandas.

💾 Data Storage
Saves the processed data both as a local .pkl file and to a PostgreSQL database for flexible storage and access.

📈 Visualization
Uses matplotlib to plot prices and moving averages over time.

🧱 Modular OOP Design
The pipeline is structured using Python classes (e.g., CryptoCoin), allowing for clean separation of responsibilities.

🗂️ GitHub Version Control
The entire project is tracked with Git and hosted on GitHub. Early commits include the original structure and core functionality to reflect project evolution.


⚙️ Project Structure

final-project/
│
├── Source-Code/
│   └── oopversion.py        # Main CryptoCoin class
│
├── Testfiles/
│   └── test.py              # Script for loading pickle and testing the pipeline
│
├── Pickle Files/
│   └── bitcoin_data.pkl     # Example of saved local data
│
└── README.md                # This file


🚀 How to Run
Clone the repository:
git clone https://github.com/your-username/final-project.git
cd final-project


Set up dependencies (optional, if using a virtual environment):
pip install -r requirements.txt

Run the pipeline from the test file or integrate it into your own workflow:
python Testfiles/test.py
