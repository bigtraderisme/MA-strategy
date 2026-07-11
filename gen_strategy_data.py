"""Generate strategy_data.json from QFQ CSV files."""
import json
import pandas as pd

DATA_DIR = "/Users/sxa/Documents/matrading/stock_data"
STOCKS = {
    "688498.SH": "源杰科技",
    "300418.SZ": "昆仑万维",
    "002747.SZ": "埃斯顿",
    "603259.SH": "药明康德",
    "601888.SH": "中国中免",
    "601398.SH": "工商银行",
}

result = {}

for ts_code, name in STOCKS.items():
    csv_path = f"{DATA_DIR}/{ts_code}_daily_qfq.csv"
    df = pd.read_csv(csv_path)
    df["trade_date"] = df["trade_date"].astype(str)
    
    result[ts_code] = {
        "name": name,
        "trade_date": df["trade_date"].tolist(),
        "qfq_open": df["qfq_open"].tolist(),
        "qfq_close": df["qfq_close"].tolist(),
        "qfq_high": df["qfq_high"].tolist(),
        "qfq_low": df["qfq_low"].tolist(),
    }

with open(f"{DATA_DIR}/strategy_data.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"Generated strategy_data.json with {len(result)} stocks")
for ts_code, data in result.items():
    print(f"  {ts_code} ({data['name']}): {len(data['trade_date'])} trading days")
