import json

with open("/home/claude/ecommerce_project/dashboard/dashboard_data.json") as f:
    data = json.load(f)

k = data["kpi"]

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Ledger &amp; Larder \u2014 Retail Performance Review</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
<style>
  :root{
    --bg:#16232E; --panel:#1C2C39; --panel-line:#2C3E4C;
    --ink:#F2EFE9; --ink-muted:#93A6B4;
    --gold:#D9A441; --coral:#E2775E; --sage:#7FAE93;
    --font-display:'Fraunces', Georgia, serif;
    --font-body:'IBM Plex Sans', sans-serif;
    --font-mono:'IBM Plex Mono', monospace;
  }
  *{box-sizing:border-box;}
  body{margin:0; background:var(--bg); color:var(--ink); font-family:var(--font-body); line-height:1.5;}
  .wrap{max-width:1180px; margin:0 auto; padding:48px 32px 80px;}

  header{display:flex; justify-content:space-between; align-items:flex-end; gap:24px;
    border-bottom:1px solid var(--panel-line); padding-bottom:28px; margin-bottom:36px; flex-wrap:wrap;}
  header h1{font-family:var(--font-display); font-weight:500; font-size:2.1rem; margin:0 0 6px;}
  header p{color:var(--ink-muted); margin:0; max-width:46ch;}
  .period{font-family:var(--font-mono); font-size:0.8rem; color:var(--gold); text-align:right;}

  .kpi-row{display:grid; grid-template-columns:repeat(6,1fr); gap:1px; background:var(--panel-line);
    border:1px solid var(--panel-line); margin-bottom:44px;}
  .kpi{background:var(--panel); padding:20px 16px;}
  .kpi .label{font-size:0.78rem; color:var(--ink-muted); margin-bottom:8px;}
  .kpi .value{font-family:var(--font-display); font-size:1.5rem; color:var(--ink);}
  .kpi.accent .value{color:var(--gold);}

  .grid{display:grid; grid-template-columns:1.4fr 1fr; gap:24px; margin-bottom:24px;}
  .panel{background:var(--panel); border:1px solid var(--panel-line); padding:24px;}
  .panel h2{font-family:var(--font-display); font-weight:500; font-size:1.15rem; margin:0 0 4px;}
  .panel .sub{color:var(--ink-muted); font-size:0.85rem; margin:0 0 18px;}
  .panel canvas{max-height:280px;}

  .two-col{grid-template-columns:1fr 1fr;}

  table{width:100%; border-collapse:collapse; font-size:0.88rem;}
  th{text-align:left; font-weight:500; color:var(--ink-muted); font-size:0.78rem;
     padding:8px 6px; border-bottom:1px solid var(--panel-line);}
  td{padding:10px 6px; border-bottom:1px solid rgba(44,62,76,0.5);}
  tr:last-child td{border-bottom:none;}
  .seg-bar{height:6px; background:var(--panel-line); border-radius:3px; overflow:hidden; margin-top:4px;}
  .seg-bar span{display:block; height:100%; background:var(--sage);}

  footer{margin-top:40px; color:var(--ink-muted); font-size:0.8rem; border-top:1px solid var(--panel-line); padding-top:20px;}
  @media (max-width:900px){ .kpi-row{grid-template-columns:repeat(3,1fr);} .grid, .two-col{grid-template-columns:1fr;} }
</style>
</head>
<body>
<div class="wrap">

  <header>
    <div>
      <h1>Ledger &amp; Larder \u2014 Retail Performance Review</h1>
      <p>Home &amp; lifestyle e-commerce \u00b7 sales, product, and customer analysis</p>
    </div>
    <div class="period">DEC 2023 \u2013 NOV 2024</div>
  </header>

  <div class="kpi-row" id="kpiRow"></div>

  <div class="grid">
    <div class="panel">
      <h2>Revenue by month</h2>
      <p class="sub">Clear holiday-season lift in December and November</p>
      <canvas id="monthlyChart"></canvas>
    </div>
    <div class="panel">
      <h2>Revenue by category</h2>
      <p class="sub">Garden and Stationery lead a fairly even spread</p>
      <canvas id="categoryChart"></canvas>
    </div>
  </div>

  <div class="grid two-col">
    <div class="panel">
      <h2>Top products by revenue</h2>
      <p class="sub">Best sellers across the full catalog</p>
      <canvas id="productsChart"></canvas>
    </div>
    <div class="panel">
      <h2>Revenue by country</h2>
      <p class="sub">UK remains the core market by a wide margin</p>
      <canvas id="countryChart"></canvas>
    </div>
  </div>

  <div class="panel">
    <h2>Customers by RFM segment</h2>
    <p class="sub">Recency &middot; Frequency &middot; Monetary segmentation of registered customers</p>
    <table id="segTable"></table>
  </div>

  <footer>
    Data: synthetic dataset generated to mirror the structure of the UCI &quot;Online Retail II&quot; dataset &middot;
    cleaned to exclude cancellations and data-entry errors &middot; built with SQL, pandas, and Chart.js.
  </footer>
