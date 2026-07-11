"""Generate dual_ma_strategy.ipynb — 16-cell Jupyter Notebook."""
import json, os

OUTPUT_DIR = "/Users/sxa/Documents/matrading/stock_data"
DATA_DIR = OUTPUT_DIR
STOCKS = {
    "688498.SH": "源杰科技",
    "300418.SZ": "昆仑万维",
    "002747.SZ": "埃斯顿",
    "603259.SH": "药明康德",
    "601888.SH": "中国中免",
    "601398.SH": "工商银行",
}

def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": [src]}

def code(src):
    src_list = src if isinstance(src, list) else [line + "\n" for line in src.split("\n")]
    return {"cell_type": "code", "metadata": {}, "source": src_list,
            "outputs": [], "execution_count": None}

cells = []

# ====== Cell 1: Title ======
cells.append(md("""# 双均线策略量化分析

## 策略概述

本 Notebook 对六只 A 股股票进行双均线策略回测分析。

### 核心规则

> **🚨 t-1 收盘后判断，t 日开盘执行**
> 所有买卖信号的判断基于 **t-1 日收盘后的数据**，实际交易在 **t 日开盘** 以 `qfq_open[t]` 成交。
> 回测中严格禁止"未来函数"——t 日的任何数据都不能用于 t 日的交易决策。

### 策略参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| 短均线周期 | 5 | 快速反应近期趋势 |
| 长均线周期 | 15 | 平滑中长期趋势 |
| 仓位比例 | 50% | 每次投入总资金的百分比 |
| 止损比例 | 5% | 单笔交易最大亏损占总资金百分比 |

### 六只股票

- 688498.SH 源杰科技（半导体）
- 300418.SZ 昆仑万维（互联网）
- 002747.SZ 埃斯顿（机器人）
- 603259.SH 药明康德（医药）
- 601888.SH 中国中免（消费）
- 601398.SH 工商银行（金融）
"""))

