"""Generate ma_strategy_dashboard.html — embed data and generate full interactive dashboard."""
import json

DATA_FILE = "/Users/sxa/Documents/matrading/stock_data/strategy_data.json"
OUTPUT_FILE = "/Users/sxa/Documents/matrading/stock_data/ma_strategy_dashboard.html"

with open(DATA_FILE, "r", encoding="utf-8") as f:
    stock_data = json.load(f)

data_json = json.dumps(stock_data, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>双均线策略量化看板</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:'PingFang SC','Microsoft YaHei',sans-serif; background:#f5f6fa; color:#333; }}
.container {{ max-width:1400px; margin:0 auto; padding:20px; }}

/* Header */
.header {{ text-align:center; padding:24px 0 16px; }}
.header h1 {{ font-size:28px; color:#2c3e50; margin-bottom:6px; }}
.header .subtitle {{ font-size:14px; color:#7f8c8d; }}
.header .rule-banner {{ display:inline-block; background:#fff3cd; border:2px solid #f39c12; border-radius:8px; 
    padding:10px 24px; margin-top:12px; font-size:14px; font-weight:bold; color:#856404; }}

/* Collapsible panels */
.collapsible {{ background:#fff; border-radius:8px; margin-bottom:16px; box-shadow:0 1px 3px rgba(0,0,0,0.08); overflow:hidden; }}
.collapsible-header {{ padding:14px 20px; cursor:pointer; display:flex; justify-content:space-between; align-items:center; 
    user-select:none; border-bottom:1px solid #eee; font-size:15px; font-weight:600; color:#2c3e50; }}
.collapsible-header:hover {{ background:#f8f9fa; }}
.collapsible-header .arrow {{ transition:transform 0.3s; font-size:12px; color:#95a5a6; }}
.collapsible-header.open .arrow {{ transform:rotate(180deg); }}
.collapsible-body {{ display:none; padding:20px; line-height:1.8; font-size:14px; color:#555; }}
.collapsible-body.show {{ display:block; }}

/* Control bar */
.control-bar {{ background:#fff; border-radius:8px; padding:18px 24px; margin-bottom:20px; 
    box-shadow:0 1px 3px rgba(0,0,0,0.08); display:flex; flex-wrap:wrap; gap:16px; align-items:center; }}
.control-group {{ display:flex; align-items:center; gap:8px; }}
.control-group label {{ font-size:13px; font-weight:600; color:#555; white-space:nowrap; }}
.control-group input[type=range] {{ width:100px; }}
.control-group .range-val {{ font-size:13px; color:#e74c3c; font-weight:bold; min-width:36px; text-align:right; }}
.control-group .range-val.pct {{ min-width:48px; }}
.toggle-group {{ display:flex; align-items:center; gap:4px; }}
.toggle {{ position:relative; width:44px; height:24px; display:inline-block; }}
.toggle input {{ display:none; }}
.toggle .slider {{ position:absolute; inset:0; background:#bdc3c7; border-radius:12px; cursor:pointer; transition:0.3s; }}
.toggle .slider:before {{ content:''; position:absolute; width:18px; height:18px; left:3px; bottom:3px; background:#fff; 
    border-radius:50%; transition:0.3s; }}
.toggle input:checked+.slider {{ background:#e74c3c; }}
.toggle input:checked+.slider:before {{ transform:translateX(20px); }}
.toggle-label {{ font-size:12px; color:#555; }}

/* Number input */
.num-input {{ width:56px; padding:3px 6px; border:1px solid #ddd; border-radius:4px; font-size:13px; 
    font-weight:bold; color:#e74c3c; text-align:center; -moz-appearance:textfield; }}
.num-input::-webkit-inner-spin-button, .num-input::-webkit-outer-spin-button {{ opacity:1; height:20px; }}

/* Stock tabs */
.stock-tabs {{ display:flex; gap:4px; margin-bottom:16px; flex-wrap:wrap; }}
.stock-tab {{ padding:8px 18px; border-radius:6px 6px 0 0; cursor:pointer; font-size:13px; font-weight:500; 
    background:#e8e8e8; color:#666; border:none; transition:all 0.2s; }}
.stock-tab:hover {{ background:#ddd; }}
.stock-tab.active {{ background:#fff; color:#e74c3c; box-shadow:0 -2px 4px rgba(0,0,0,0.06); }}

/* Metric cards */
.metrics-row {{ display:flex; gap:12px; margin-bottom:16px; flex-wrap:wrap; }}
.metric-card {{ flex:1; min-width:130px; background:#fff; border-radius:8px; padding:14px 16px; text-align:center;
    box-shadow:0 1px 3px rgba(0,0,0,0.08); }}
.metric-card .label {{ font-size:12px; color:#95a5a6; margin-bottom:6px; }}
.metric-card .value {{ font-size:22px; font-weight:bold; }}
.metric-card .value.positive {{ color:#e74c3c; }}
.metric-card .value.negative {{ color:#27ae60; }}

/* Chart rows */
.chart-row {{ display:flex; gap:16px; margin-bottom:16px; }}
.chart-panel {{ flex:1; background:#fff; border-radius:8px; box-shadow:0 1px 3px rgba(0,0,0,0.08); padding:8px; }}
.chart-panel.full {{ flex:none; width:100%; }}
.chart-panel .chart-title {{ font-size:13px; font-weight:600; color:#555; padding:4px 8px; }}

/* Section title */
.section-title {{ font-size:18px; font-weight:bold; color:#2c3e50; margin:28px 0 12px; padding-left:12px; border-left:4px solid #e74c3c; }}

/* Responsive */
@media (max-width:768px) {{ .chart-row {{ flex-direction:column; }} .control-bar {{ flex-direction:column; align-items:flex-start; }} }}
</style>
</head>
<body>
<div class="container">

<div class="header">
  <h1>📊 双均线策略量化看板</h1>
  <div class="subtitle">六只A股 | 交互式回测 | 实时调参</div>
  <div class="rule-banner">🚨 核心规则：t-1 收盘后判断信号，t 日开盘执行交易 — 严格禁止未来函数</div>
</div>

<!-- ========== AREA A: Strategy Introduction ========== -->
<div class="collapsible">
  <div class="collapsible-header open" onclick="toggleCollapsible(this)">
    <span>📖 策略介绍 — 双均线策略 & 量化指标说明</span>
    <span class="arrow">▼</span>
  </div>
  <div class="collapsible-body show">
    <h3>什么是双均线策略？</h3>
    <p><b>均线（MA, Moving Average）</b>是对过去 N 个交易日收盘价的算术平均值，用于平滑价格波动、识别趋势方向。</p>
    <ul>
      <li><b>短均线</b>：反应近期价格趋势，对价格变化敏感</li>
      <li><b>长均线</b>：反应中长期趋势，更加平滑稳定</li>
    </ul>
    <p><b>🔴 金叉（Golden Cross）：</b>短均线从下方向上穿过长均线 → 短期趋势转强 → <span style="color:#e74c3c;font-weight:bold;">买入信号</span></p>
    <p><b>🟢 死叉（Death Cross）：</b>短均线从上方向下穿过长均线 → 短期趋势转弱 → <span style="color:#27ae60;font-weight:bold;">卖出信号</span></p>
    <p><b>策略本质：</b>趋势跟踪策略。在趋势形成初期（金叉）入场，在趋势反转（死叉）时离场。</p>
    <p><b>✅ 适用场景：</b>趋势明显的市场（单边上涨或下跌行情）</p>
    <p><b>❌ 不适用场景：</b>震荡市——频繁的金叉死叉会导致反复交易和亏损</p>
    <hr style="margin:16px 0;">
    <h3>量化指标介绍</h3>
    <ul>
      <li><b>总收益率：</b>策略从开始到结束的总回报百分比。正值表示盈利。</li>
      <li><b>年化收益率：</b>将总收益率折算为年化值，便于不同周期的策略进行横向对比。</li>
      <li><b>胜率：</b>盈利交易次数 ÷ 总交易次数。衡量策略"判断对"的频率。</li>
      <li><b>盈亏比：</b>平均单笔盈利 ÷ |平均单笔亏损|。衡量"赚的时候赚多少 vs 亏的时候亏多少"。>2 为优秀。</li>
      <li><b>最大回撤：</b>资金曲线从最高点到最低点的最大跌幅。衡量策略最糟糕的情况下可能亏多少。</li>
      <li><b>夏普比率：</b>每承担一单位风险所获得的超额收益。>1 为较好，>2 为优秀。衡量风险调整后的回报。</li>
      <li><b>超额收益：</b>策略总收益率 - 买入持有总收益率。衡量策略是否跑赢了"什么都不做"。</li>
    </ul>
  </div>
</div>

<!-- ========== AREA B: Control Bar ========== -->
<div class="control-bar">
  <div class="control-group">
    <label>短均线</label>
    <input type="range" id="shortMA" min="2" max="60" value="5" oninput="onParamChange()">
    <span class="range-val" id="shortMAVal">5</span>
    <input type="number" id="shortMANum" class="num-input" min="2" max="60" value="5" onchange="onNumChange('shortMA')">
  </div>
  <div class="control-group">
    <label>长均线</label>
    <input type="range" id="longMA" min="5" max="120" value="15" oninput="onParamChange()">
    <span class="range-val" id="longMAVal">15</span>
    <input type="number" id="longMANum" class="num-input" min="5" max="120" value="15" onchange="onNumChange('longMA')">
  </div>
  <div class="control-group">
    <label>仓位比例</label>
    <input type="range" id="positionPct" min="1" max="100" value="50" step="1" oninput="onParamChange()">
    <span class="range-val pct" id="positionPctVal">50%</span>
    <input type="number" id="positionPctNum" class="num-input" min="1" max="100" value="50" step="1" onchange="onNumChange('positionPct')">
  </div>
  <div class="control-group">
    <label>止损比例</label>
    <input type="range" id="stopLossPct" min="1" max="50" value="5" step="1" oninput="onParamChange()">
    <span class="range-val pct" id="stopLossPctVal">5%</span>
    <input type="number" id="stopLossPctNum" class="num-input" min="1" max="50" value="5" step="1" onchange="onNumChange('stopLossPct')">
  </div>
  <div class="control-group">
    <label>回测起始</label>
    <input type="date" id="startDate" value="2022-12-21" onchange="onParamChange()">
  </div>
  <div class="control-group">
    <label>回测结束</label>
    <input type="date" id="endDate" value="2026-07-10" onchange="onParamChange()">
  </div>
  <div style="display:flex;gap:12px;margin-left:8px;">
    <div class="toggle-group">
      <label class="toggle"><input type="checkbox" id="toggleCommission" checked onchange="onParamChange()"><span class="slider"></span></label>
      <span class="toggle-label">佣金</span>
    </div>
    <div class="toggle-group">
      <label class="toggle"><input type="checkbox" id="toggleStamp" checked onchange="onParamChange()"><span class="slider"></span></label>
      <span class="toggle-label">印花税</span>
    </div>
    <div class="toggle-group">
      <label class="toggle"><input type="checkbox" id="toggleSlippage" checked onchange="onParamChange()"><span class="slider"></span></label>
      <span class="toggle-label">滑点</span>
    </div>
  </div>
</div>

<!-- ========== AREA C: Single Stock Detail ========== -->
<div class="stock-tabs" id="stockTabs"></div>

<div class="metrics-row" id="metricsRow"></div>

<div class="chart-row">
  <div class="chart-panel full"><div class="chart-title">价格 & 均线 & 买卖信号</div><div id="chartMain" style="height:420px;"></div></div>
</div>
<div class="chart-row">
  <div class="chart-panel"><div class="chart-title">资金曲线（策略 vs 买入持有）</div><div id="chartEquity" style="height:320px;"></div></div>
  <div class="chart-panel"><div class="chart-title">回撤曲线</div><div id="chartDrawdown" style="height:320px;"></div></div>
</div>

<!-- ========== AREA D: 6-Stock Comparison ========== -->
<div class="section-title">六股量化指标对比</div>

<div class="chart-row">
  <div class="chart-panel"><div class="chart-title">总收益率</div><div id="chartCmpTotalReturn" style="height:300px;"></div></div>
  <div class="chart-panel"><div class="chart-title">年化收益率</div><div id="chartCmpAnnualReturn" style="height:300px;"></div></div>
</div>
<div class="chart-row">
  <div class="chart-panel"><div class="chart-title">夏普比率</div><div id="chartCmpSharpe" style="height:300px;"></div></div>
  <div class="chart-panel"><div class="chart-title">最大回撤</div><div id="chartCmpMaxDD" style="height:300px;"></div></div>
</div>
<div class="chart-row">
  <div class="chart-panel"><div class="chart-title">胜率</div><div id="chartCmpWinRate" style="height:300px;"></div></div>
  <div class="chart-panel"><div class="chart-title">盈亏比</div><div id="chartCmpPLRatio" style="height:300px;"></div></div>
</div>
<div class="chart-row">
  <div class="chart-panel"><div class="chart-title">超额收益</div><div id="chartCmpExcessReturn" style="height:300px;"></div></div>
  <div class="chart-panel"><div class="chart-title">风险-收益散点图（气泡大小 = 夏普比率）</div><div id="chartRiskReturn" style="height:300px;"></div></div>
</div>

</div>

<script>
// ====== Embedded Stock Data ======
const STOCK_DATA = {data_json};

const STOCK_CODES = Object.keys(STOCK_DATA);
const INITIAL_CAPITAL = 100000;
const RISK_FREE_RATE = 0.025;
let currentStockIdx = 0;
let debounceTimer = null;

// ====== Chart instances ======
let chartMain, chartEquity, chartDrawdown, chartRiskReturn;
const cmpCharts = {{}};  // keyed by metric name

// ====== Utility: SMA ======
function calcSMA(data, period) {{
    const result = new Array(data.length).fill(NaN);
    let sum = 0;
    for (let i = 0; i < data.length; i++) {{
        sum += data[i];
        if (i >= period) sum -= data[i - period];
        if (i >= period - 1) result[i] = sum / period;
    }}
    return result;
}}

// ====== Signal Generation (t-1 lag, NO future function) ======
// Raw signal: detect MA crossovers. Then apply position-state filter:
// - Buy (+1): can always buy as long as there is cash (filtered in backtest)
// - Sell (-1): MUST have a position first (no short selling!)
function genSignals(maS, maL) {{
    const n = maS.length;
    const signals = new Array(n).fill(0);
    for (let t = 2; t < n; t++) {{
        if (isNaN(maS[t-2]) || isNaN(maL[t-2]) || isNaN(maS[t-1]) || isNaN(maL[t-1])) {{
            signals[t] = 0;
            continue;
        }}
        // Golden cross at t-1 → buy at t open
        if (maS[t-2] <= maL[t-2] && maS[t-1] > maL[t-1]) signals[t] = 1;
        // Death cross at t-1 → sell at t open
        else if (maS[t-2] >= maL[t-2] && maS[t-1] < maL[t-1]) signals[t] = -1;
    }}
    // Position-state filter: sell signal only valid if preceded by an unmatched buy
    // (no short selling — must own shares before you can sell)
    let hasPosition = false;
    for (let t = 0; t < n; t++) {{
        if (signals[t] === 1) {{
            hasPosition = true;  // 有资金即可买入，不限制
        }} else if (signals[t] === -1) {{
            if (!hasPosition) {{
                signals[t] = 0;  // 没有持仓，忽略卖出信号（禁止做空）
            }} else {{
                hasPosition = false;  // 卖出后清空持仓标记
            }}
        }}
    }}
    return signals;
}}

// ====== Backtest Engine ======
function runBacktest(data, short, long, positionPct, stopLossPct, commissionOn, stampOn, slippageOn, startDateStr, endDateStr) {{
    const n = data.trade_date.length;
    const opens = data.qfq_open, closes = data.qfq_close, highs = data.qfq_high, lows = data.qfq_low;
    
    const maS = calcSMA(closes, short);
    const maL = calcSMA(closes, long);
    const signals = genSignals(maS, maL);
    
    const comm = commissionOn ? 0.00025 : 0;
    const stamp = stampOn ? 0.001 : 0;
    const slip = slippageOn ? 0.0001 : 0;
    
    let cash = INITIAL_CAPITAL;
    let position = 0, holding = false, entryPrice = 0, stopPrice = 0;
    const trades = [];
    const dailyValues = [];
    
    // Find start index from date string
    let startIdx = 0;
    const minStart = Math.max(short, long);
    for (let i = 0; i < n; i++) {{
        if (data.trade_date[i] >= startDateStr) {{ startIdx = Math.max(i, minStart); break; }}
    }}
    if (startIdx >= n) startIdx = n - 1;
    if (startIdx === 0) startIdx = minStart;
    if (startIdx <= 0) startIdx = 1;
    
    // Find end index from date string
    let endIdx = n - 1;
    for (let i = n - 1; i >= startIdx; i--) {{
        if (data.trade_date[i] <= endDateStr) {{ endIdx = i; break; }}
    }}
    if (endIdx < startIdx) endIdx = startIdx;
    
    // Pre-fill daily values for days before start
    for (let t = 0; t < startIdx; t++) dailyValues.push(null);
    
    let buyHoldInitial = closes[startIdx];
    
    for (let t = startIdx; t <= endIdx; t++) {{
        const posValue = holding ? position * closes[t] : 0;
        const total = cash + posValue;
        dailyValues.push(total);
        
        // === Signal trading (t open execution) ===
        // Buy: 有资金即可买入（不限制持仓状态，允许多次加仓）
        if (signals[t] === 1 && cash > 0) {{
            const buyPrice = opens[t] * (1 + slip) * (1 + comm);
            let investAmount = total * positionPct;
            investAmount = Math.min(investAmount, cash);
            if (investAmount > 0 && buyPrice > 0) {{
                const shares = Math.floor(investAmount / buyPrice);
                if (shares > 0) {{
                    const cost = shares * buyPrice;
                    cash -= cost;
                    position += shares;  // 累加持仓（允许加仓）
                    holding = true;
                    entryPrice = (entryPrice > 0) ? (entryPrice * (position - shares) + buyPrice * shares) / position : buyPrice;  // 加权均价
                    stopPrice = buyPrice * (1 - stopLossPct);
                    trades.push({{ type: 'buy', date: data.trade_date[t], price: buyPrice, shares, cost }});
                }}
            }}
        }}
        // Sell: 必须有持仓才能卖出（禁止做空）
        if (signals[t] === -1 && holding) {{
            const sellPrice = opens[t] * (1 - slip) * (1 - comm - stamp);
            const proceeds = position * sellPrice;
            cash += proceeds;
            trades.push({{ type: 'sell', date: data.trade_date[t], price: sellPrice, proceeds }});
            position = 0; holding = false; entryPrice = 0; stopPrice = 0;
        }}
        
        // === Stop loss check ===
        if (holding && signals[t] !== -1 && stopPrice > 0) {{
            let sellPrice = null;
            if (opens[t] <= stopPrice) {{
                sellPrice = opens[t] * (1 - slip) * (1 - comm - stamp);
            }} else if (lows[t] <= stopPrice) {{
                sellPrice = stopPrice * (1 - slip) * (1 - comm - stamp);
            }}
            if (sellPrice !== null) {{
                const proceeds = position * sellPrice;
                cash += proceeds;
                trades.push({{ type: 'sell', date: data.trade_date[t], price: sellPrice, proceeds, reason: 'stop_loss' }});
                position = 0; holding = false; entryPrice = 0; stopPrice = 0;
            }}
        }}
    }}
    
    // Force close on last day
    if (holding) {{
        const sellPrice = closes[endIdx] * (1 - slip) * (1 - comm - stamp);
        const proceeds = position * sellPrice;
        cash += proceeds;
        trades.push({{ type: 'sell', date: data.trade_date[endIdx], price: sellPrice, proceeds, reason: 'force_close' }});
        position = 0; holding = false;
    }}
    
    // === Metrics ===
    const finalValue = cash;
    const totalReturn = (finalValue - INITIAL_CAPITAL) / INITIAL_CAPITAL;
    const nDays = endIdx - startIdx + 1;
    const tradingYears = nDays / 252;
    const annualReturn = totalReturn > -1 ? Math.pow(1 + totalReturn, 1 / tradingYears) - 1 : -1;
    
    // Daily returns & volatility (skip null pre-start values)
    const dailyRets = [];
    for (let i = 1; i < dailyValues.length; i++) {{
        if (dailyValues[i] !== null && dailyValues[i-1] !== null) 
            dailyRets.push((dailyValues[i] - dailyValues[i-1]) / dailyValues[i-1]);
    }}
    const meanRet = dailyRets.reduce((a, b) => a + b, 0) / dailyRets.length;
    const variance = dailyRets.reduce((a, b) => a + (b - meanRet) ** 2, 0) / dailyRets.length;
    const annualVol = Math.sqrt(variance) * Math.sqrt(252);
    const sharpe = annualVol > 0 ? (annualReturn - RISK_FREE_RATE) / annualVol : 0;
    
    // Max drawdown (skip nulls)
    let peak = -Infinity, maxDD = 0;
    const drawdowns = [];
    for (let i = 0; i < dailyValues.length; i++) {{
        if (dailyValues[i] === null) {{ drawdowns.push(0); continue; }}
        peak = Math.max(peak, dailyValues[i]);
        const dd = (dailyValues[i] - peak) / peak;
        drawdowns.push(dd);
        maxDD = Math.min(maxDD, dd);
    }}
    
    // Trade analysis: pair buys with sells (cumulative cost for multiple buys)
    const pairedTrades = [];
    let cumulativeCost = 0;
    for (const trade of trades) {{
        if (trade.type === 'buy') cumulativeCost += trade.cost;  // 累积多次买入成本
        else {{
            pairedTrades.push({{ profit: trade.proceeds - cumulativeCost, reason: trade.reason || 'signal' }});
            cumulativeCost = 0;
        }}
    }}
    
    const profits = pairedTrades.map(t => t.profit);
    const winning = profits.filter(p => p > 0);
    const losing = profits.filter(p => p < 0);
    const totalTrades = profits.length;
    const winRate = totalTrades > 0 ? winning.length / totalTrades : 0;
    const avgWin = winning.length > 0 ? winning.reduce((a, b) => a + b, 0) / winning.length : 0;
    const avgLoss = losing.length > 0 ? Math.abs(losing.reduce((a, b) => a + b, 0) / losing.length) : 0;
    const profitLossRatio = avgLoss > 0 ? avgWin / avgLoss : 0;
    
    // Buy & hold
    const finalClose = closes[n-1];
    const buyHoldReturn = (finalClose - buyHoldInitial) / buyHoldInitial;
    const excessReturn = totalReturn - buyHoldReturn;
    
    // Stop loss count
    const stopLossCount = pairedTrades.filter(t => t.reason === 'stop_loss').length;
    
    return {{
        maS, maL, signals, dailyValues, drawdowns, trades, totalReturn, annualReturn, annualVol, sharpe,
        maxDD, winRate, profitLossRatio, totalTrades, totalReturn, excessReturn, buyHoldReturn,
        avgWin, avgLoss, stopLossCount, startIdx
    }};
}}

// ====== Get current params ======
function getParams() {{
    const short = parseInt(document.getElementById('shortMA').value);
    let long = parseInt(document.getElementById('longMA').value);
    if (long <= short) long = short + 1;
    document.getElementById('longMA').value = long;
    document.getElementById('longMAVal').textContent = long;
    document.getElementById('longMANum').value = long;
    
    const positionPct = parseInt(document.getElementById('positionPct').value) / 100;
    const stopLossPct = parseInt(document.getElementById('stopLossPct').value) / 100;
    const commissionOn = document.getElementById('toggleCommission').checked;
    const stampOn = document.getElementById('toggleStamp').checked;
    const slippageOn = document.getElementById('toggleSlippage').checked;
    let startDate = document.getElementById('startDate').value;
    if (!startDate) startDate = '2022-12-21';
    startDate = startDate.replace(/-/g, '');
    let endDate = document.getElementById('endDate').value;
    if (!endDate) endDate = '2026-07-10';
    endDate = endDate.replace(/-/g, '');
    
    // Update labels
    document.getElementById('shortMAVal').textContent = short;
    document.getElementById('longMAVal').textContent = long;
    document.getElementById('positionPctVal').textContent = Math.round(positionPct * 100) + '%';
    document.getElementById('stopLossPctVal').textContent = Math.round(stopLossPct * 100) + '%';
    
    return {{ short, long, positionPct, stopLossPct, commissionOn, stampOn, slippageOn, startDate, endDate }};
}}

// ====== Run backtest for all stocks ======
function getAllResults() {{
    const p = getParams();
    const results = {{}};
    for (const code of STOCK_CODES) {{
        results[code] = runBacktest(STOCK_DATA[code], p.short, p.long, p.positionPct, 
                                     p.stopLossPct, p.commissionOn, p.stampOn, p.slippageOn, p.startDate, p.endDate);
    }}
    return results;
}}

// ====== Render ======
function renderAll() {{
    // Update date input ranges to match current stock
    const code = STOCK_CODES[currentStockIdx];
    const dates = STOCK_DATA[code].trade_date;
    const firstDate = dates[0];
    const lastDate = dates[dates.length - 1];
    const firstFormatted = firstDate.slice(0,4) + '-' + firstDate.slice(4,6) + '-' + firstDate.slice(6,8);
    const lastFormatted = lastDate.slice(0,4) + '-' + lastDate.slice(4,6) + '-' + lastDate.slice(6,8);
    
    // Start date
    const startEl = document.getElementById('startDate');
    startEl.min = firstFormatted;
    startEl.max = lastFormatted;
    if (startEl.value < firstFormatted) startEl.value = firstFormatted;
    if (startEl.value > lastFormatted) startEl.value = lastFormatted;
    
    // End date
    const endEl = document.getElementById('endDate');
    endEl.min = firstFormatted;
    endEl.max = lastFormatted;
    if (endEl.value < firstFormatted) endEl.value = lastFormatted;
    if (endEl.value > lastFormatted) endEl.value = lastFormatted;
    // Ensure end >= start
    if (endEl.value < startEl.value) endEl.value = startEl.value;
    
    const p = getParams();
    const allResults = getAllResults();
    
    renderStockTabs();
    renderSingleStock(allResults);
    renderComparison(allResults);
}}

function renderStockTabs() {{
    const container = document.getElementById('stockTabs');
    container.innerHTML = STOCK_CODES.map((code, i) => 
        `<button class="stock-tab ${{i === currentStockIdx ? 'active' : ''}}" onclick="selectStock(${{i}})">${{STOCK_DATA[code].name}} (${{code}})</button>`
    ).join('');
}}

function selectStock(idx) {{
    currentStockIdx = idx;
    renderAll();
}}

function renderSingleStock(allResults) {{
    const code = STOCK_CODES[currentStockIdx];
    const data = STOCK_DATA[code];
    const r = allResults[code];
    const p = getParams();
    const si = r.startIdx || 0;
    
    // Filter data from startIdx for charts
    const showDates = data.trade_date.slice(si);
    const showOpens = data.qfq_open.slice(si);
    const showCloses = data.qfq_close.slice(si);
    const showHighs = data.qfq_high.slice(si);
    const showLows = data.qfq_low.slice(si);
    const showMAS = r.maS.slice(si);
    const showMAL = r.maL.slice(si);
    const showDailyValues = r.dailyValues.slice(si);
    const showDrawdowns = r.drawdowns.slice(si);
    const buyHold = showCloses.map(v => v / showCloses[0] * INITIAL_CAPITAL);
    
    // Build OHLC data for candlestick: [open, close, low, high]
    const ohlcData = [];
    for (let i = 0; i < showDates.length; i++) {{
        ohlcData.push([showOpens[i], showCloses[i], showLows[i], showHighs[i]]);
    }}
    
    // Build buy/sell markers from actual executed trades (not raw signals)
    const buySignals = [], sellSignals = [];
    for (const trade of r.trades) {{
        const idx = showDates.indexOf(trade.date);
        if (idx === -1) continue;
        if (trade.type === 'buy') {{
            const markY = data.qfq_low[si + idx] * 0.97;
            buySignals.push({{ coord: [showDates[idx], markY], value: markY }});
        }} else {{
            const markY = data.qfq_high[si + idx] * 1.03;
            sellSignals.push({{ coord: [showDates[idx], markY], value: markY }});
        }}
    }}
    const metrics = [
        {{ label: '总收益率', value: (r.totalReturn * 100).toFixed(2) + '%', cls: r.totalReturn >= 0 ? 'positive' : 'negative' }},
        {{ label: '年化收益率', value: (r.annualReturn * 100).toFixed(2) + '%', cls: r.annualReturn >= 0 ? 'positive' : 'negative' }},
        {{ label: '夏普比率', value: r.sharpe.toFixed(2), cls: r.sharpe >= 0 ? 'positive' : 'negative' }},
        {{ label: '最大回撤', value: (r.maxDD * 100).toFixed(2) + '%', cls: 'negative' }},
        {{ label: '胜率', value: (r.winRate * 100).toFixed(1) + '%', cls: r.winRate >= 0.5 ? 'positive' : 'negative' }},
        {{ label: '盈亏比', value: r.profitLossRatio.toFixed(2), cls: r.profitLossRatio >= 1 ? 'positive' : 'negative' }},
        {{ label: '超额收益', value: (r.excessReturn * 100).toFixed(2) + '%', cls: r.excessReturn >= 0 ? 'positive' : 'negative' }},
        {{ label: '交易次数', value: r.totalTrades, cls: '' }},
    ];
    
    document.getElementById('metricsRow').innerHTML = metrics.map(m => 
        `<div class="metric-card"><div class="label">${{m.label}}</div><div class="value ${{m.cls}}">${{m.value}}</div></div>`
    ).join('');
    
    // Main chart — candlestick (K-line)
    if (!chartMain) chartMain = echarts.init(document.getElementById('chartMain'));
    
    chartMain.setOption({{
        tooltip: {{ trigger: 'axis', axisPointer: {{ type: 'cross' }} }},
        legend: {{ data: ['K线', 'MA'+p.short+' (短)', 'MA'+p.long+' (长)', '买入', '卖出'], bottom: 0 }},
        grid: {{ left:75, right:40, top:20, bottom:55 }},
        xAxis: {{ type:'category', data: showDates, axisLabel:{{ rotate:45, fontSize:10, interval:Math.floor(showDates.length/10) }} }},
        yAxis: {{ type:'value', name:'价格 (元)', nameLocation:'center', nameGap:50, axisLabel:{{ fontSize:10 }}, scale: true }},
        dataZoom: [{{ type:'inside' }}, {{ type:'slider', height:20, bottom:5 }}],
        series: [
            {{ name:'K线', type:'candlestick', data: ohlcData,
               itemStyle: {{ color: '#e74c3c', color0: '#27ae60', borderColor: '#e74c3c', borderColor0: '#27ae60' }} }},
            {{ name:'MA'+p.short+' (短)', type:'line', data: showMAS, lineStyle:{{ color:'#f39c12', width: 1.5 }}, symbol:'none', smooth: true }},
            {{ name:'MA'+p.long+' (长)', type:'line', data: showMAL, lineStyle:{{ color:'#0984e3', width: 1.5 }}, symbol:'none', smooth: true }},
            {{ name:'买入', type:'scatter', data: buySignals.map(s => s.coord), symbolSize: 18,
               itemStyle: {{ color: '#e74c3c', borderColor: '#fff', borderWidth: 2 }},
               symbol: 'triangle', symbolRotate: 0,
               label: {{ show: true, position: 'bottom', formatter: '买入', fontSize: 10, color: '#e74c3c', fontWeight: 'bold', offset: [0, -8] }} }},
            {{ name:'卖出', type:'scatter', data: sellSignals.map(s => s.coord), symbolSize: 18,
               itemStyle: {{ color: '#27ae60', borderColor: '#fff', borderWidth: 2 }},
               symbol: 'triangle', symbolRotate: 180,
               label: {{ show: true, position: 'top', formatter: '卖出', fontSize: 10, color: '#27ae60', fontWeight: 'bold', offset: [0, 8] }} }},
        ]
    }}, true);
    
    // Equity curve
    if (!chartEquity) chartEquity = echarts.init(document.getElementById('chartEquity'));
    chartEquity.setOption({{
        color: ['#e74c3c', '#0984e3', '#999'],
        tooltip: {{ trigger:'axis' }},
        legend: {{ data:['策略净值','买入持有','基准'], bottom:0 }},
        grid: {{ left:80, right:20, top:20, bottom:35 }},
        xAxis: {{ type:'category', data: showDates, axisLabel:{{ show:false }} }},
        yAxis: {{ type:'value', name:'资产 (元)', nameLocation:'center', nameGap:55, axisLabel:{{ fontSize:10 }} }},
        series: [
            {{ name:'策略净值', type:'line', data: showDailyValues, lineStyle:{{ color:'#e74c3c', width:1.5 }}, areaStyle:{{ color:'rgba(231,76,60,0.1)' }}, symbol:'none' }},
            {{ name:'买入持有', type:'line', data: buyHold, lineStyle:{{ color:'#0984e3', width:1, type:'dashed' }}, symbol:'none' }},
            {{ name:'基准', type:'line', data: new Array(showDates.length).fill(INITIAL_CAPITAL), lineStyle:{{ color:'#999', width:0.8, type:'dotted' }}, symbol:'none' }},
        ]
    }}, true);
    
    // Drawdown
    if (!chartDrawdown) chartDrawdown = echarts.init(document.getElementById('chartDrawdown'));
    const ddData = showDrawdowns.map(v => (v * 100).toFixed(2));
    chartDrawdown.setOption({{
        tooltip: {{ trigger:'axis' }},
        grid: {{ left:75, right:20, top:20, bottom:35 }},
        xAxis: {{ type:'category', data: showDates, axisLabel:{{ show:false }} }},
        yAxis: {{ type:'value', name:'回撤 (%)', nameLocation:'center', nameGap:50, axisLabel:{{ fontSize:10 }}, max:0 }},
        series: [
            {{ name:'回撤', type:'line', data:ddData, areaStyle:{{ color:'rgba(231,76,60,0.25)' }}, lineStyle:{{ color:'#e74c3c', width:1 }}, symbol:'none' }},
        ]
    }}, true);
}}

// ====== AREA D: 6-Stock Comparison ======
function renderComparison(allResults) {{
    const codes = STOCK_CODES;
    const names = codes.map(c => STOCK_DATA[c].name);
    const barColors = ['#e74c3c','#0984e3','#f39c12','#27ae60','#8e44ad','#1abc9c'];
    
    // Helper: render single bar chart
    function renderBar(divId, label, key, fmt) {{
        if (!cmpCharts[divId]) cmpCharts[divId] = echarts.init(document.getElementById(divId));
        const data = codes.map((code, i) => ({{
            value: fmt ? fmt(allResults[code][key]) : allResults[code][key],
            itemStyle: {{ color: barColors[i] }}
        }}));
        cmpCharts[divId].setOption({{
            tooltip: {{ trigger:'axis', axisPointer:{{ type:'shadow' }} }},
            grid: {{ left:85, right:30, top:10, bottom:45 }},
            xAxis: {{ type:'category', data:names, axisLabel:{{ rotate:30, fontSize:10 }} }},
            yAxis: {{ type:'value', name:label, nameLocation:'center', nameGap:55, axisLabel:{{ fontSize:10 }} }},
            series: [{{ type:'bar', data:data, label:{{ show:true, position:'top', fontSize:10, formatter:p=>p.value }} }}]
        }}, true);
    }}
    
    renderBar('chartCmpTotalReturn', '总收益率 (%)', 'totalReturn', v => (v * 100).toFixed(2));
    renderBar('chartCmpAnnualReturn', '年化收益率 (%)', 'annualReturn', v => (v * 100).toFixed(2));
    renderBar('chartCmpSharpe', '夏普比率', 'sharpe', v => v.toFixed(2));
    renderBar('chartCmpMaxDD', '最大回撤 (%)', 'maxDD', v => (v * 100).toFixed(2));
    renderBar('chartCmpWinRate', '胜率 (%)', 'winRate', v => (v * 100).toFixed(1));
    renderBar('chartCmpPLRatio', '盈亏比', 'profitLossRatio', v => v.toFixed(2));
    renderBar('chartCmpExcessReturn', '超额收益 (%)', 'excessReturn', v => (v * 100).toFixed(2));
    
    // Risk-return bubble chart
    if (!chartRiskReturn) chartRiskReturn = echarts.init(document.getElementById('chartRiskReturn'));
    const scatterData = codes.map((code, i) => {{
        const r = allResults[code];
        return {{
            name: names[i],
            value: [parseFloat((r.annualVol * 100).toFixed(1)), parseFloat((r.annualReturn * 100).toFixed(1)), r.sharpe.toFixed(2)],
            symbolSize: Math.max(18, r.sharpe * 25 + 12),
            itemStyle: {{ color: barColors[i] }}
        }};
    }});
    
    chartRiskReturn.setOption({{
        tooltip: {{
            trigger:'item',
            formatter: p => `${{p.name}}<br/>年化波动率: ${{p.value[0]}}%<br/>年化收益率: ${{p.value[1]}}%<br/>夏普比率: ${{p.value[2]}}`
        }},
        grid: {{ left:80, right:60, top:20, bottom:55 }},
        xAxis: {{ type:'value', name:'年化波动率 (%)', nameLocation:'center', nameGap:35, axisLabel:{{ fontSize:10 }} }},
        yAxis: {{ type:'value', name:'年化收益率 (%)', nameLocation:'center', nameGap:50, axisLabel:{{ fontSize:10 }}, splitLine:{{ lineStyle:{{ type:'dashed' }} }} }},
        series: [{{
            type:'scatter',
            data: scatterData,
            label: {{ show:true, formatter:p=>p.name, position:'right', fontSize:10 }},
        }}]
    }}, true);
}}

// ====== Event handlers ======
function onParamChange() {{
    clearTimeout(debounceTimer);
    // Sync slider → number input
    syncSliderToNum('shortMA');
    syncSliderToNum('longMA');
    syncSliderToNum('positionPct');
    syncSliderToNum('stopLossPct');
    debounceTimer = setTimeout(renderAll, 300);
}}

function onNumChange(sliderId) {{
    // Sync number input → slider
    const numEl = document.getElementById(sliderId + 'Num');
    const sliderEl = document.getElementById(sliderId);
    let val = parseInt(numEl.value);
    const min = parseInt(numEl.min);
    const max = parseInt(numEl.max);
    if (isNaN(val)) val = min;
    val = Math.max(min, Math.min(max, val));
    numEl.value = val;
    sliderEl.value = val;
    // For longMA, ensure > shortMA
    if (sliderId === 'longMA') {{
        const short = parseInt(document.getElementById('shortMA').value);
        if (val <= short) val = short + 1;
        numEl.value = val;
        sliderEl.value = val;
    }}
    onParamChange();
}}

function syncSliderToNum(sliderId) {{
    const sliderEl = document.getElementById(sliderId);
    const numEl = document.getElementById(sliderId + 'Num');
    numEl.value = sliderEl.value;
}}

function toggleCollapsible(header) {{
    header.classList.toggle('open');
    header.nextElementSibling.classList.toggle('show');
}}

// ====== Keyboard navigation ======
document.addEventListener('keydown', e => {{
    if (e.key === 'ArrowLeft') {{ currentStockIdx = Math.max(0, currentStockIdx - 1); renderAll(); }}
    if (e.key === 'ArrowRight') {{ currentStockIdx = Math.min(STOCK_CODES.length - 1, currentStockIdx + 1); renderAll(); }}
}});

// ====== Init ======
window.addEventListener('resize', () => {{
    [chartMain, chartEquity, chartDrawdown, chartRiskReturn].forEach(c => c && c.resize());
    Object.values(cmpCharts).forEach(c => c && c.resize());
}});
renderAll();
</script>
</body>
</html>"""

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Dashboard saved to {OUTPUT_FILE}")
print(f"Size: {len(html.encode('utf-8')) / 1024:.1f} KB")