</div>

<script>
const DATA = __DATA_JSON__;

document.getElementById("kpiRow").innerHTML = `
  <div class="kpi accent"><div class="label">Total revenue</div><div class="value">$${(DATA.kpi.total_revenue/1e6).toFixed(2)}M</div></div>
  <div class="kpi"><div class="label">Orders</div><div class="value">${DATA.kpi.distinct_orders.toLocaleString()}</div></div>
  <div class="kpi"><div class="label">Avg order value</div><div class="value">$${DATA.kpi.aov.toFixed(2)}</div></div>
  <div class="kpi"><div class="label">Customers</div><div class="value">${DATA.kpi.registered_customers.toLocaleString()}</div></div>
  <div class="kpi"><div class="label">Repeat rate</div><div class="value">${DATA.kpi.repeat_rate.toFixed(1)}%</div></div>
  <div class="kpi"><div class="label">Cancellation rate</div><div class="value">${DATA.kpi.cancellation_rate.toFixed(1)}%</div></div>
`;

Chart.defaults.color = "#93A6B4";
Chart.defaults.font.family = "IBM Plex Sans";
Chart.defaults.borderColor = "#2C3E4C";

new Chart(document.getElementById("monthlyChart"), {
  type: "line",
  data: { labels: DATA.monthly.labels, datasets: [{ data: DATA.monthly.values,
    borderColor: "#D9A441", backgroundColor: "rgba(217,164,65,0.15)", fill: true, tension: 0.35, pointRadius: 3 }]},
  options: { plugins:{legend:{display:false}}, scales:{ y:{ ticks:{ callback:v=>'$'+(v/1000)+'k' } } } }
});

new Chart(document.getElementById("categoryChart"), {
  type: "bar",
  data: { labels: DATA.by_category.labels, datasets: [{ data: DATA.by_category.values, backgroundColor: "#7FAE93" }]},
  options: { indexAxis:'y', plugins:{legend:{display:false}}, scales:{ x:{ ticks:{ callback:v=>'$'+(v/1000)+'k' } } } }
});

new Chart(document.getElementById("productsChart"), {
  type: "bar",
  data: { labels: DATA.top_products.labels, datasets: [{ data: DATA.top_products.values, backgroundColor: "#E2775E" }]},
  options: { indexAxis:'y', plugins:{legend:{display:false}}, scales:{ x:{ ticks:{ callback:v=>'$'+(v/1000)+'k' } } } }
});

new Chart(document.getElementById("countryChart"), {
  type: "bar",
  data: { labels: DATA.by_country.labels, datasets: [{ data: DATA.by_country.values, backgroundColor: "#D9A441" }]},
  options: { indexAxis:'y', plugins:{legend:{display:false}}, scales:{ x:{ ticks:{ callback:v=>'$'+(v/1000)+'k' } } } }
});

const totalSegRev = DATA.segments.revenue.reduce((a,b)=>a+b,0);
let rows = '<tr><th>Segment</th><th>Customers</th><th>Revenue</th><th>Share of revenue</th></tr>';
DATA.segments.labels.forEach((label,i)=>{
  const rev = DATA.segments.revenue[i];
  const pct = (rev/totalSegRev*100);
  rows += `<tr>
    <td>${label}</td>
    <td>${DATA.segments.customers[i]}</td>
    <td>$${rev.toLocaleString(undefined,{maximumFractionDigits:0})}</td>
    <td style="width:180px">${pct.toFixed(1)}%<div class="seg-bar"><span style="width:${pct}%"></span></div></td>
  </tr>`;
});
document.getElementById("segTable").innerHTML = rows;
</script>
</body>
</html>
"""

html = html.replace("__DATA_JSON__", json.dumps(data))
with open("/home/claude/ecommerce_project/dashboard/dashboard.html", "w") as f:
    f.write(html)
print("Dashboard written.", len(html), "bytes")