# ====== Cell 2: Imports & Config ======
cells.append(code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings('ignore')

# 中文字体设置
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 默认参数
DEFAULT_SHORT = 5
DEFAULT_LONG = 15
DEFAULT_POSITION_PCT = 0.5
DEFAULT_STOP_LOSS_PCT = 0.05

# 费用参数
COMMISSION = 0.00025    # 万2.5 佣金
STAMP_TAX = 0.001       # 千1 印花税（仅卖出）
SLIPPAGE = 0.0001       # 0.01% 滑点

# 回测参数
INITIAL_CAPITAL = 100000
RISK_FREE_RATE = 0.025  # 无风险利率 2.5%

# 数据目录
DATA_DIR = "."
STOCKS = {
    "688498.SH": "源杰科技",
    "300418.SZ": "昆仑万维",
    "002747.SZ": "埃斯顿",
    "603259.SH": "药明康德",
    "601888.SH": "中国中免",
    "601398.SH": "工商银行",
}
"""))

# ====== Cell 3: Data loading ======
cells.append(md("""## 1. 数据加载

从 task1 生成的前复权 CSV 文件中读取数据。使用的列：
- `trade_date`：交易日期
- `qfq_open`：前复权开盘价（用于 t 日开盘执行交易）
- `qfq_close`：前复权收盘价（用于计算均线）
- `qfq_high`：前复权最高价
- `qfq_low`：前复权最低价（用于止损检查）
"""))

cells.append(code("""def load_stock_data(ts_code):
    \"\"\"加载单只股票的前复权数据\"\"\"
    csv_path = f"{DATA_DIR}/{ts_code}_daily_qfq.csv"
    df = pd.read_csv(csv_path)
    df['trade_date'] = pd.to_datetime(df['trade_date'], format='%Y%m%d')
    df = df.sort_values('trade_date').reset_index(drop=True)
    df['qfq_open'] = df['qfq_open'].astype(float)
    df['qfq_close'] = df['qfq_close'].astype(float)
    df['qfq_high'] = df['qfq_high'].astype(float)
    df['qfq_low'] = df['qfq_low'].astype(float)
    return df

# 测试加载第一只股票
test_df = load_stock_data("688498.SH")
print(f"源杰科技: {len(test_df)} 个交易日, {test_df['trade_date'].min().date()} ~ {test_df['trade_date'].max().date()}")
test_df.head()
"""))

# ====== Cell 4: Load all ======
cells.append(code("""# 加载全部 6 只股票
all_data = {}
for ts_code, name in STOCKS.items():
    df = load_stock_data(ts_code)
    all_data[ts_code] = df
    print(f"{ts_code} {name}: {len(df)} 天, {df['trade_date'].min().date()} ~ {df['trade_date'].max().date()}")
"""))

# ====== Cell 5: MA calculation ======
cells.append(md("""## 2. 均线计算

- **短均线 (MA_S)**：对 `qfq_close` 进行 N_s 日简单移动平均
- **长均线 (MA_L)**：对 `qfq_close` 进行 N_l 日简单移动平均

均线使用收盘价计算（收盘价客观反映当日最终价格），前 N-1 天为 NaN。
"""))

cells.append(code("""def calc_ma(df, short=DEFAULT_SHORT, long=DEFAULT_LONG):
    \"\"\"计算双均线\"\"\"
    df = df.copy()
    df['MA_S'] = df['qfq_close'].rolling(window=short).mean()
    df['MA_L'] = df['qfq_close'].rolling(window=long).mean()
    return df

# 测试
test_ma = calc_ma(test_df)
print("均线计算示例（最后5天）：")
test_ma[['trade_date', 'qfq_close', 'MA_S', 'MA_L']].tail()
"""))

# ====== Cell 7: Signal generation ======
cells.append(md("""## 3. 信号生成（t-1 滞后判断）

### 时间线

```
t-1 日 15:00  收盘，计算 MA_S[t-1] 和 MA_L[t-1]（使用截至 t-1 日的收盘价）
     ↓
t-1 日收盘后  比较 MA[t-2] 与 MA[t-1]：
     ├─ MA_S[t-2] ≤ MA_L[t-2] 且 MA_S[t-1] > MA_L[t-1]  →  金叉 → signal[t] = +1（t 日买入）
     ├─ MA_S[t-2] ≥ MA_L[t-2] 且 MA_S[t-1] < MA_L[t-1]  →  死叉 → signal[t] = -1（t 日卖出）
     └─ 其他  →  signal[t] = 0
     ↓
t 日 09:30     开盘，以 qfq_open[t] 成交
```

**关键**：signal[t] 的值在 t-1 日收盘后就已经确定，t 日开盘只是执行。不存在用 t 日数据决定 t 日操作的情况。
"""))

cells.append(code("""def gen_signals(df_ma):
    \"\"\"
    生成交易信号（t-1 滞后判断）
    
    signal[t] 的含义:
      +1 = t 日开盘买入 (金叉发生在 t-1 日)
      -1 = t 日开盘卖出 (死叉发生在 t-1 日)
       0 = 无信号
    \"\"\"
    df = df_ma.copy()
    ma_s = df['MA_S'].values
    ma_l = df['MA_L'].values
    n = len(df)
    signals = np.zeros(n, dtype=int)
    
    for t in range(2, n):
        # 需要 t-2 和 t-1 的 MA 值都有效（非 NaN）
        if np.isnan(ma_s[t-2]) or np.isnan(ma_l[t-2]) or np.isnan(ma_s[t-1]) or np.isnan(ma_l[t-1]):
            signals[t] = 0
            continue
        
        # 金叉: MA_S 从下方上穿 MA_L (发生在 t-1)
        if ma_s[t-2] <= ma_l[t-2] and ma_s[t-1] > ma_l[t-1]:
            signals[t] = 1
        # 死叉: MA_S 从上方下穿 MA_L (发生在 t-1)
        elif ma_s[t-2] >= ma_l[t-2] and ma_s[t-1] < ma_l[t-1]:
            signals[t] = -1
    
    # 仓位状态过滤：卖出信号仅在有持仓时有效（禁止做空）
    # 买入信号不受限制（有资金即可买入）
    has_position = False
    for t in range(n):
        if signals[t] == 1:
            has_position = True  # 有资金即可买入，不限制
        elif signals[t] == -1:
            if not has_position:
                signals[t] = 0   # 没有持仓，忽略卖出信号（禁止做空）
            else:
                has_position = False  # 卖出后清空持仓标记
    
    df['signal'] = signals
    return df

# 测试
test_sig = gen_signals(test_ma)
buy_signals = (test_sig['signal'] == 1).sum()
sell_signals = (test_sig['signal'] == -1).sum()
print(f"买入信号: {buy_signals} 次, 卖出信号: {sell_signals} 次")
print("\\\\n信号示例：")
test_sig[test_sig['signal'] != 0][['trade_date', 'qfq_close', 'MA_S', 'MA_L', 'signal']].head(10)
"""))

# ====== Cell 9: Backtest engine ======
cells.append(md("""## 4. 回测引擎

### 核心逻辑

每日按以下顺序执行：

1. **信号检查**：signal[t]（基于 t-1 交叉判断）
   - signal[t] = +1 且有资金 → **t 日开盘买入**（允许加仓）
   - signal[t] = -1 且持仓 → **t 日开盘卖出**（禁止做空）

2. **止损检查**（持仓且无卖出信号时）：
   - 止损价 = 买入成交价 × (1 - stop_loss_pct)
   - 如果 `qfq_low[t] ≤ 止损价` → 以止损价平仓

3. **费用计算**（三个独立开关）：
   - 佣金 0.025%（万2.5，买卖双向）
   - 印花税 0.1%（千1，仅卖出）
   - 滑点 0.01%（买卖双向）
"""))

cells.append(code("""class BacktestEngine:
    \"\"\"双均线策略回测引擎（禁止未来函数）\"\"\"
    
    def __init__(self, initial_capital=INITIAL_CAPITAL):
        self.initial_capital = initial_capital
        self.reset()
    
    def reset(self):
        self.cash = self.initial_capital
        self.position = 0       # 持仓股数
        self.holding = False    # 是否持仓
        self.entry_price = 0    # 买入成交价
        self.stop_price = 0     # 止损价
        self.trades = []        # 交易记录
        self.cumulative_cost = 0  # 累积买入成本（支持多次加仓）
        self.daily_values = []  # 每日总资产
        self.daily_cash = []    # 每日现金
        self.daily_position_value = []  # 每日持仓市值
    
    def run(self, df, short=DEFAULT_SHORT, long=DEFAULT_LONG,
            position_pct=DEFAULT_POSITION_PCT, stop_loss_pct=DEFAULT_STOP_LOSS_PCT,
            commission_on=True, stamp_on=True, slippage_on=True):
        \"\"\"执行回测\"\"\"
        
        comm = COMMISSION if commission_on else 0
        stamp = STAMP_TAX if stamp_on else 0
        slip = SLIPPAGE if slippage_on else 0
        
        self.reset()
        
        n = len(df)
        opens = df['qfq_open'].values
        closes = df['qfq_close'].values
        highs = df['qfq_high'].values
        lows = df['qfq_low'].values
        signals = df['signal'].values
        
        for t in range(n):
            # ---- 记录每日资产（反映当日操作后的状态）----
            pos_value = self.position * closes[t] if self.holding else 0
            total = self.cash + pos_value
            self.daily_values.append(total)
            self.daily_cash.append(self.cash)
            self.daily_position_value.append(pos_value)
            
            # ---- 第1步：信号交易（t 日开盘执行）----
            # 买入：有资金即可操作（允许加仓）
            if signals[t] == 1 and self.cash > 0:
                # 金叉 → 买入
                buy_price = opens[t] * (1 + slip) * (1 + comm)
                
                invest_amount = total * position_pct
                invest_amount = min(invest_amount, self.cash)
                
                if invest_amount > 0 and buy_price > 0:
                    shares = int(invest_amount / buy_price)
                    if shares > 0:
                        cost = shares * buy_price
                        self.cash -= cost
                        # 累加持仓（允许加仓）
                        if self.holding:
                            old_position = self.position
                            self.position += shares
                            self.entry_price = (self.entry_price * old_position + buy_price * shares) / self.position
                        else:
                            self.position = shares
                            self.holding = True
                            self.entry_price = buy_price
                        self.stop_price = buy_price * (1 - stop_loss_pct)
                        self.trades.append({
                            'entry_date': df['trade_date'].iloc[t],
                            'type': 'buy',
                            'price': buy_price,
                            'shares': shares,
                            'cost': cost,
                            'reason': 'golden_cross'
                        })
                        self.cumulative_cost += cost
            
            # 卖出：必须有持仓（禁止做空）
            if signals[t] == -1 and self.holding:
                # 死叉 → 卖出
                sell_price = opens[t] * (1 - slip) * (1 - comm - stamp)
                proceeds = self.position * sell_price
                
                profit = proceeds - self.cumulative_cost
                profit_pct = profit / self.cumulative_cost if self.cumulative_cost > 0 else 0
                
                self.cash += proceeds
                self.trades.append({
                    'entry_date': df['trade_date'].iloc[t],
                    'type': 'sell',
                    'price': sell_price,
                    'proceeds': proceeds,
                    'profit': profit,
                    'profit_pct': profit_pct,
                    'reason': 'death_cross',
                    'entry_price': self.entry_price
                })
                self.cumulative_cost = 0
                self.position = 0
                self.holding = False
                self.entry_price = 0
                self.stop_price = 0
            
            # ---- 第2步：止损检查（仅持仓且无卖出信号）----
            if self.holding and signals[t] != -1 and self.stop_price > 0:
                # 如果开盘就跌破止损价 → 以开盘价止损
                if opens[t] <= self.stop_price:
                    sell_price = opens[t] * (1 - slip) * (1 - comm - stamp)
                elif lows[t] <= self.stop_price:
                    sell_price = self.stop_price * (1 - slip) * (1 - comm - stamp)
                else:
                    sell_price = None
                
                if sell_price is not None:
                    proceeds = self.position * sell_price
                    profit = proceeds - self.cumulative_cost
                    profit_pct = profit / self.cumulative_cost if self.cumulative_cost > 0 else 0
                    
                    self.cash += proceeds
                    self.trades.append({
                        'entry_date': df['trade_date'].iloc[t],
                        'type': 'sell',
                        'price': sell_price,
                        'proceeds': proceeds,
                        'profit': profit,
                        'profit_pct': profit_pct,
                        'reason': 'stop_loss',
                        'entry_price': self.entry_price
                    })
                    self.cumulative_cost = 0
                    self.position = 0
                    self.holding = False
                    self.entry_price = 0
                    self.stop_price = 0
        
        # ---- 最后一天强制平仓 ----
        if self.holding:
            last_close = closes[-1]
            sell_price = last_close * (1 - slip) * (1 - comm - stamp)
            proceeds = self.position * sell_price
            profit = proceeds - self.cumulative_cost
            profit_pct = profit / self.cumulative_cost if self.cumulative_cost > 0 else 0
            
            self.cash += proceeds
            self.trades.append({
                'entry_date': df['trade_date'].iloc[-1],
                'type': 'sell',
                'price': sell_price,
                'proceeds': proceeds,
                'profit': profit,
                'profit_pct': profit_pct,
                'reason': 'force_close',
                'entry_price': self.entry_price
            })
            self.position = 0
            self.holding = False
        
        return self._compute_metrics()
    
    def _compute_metrics(self):
        \"\"\"计算量化指标\"\"\"
        values = np.array(self.daily_values)
        n_days = len(values)
        trading_years = n_days / 252
        
        # 总收益率
        final_value = self.cash  # 最终现金
        total_return = (final_value - self.initial_capital) / self.initial_capital
        
        # 年化收益率
        if total_return > -1 and trading_years > 0:
            annual_return = (1 + total_return) ** (1 / trading_years) - 1
        else:
            annual_return = -1
        
        # 日收益率
        daily_returns = np.diff(values) / values[:-1]
        daily_returns = daily_returns[~np.isnan(daily_returns)]
        
        # 年化波动率
        annual_vol = np.std(daily_returns) * np.sqrt(252) if len(daily_returns) > 0 else 0
        
        # 夏普比率
        sharpe = (annual_return - RISK_FREE_RATE) / annual_vol if annual_vol > 0 else 0
        
        # 最大回撤
        peak = np.maximum.accumulate(values)
        drawdowns = (values - peak) / peak
        max_drawdown = np.min(drawdowns) if len(drawdowns) > 0 else 0
        
        # 交易分析
        sell_trades = [t for t in self.trades if t['type'] == 'sell']
        profits = [t['profit'] for t in sell_trades]
        profit_pcts = [t['profit_pct'] for t in sell_trades]
        
        winning = [p for p in profits if p > 0]
        losing = [p for p in profits if p < 0]
        
        total_trades = len(sell_trades)
        win_rate = len(winning) / total_trades if total_trades > 0 else 0
        
        avg_win = np.mean(winning) if winning else 0
        avg_loss = abs(np.mean(losing)) if losing else 0
        profit_loss_ratio = avg_win / avg_loss if avg_loss > 0 else 0
        
        # 买入持有收益
        buy_hold_return = (values[-1] - self.initial_capital) / self.initial_capital if self.holding else \
            (self.daily_values[-1] - self.initial_capital) / self.initial_capital
        # Actually, buy_hold should be based on price change
        # We'll compute it separately in the metrics cell
        
        # 超额收益（相对于买入持有，在外部计算）
        excess_return = 0  # placeholder, computed elsewhere
        
        return {
            'final_value': final_value,
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_vol': annual_vol,
            'sharpe': sharpe,
            'max_drawdown': max_drawdown,
            'total_trades': total_trades,
            'win_rate': win_rate,
            'profit_loss_ratio': profit_loss_ratio,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profits': profits,
            'profit_pcts': profit_pcts,
            'trades': self.trades,
            'daily_values': self.daily_values,
        }

print("BacktestEngine 定义完成 ✓")
"""))

# ====== Cell 11: Visualization ======
cells.append(md("""## 5. 可视化

对默认参数 (MA5/MA15, 50%仓位, 5%止损, 全费用) 下的六只股票逐一绘制：
1. **主图**：前复权收盘价 + 短均线(橙) + 长均线(蓝) + 买入标记(红▲) + 卖出标记(绿▼)
2. **资金曲线**：策略净值(红) vs 买入持有(蓝) vs 基准线(灰)
3. **回撤曲线**：回撤百分比(红阴影)
"""))

cells.append(code("""def plot_single_stock(df_with_sig, metrics, ts_code, name, short, long):
    \"\"\"绘制单只股票的三子图\"\"\"
    df = df_with_sig.copy()
    
    fig, axes = plt.subplots(3, 1, figsize=(16, 10), sharex=True,
                             gridspec_kw={'height_ratios': [3, 2, 1.5]})
    
    # ---- 子图1: 价格 + 均线 + 信号 ----
    ax1 = axes[0]
    ax1.plot(df['trade_date'], df['qfq_close'], color='#333333', linewidth=0.8, alpha=0.7, label='收盘价')
    ax1.plot(df['trade_date'], df['MA_S'], color='#f39c12', linewidth=1.2, label=f'MA{short} (短)')
    ax1.plot(df['trade_date'], df['MA_L'], color='#0984e3', linewidth=1.2, label=f'MA{long} (长)')
    
    # 买入/卖出信号标记（使用实际成交记录，非原始信号）
    trades = metrics.get('trades', [])
    buy_dates = [t['entry_date'] for t in trades if t['type'] == 'buy']
    buy_prices = [t['price'] for t in trades if t['type'] == 'buy']
    sell_dates = [t['entry_date'] for t in trades if t['type'] == 'sell']
    sell_prices = [t['price'] for t in trades if t['type'] == 'sell']
    
    if buy_dates:
        ax1.scatter(buy_dates, buy_prices,
                    marker='^', color='#e74c3c', s=80, zorder=5, label='买入（实际成交）')
    if sell_dates:
        ax1.scatter(sell_dates, sell_prices,
                    marker='v', color='#27ae60', s=80, zorder=5, label='卖出（实际成交）')
    
    ax1.set_ylabel('前复权价格 (元)', fontsize=10)
    ax1.set_title(f'{name} ({ts_code}) — 双均线策略 (MA{short}/MA{long})', fontsize=13, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=8, ncol=4)
    ax1.grid(True, alpha=0.3)
    
    # ---- 子图2: 资金曲线 ----
    ax2 = axes[1]
    daily_values = np.array(metrics['daily_values'])
    ax2.plot(df['trade_date'], daily_values, color='#e74c3c', linewidth=1.5, label='策略净值')
    
    # 买入持有基准
    initial_price = df['qfq_close'].iloc[0]
    buy_hold = df['qfq_close'] / initial_price * INITIAL_CAPITAL
    ax2.plot(df['trade_date'], buy_hold, color='#0984e3', linewidth=1, alpha=0.6, label='买入持有')
    
    ax2.axhline(y=INITIAL_CAPITAL, color='#999999', linestyle='--', linewidth=0.8, label='初始资金')
    ax2.set_ylabel('资产 (元)', fontsize=10)
    ax2.legend(loc='upper left', fontsize=8)
    ax2.grid(True, alpha=0.3)
    
    # ---- 子图3: 回撤曲线 ----
    ax3 = axes[2]
    peak = np.maximum.accumulate(daily_values)
    drawdown = (daily_values - peak) / peak * 100
    ax3.fill_between(df['trade_date'], 0, drawdown, color='#e74c3c', alpha=0.3)
    ax3.plot(df['trade_date'], drawdown, color='#e74c3c', linewidth=0.8)
    ax3.set_ylabel('回撤 (%)', fontsize=10)
    ax3.set_xlabel('日期', fontsize=10)
    ax3.grid(True, alpha=0.3)
    
    ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    ax3.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    plt.tight_layout()
    return fig

# 运行回测并绘制第一只股票（源杰科技）
engine = BacktestEngine()

ts_code = "688498.SH"
name = STOCKS[ts_code]
df_raw = all_data[ts_code]
df_ma = calc_ma(df_raw, DEFAULT_SHORT, DEFAULT_LONG)
df_sig = gen_signals(df_ma)
metrics = engine.run(df_sig, DEFAULT_SHORT, DEFAULT_LONG)

fig = plot_single_stock(df_sig, metrics, ts_code, name, DEFAULT_SHORT, DEFAULT_LONG)
plt.show()
print(f"\\\\n{name} ({ts_code}) — 默认参数回测结果:")
print(f"  总收益率: {metrics['total_return']:.2%}")
print(f"  年化收益率: {metrics['annual_return']:.2%}")  
print(f"  夏普比率: {metrics['sharpe']:.2f}")
print(f"  最大回撤: {metrics['max_drawdown']:.2%}")
print(f"  交易次数: {metrics['total_trades']}")
print(f"  胜率: {metrics['win_rate']:.2%}")
"""))

# ====== Cell 13: Metrics ======
cells.append(md("""## 6. 量化指标汇总

对六只股票在默认参数 (MA5/MA15, 50%仓位, 5%止损, 全费用) 下计算全部 7 项指标。
"""))

cells.append(code("""def compute_all_metrics(all_data, short, long, position_pct, stop_loss_pct, 
                          commission_on, stamp_on, slippage_on):
    \"\"\"对所有股票运行回测并汇总指标\"\"\"
    results = {}
    engine = BacktestEngine()
    
    for ts_code, name in STOCKS.items():
        df_raw = all_data[ts_code]
        df_ma = calc_ma(df_raw, short, long)
        df_sig = gen_signals(df_ma)
        metrics = engine.run(df_sig, short, long, position_pct, stop_loss_pct,
                             commission_on, stamp_on, slippage_on)
        
        # 买入持有收益
        initial_price = df_raw['qfq_close'].iloc[0]
        final_price = df_raw['qfq_close'].iloc[-1]
        buy_hold_return = (final_price - initial_price) / initial_price
        
        # 年化买入持有
        n_days = len(df_raw)
        bh_annual = (1 + buy_hold_return) ** (252 / n_days) - 1 if buy_hold_return > -1 else -1
        
        # 超额收益
        excess_return = metrics['total_return'] - buy_hold_return
        
        # 止损触发次数
        stop_loss_count = sum(1 for t in metrics['trades'] if t.get('reason') == 'stop_loss')
        
        results[ts_code] = {
            'name': name,
            'total_return': metrics['total_return'],
            'annual_return': metrics['annual_return'],
            'sharpe': metrics['sharpe'],
            'max_drawdown': metrics['max_drawdown'],
            'total_trades': metrics['total_trades'],
            'win_rate': metrics['win_rate'],
            'profit_loss_ratio': metrics['profit_loss_ratio'],
            'excess_return': excess_return,
            'buy_hold_return': buy_hold_return,
            'bh_annual': bh_annual,
            'annual_vol': metrics['annual_vol'],
            'stop_loss_count': stop_loss_count,
            'avg_win': metrics['avg_win'],
            'avg_loss': metrics['avg_loss'],
        }
    
    return results

# 默认参数回测
results_default = compute_all_metrics(
    all_data, DEFAULT_SHORT, DEFAULT_LONG, 
    DEFAULT_POSITION_PCT, DEFAULT_STOP_LOSS_PCT,
    True, True, True
)

# 汇总表格
summary_df = pd.DataFrame(results_default).T
summary_df.index.name = 'ts_code'
summary_df = summary_df.reset_index()

# 格式化
display_cols = ['ts_code', 'name', 'total_return', 'annual_return', 'sharpe', 
                'max_drawdown', 'win_rate', 'profit_loss_ratio', 'excess_return',
                'total_trades', 'stop_loss_count']
fmt_df = summary_df[display_cols].copy()
fmt_df['total_return'] = fmt_df['total_return'].apply(lambda x: f'{x:.2%}')
fmt_df['annual_return'] = fmt_df['annual_return'].apply(lambda x: f'{x:.2%}')
fmt_df['max_drawdown'] = fmt_df['max_drawdown'].apply(lambda x: f'{x:.2%}')
fmt_df['win_rate'] = fmt_df['win_rate'].apply(lambda x: f'{x:.2%}')
fmt_df['excess_return'] = fmt_df['excess_return'].apply(lambda x: f'{x:.2%}')
fmt_df['sharpe'] = fmt_df['sharpe'].apply(lambda x: f'{x:.2f}')
fmt_df['profit_loss_ratio'] = fmt_df['profit_loss_ratio'].apply(lambda x: f'{x:.2f}')

print("\\\\n========== 双均线策略量化指标汇总 (默认参数) ==========")
print(f"参数: MA{DEFAULT_SHORT}/MA{DEFAULT_LONG}, 仓位{DEFAULT_POSITION_PCT:.0%}, 止损{DEFAULT_STOP_LOSS_PCT:.0%}")
print(f"费率: 佣金万2.5(买卖) + 印花税千1(卖出) + 滑点0.01%(买卖)")
print("\\\\n" + "=" * 100)
print(fmt_df.to_string(index=False))
print("\\\\n" + "=" * 100)

# 计算平均指标
print("\\\\n平均指标:")
print(f"  平均总收益率: {summary_df['total_return'].mean():.2%}")
print(f"  平均年化收益率: {summary_df['annual_return'].mean():.2%}")
print(f"  平均夏普比率: {summary_df['sharpe'].mean():.2f}")
print(f"  平均最大回撤: {summary_df['max_drawdown'].mean():.2%}")
print(f"  平均胜率: {summary_df['win_rate'].mean():.2%}")
print(f"  平均超额收益: {summary_df['excess_return'].mean():.2%}")
"""))

# ====== Cell 15: Parameter sensitivity ======
cells.append(md("""## 7. 参数敏感性分析

扫描不同的参数组合，观察指标变化：
- 短均线: [3, 5, 10, 20]
- 长均线: [10, 15, 30, 60]
- 仓位比例: [30%, 50%, 80%, 100%]

共 4 × 4 × 4 = 64 组参数组合。
"""))

cells.append(code("""from itertools import product

def param_sweep(all_data):
    \"\"\"参数扫描\"\"\"
    short_periods = [3, 5, 10, 20]
    long_periods = [10, 15, 30, 60]
    position_pcts = [0.3, 0.5, 0.8, 1.0]
    
    # 只保留 short < long 的组合
    valid_combos = [(s, l, p) for s, l, p in product(short_periods, long_periods, position_pcts) 
                    if s < l]
    
    print(f"共 {len(valid_combos)} 组有效参数组合")
    
    all_results = []
    engine = BacktestEngine()
    
    for short, long, pos_pct in valid_combos:
        for ts_code, name in STOCKS.items():
            df_raw = all_data[ts_code]
            df_ma = calc_ma(df_raw, short, long)
            df_sig = gen_signals(df_ma)
            metrics = engine.run(df_sig, short, long, pos_pct, 
                                 DEFAULT_STOP_LOSS_PCT, True, True, True)
            
            initial_price = df_raw['qfq_close'].iloc[0]
            final_price = df_raw['qfq_close'].iloc[-1]
            bh_return = (final_price - initial_price) / initial_price
            
            all_results.append({
                'ts_code': ts_code,
                'name': name,
                'short': short,
                'long': long,
                'position_pct': pos_pct,
                'total_return': metrics['total_return'],
                'annual_return': metrics['annual_return'],
                'sharpe': metrics['sharpe'],
                'max_drawdown': metrics['max_drawdown'],
                'win_rate': metrics['win_rate'],
                'excess_return': metrics['total_return'] - bh_return,
                'total_trades': metrics['total_trades'],
            })
    
    sweep_df = pd.DataFrame(all_results)
    return sweep_df

print("开始参数扫描（可能需要几分钟）...")
sweep_results = param_sweep(all_data)
print(f"扫描完成，共 {len(sweep_results)} 条记录")

# 找出每只股票的最佳参数（按夏普比率排序）
print("\\\\n========== 每只股票最佳参数（按夏普比率） ==========")
best_per_stock = sweep_results.loc[sweep_results.groupby('ts_code')['sharpe'].idxmax()]
best_per_stock = best_per_stock.sort_values('sharpe', ascending=False)
cols = ['name', 'short', 'long', 'position_pct', 'total_return', 'sharpe', 'max_drawdown', 'win_rate']
for _, row in best_per_stock.iterrows():
    print(f"  {row['name']:6s} | MA{int(row['short']):>2d}/MA{int(row['long']):>2d} | "
          f"仓位{row['position_pct']:.0%} | 收益{row['total_return']:.2%} | "
          f"夏普{row['sharpe']:.2f} | 回撤{row['max_drawdown']:.2%} | 胜率{row['win_rate']:.2%}")

# 按股票名分组，计算不同短/长均线的平均表现
print("\\\\n========== 不同均线组合的平均表现 ==========")
ma_comparison = sweep_results.groupby(['short', 'long']).agg(
    avg_return=('total_return', 'mean'),
    avg_sharpe=('sharpe', 'mean'),
    avg_drawdown=('max_drawdown', 'mean'),
    count=('ts_code', 'count')
).reset_index().sort_values('avg_sharpe', ascending=False)

print(ma_comparison.head(10).to_string(index=False))

print("\\\\n结论：分析不同股票和不同参数下双均线策略的表现差异，为实际应用提供参考。")
"""))

# ====== Build notebook ======
notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.13.12"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

output_path = os.path.join(OUTPUT_DIR, "dual_ma_strategy.ipynb")
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(notebook, f, ensure_ascii=False, indent=1)

print(f"Notebook saved to {output_path}")
print(f"Total cells: {len(cells)}")
