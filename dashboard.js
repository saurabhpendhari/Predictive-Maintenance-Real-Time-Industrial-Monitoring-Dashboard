const $ = (id) => document.getElementById(id);
const labels = [], values = [];
let alerts = [];
const chart = new Chart($('trendChart'), {
  type: 'line',
  data: { labels, datasets: [{ label: 'Temperature °C', data: values, borderColor: '#3867e8', backgroundColor: 'rgba(56,103,232,.08)', fill: true, tension: .35, pointRadius: 2, borderWidth: 2 }] },
  options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { grid: { display: false }, ticks: { maxTicksLimit: 6, color: '#9aa4b2', font: { size: 9 } } }, y: { grid: { color: '#f0f2f6' }, ticks: { color: '#9aa4b2', font: { size: 9 } } } } }
});
function addAlert(reading) {
  if (alerts.some(a => a.id === reading.id)) return;
  alerts.unshift({id: reading.id, probability: reading.failure_probability, timestamp: reading.timestamp});
  alerts = alerts.slice(0, 5);
  $('alert-count').textContent = `${alerts.length} event${alerts.length === 1 ? '' : 's'}`;
  $('alert-list').innerHTML = alerts.map(a => `<div class="alert-item"><div class="alert-mark">!</div><div class="alert-text"><b>High failure risk detected · ${'MACHINE-01'}</b><small>${new Date(a.timestamp).toLocaleString()} · Check sensor readings and schedule inspection.</small></div><div class="alert-risk">${Math.round(a.probability * 100)}% risk</div></div>`).join('');
}
async function refresh() {
  try {
    const response = await fetch('/api/latest');
    const data = await response.json();
    if (!data.ready) return;
    const r = data.reading;
    ['temperature','vibration','pressure','rpm','current'].forEach(key => $(key).textContent = Number(r[key]).toFixed(1));
    const pct = Math.round(r.failure_probability * 100);
    $('probability').textContent = `${pct}%`;
    $('gauge').style.background = `conic-gradient(${pct >= window.ALERT_THRESHOLD ? '#df5555' : '#3867e8'} ${pct * 3.6}deg, #e9edf4 0deg)`;
    $('status').textContent = r.status;
    $('status').className = `status ${r.status === 'ALERT' ? 'alert' : 'normal'}`;
    $('risk-title').textContent = r.status === 'ALERT' ? 'Inspection recommended' : 'Machine operating normally';
    $('risk-description').textContent = r.status === 'ALERT' ? 'Predicted failure probability is above the alert threshold. Review the equipment and plan maintenance.' : 'Current sensor readings are below the configured risk threshold. Continue monitoring.';
    const time = new Date(r.timestamp).toLocaleTimeString();
    $('clock').textContent = new Date().toLocaleTimeString();
    $('last-update').textContent = `Last sensor update: ${time}`;
    labels.push(time); values.push(r.temperature);
    if (labels.length > 30) { labels.shift(); values.shift(); }
    chart.update('none');
    if (r.failure_probability >= r.threshold) addAlert(r);
  } catch (error) { $('last-update').textContent = 'Connection issue: retrying...'; }
}
$('clock').textContent = new Date().toLocaleTimeString();
refresh();
setInterval(refresh, 2000);
