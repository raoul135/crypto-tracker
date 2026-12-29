# Desktop setup

For the [reproducible chart](README.md), use the small dependency list on the project page.

The original desktop application expects Python 3.12 with Tk, [the full dependencies](requirements.txt) and a local PostgreSQL setup. Copy [the blank configuration](pg_pass/pgpass.config.example) to `pg_pass/pgpass.config` and supply your own local connection settings. That file is ignored by Git.

The [database writer](Source_Code/process_coin/coin_class.py) creates the `crypto_data` schema and its tables if needed. Provide an existing database and a role allowed to create the schema. Live requests depend on CoinGecko and Binance availability. The interface also supports local pickle files. Load only data you created and trust.

From the repository root in an activated PowerShell virtual environment, run

```powershell
python -m pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
Set-Location G_U_I
python Crypto_Gui.py
```

The working directory matters for the relative configuration and data paths. [Return to the chart](README.md).
