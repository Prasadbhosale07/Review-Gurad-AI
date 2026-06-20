/**
 * Fake Review Detection System — Frontend Logic
 * Fixed: proper error handling so page never freezes when Flask isn't running
 */

const API = 'http://localhost:5000/api';

const state = { username: null, dashChart1: null, dashChart2: null, histPage: 1 };

// ── Utils ────────────────────────────────────

function showToast(msg, type = 'info') {
  const container = document.getElementById('toastContainer');
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.textContent = msg;
  container.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

function showPage(id) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.getElementById(id).classList.add('active');
}

function setNavActive(navId) {
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  const el = document.getElementById(navId);
  if (el) el.classList.add('active');
}

/** All API calls go through here — network errors are caught, never thrown */
async function apiFetch(path, opts = {}) {
  try {
    const res = await fetch(API + path, {
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      ...opts,
    });
    const data = await res.json();
    return { ok: res.ok, status: res.status, data };
  } catch (err) {
    return { ok: false, status: 0, data: { error: 'Cannot connect to server.' } };
  }
}

function showServerDownBanner() {
  if (document.getElementById('serverDownBanner')) return;
  const b = document.createElement('div');
  b.id = 'serverDownBanner';
  b.style.cssText = `position:fixed;top:0;left:0;right:0;z-index:9999;
    background:#2d1a1a;border-bottom:2px solid #fc8181;color:#fc8181;
    padding:12px 20px;font-size:.84rem;display:flex;align-items:center;gap:12px;`;
  b.innerHTML = `<span style="font-size:1.2rem">⚠</span>
    <span><strong>Flask is not running.</strong> Open a terminal and run:
    <code style="background:#3d1f1f;padding:2px 8px;border-radius:4px;margin:0 4px">
      cd backend &amp;&amp; python app.py
    </code> then refresh.</span>
    <button onclick="this.parentElement.remove()"
      style="margin-left:auto;background:none;border:none;color:#fc8181;cursor:pointer;font-size:1.2rem">✕</button>`;
  document.body.prepend(b);
}

// ── Auth routing ─────────────────────────────

async function checkAuthAndRoute() {
  const { ok, status, data } = await apiFetch('/auth/status');
  if (status === 0) { showPage('authPage'); showServerDownBanner(); return; }
  if (ok && data.authenticated) {
    state.username = data.username;
    document.getElementById('topbarUsername').textContent = data.username;
    showPage('appPage');
    navigateTo('analyzer');
  } else {
    showPage('authPage');
  }
}

// Tab switching
document.querySelectorAll('.auth-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.auth-form').forEach(f => f.classList.remove('active'));
    tab.classList.add('active');
    document.getElementById(tab.dataset.target).classList.add('active');
    clearAuthMsgs();
  });
});

function clearAuthMsgs() {
  ['loginError','regError','regSuccess'].forEach(id => {
    const el = document.getElementById(id);
    if (el) { el.style.display = 'none'; el.textContent = ''; }
  });
}

// Login
document.getElementById('loginForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = document.getElementById('loginBtn');
  const username = document.getElementById('loginUsername').value.trim();
  const password = document.getElementById('loginPassword').value;
  btn.classList.add('loading'); btn.disabled = true;
  clearAuthMsgs();

  const { ok, status, data } = await apiFetch('/login', {
    method: 'POST', body: JSON.stringify({ username, password })
  });
  btn.classList.remove('loading'); btn.disabled = false;

  if (status === 0) {
    const el = document.getElementById('loginError');
    el.textContent = '⚠ Server not running. Start Flask: cd backend && python app.py';
    el.style.display = 'block';
    showServerDownBanner(); return;
  }
  if (ok) {
    const b = document.getElementById('serverDownBanner');
    if (b) b.remove();
    state.username = data.username;
    document.getElementById('topbarUsername').textContent = data.username;
    showPage('appPage'); navigateTo('analyzer');
  } else {
    const el = document.getElementById('loginError');
    el.textContent = data.error || 'Login failed.';
    el.style.display = 'block';
  }
});

// Register
document.getElementById('registerForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = document.getElementById('registerBtn');
  const username = document.getElementById('regUsername').value.trim();
  const password = document.getElementById('regPassword').value;
  const confirm  = document.getElementById('regConfirm').value;
  clearAuthMsgs();

  if (password !== confirm) {
    const el = document.getElementById('regError');
    el.textContent = 'Passwords do not match.'; el.style.display = 'block'; return;
  }
  btn.classList.add('loading'); btn.disabled = true;

  const { ok, status, data } = await apiFetch('/register', {
    method: 'POST', body: JSON.stringify({ username, password })
  });
  btn.classList.remove('loading'); btn.disabled = false;

  if (status === 0) {
    const el = document.getElementById('regError');
    el.textContent = '⚠ Server not running. Start Flask: cd backend && python app.py';
    el.style.display = 'block'; showServerDownBanner(); return;
  }
  if (ok) {
    const s = document.getElementById('regSuccess');
    s.textContent = '✅ Account created! Please log in.'; s.style.display = 'block';
    document.getElementById('registerForm').reset();
  } else {
    const el = document.getElementById('regError');
    el.textContent = data.error || 'Registration failed.'; el.style.display = 'block';
  }
});

// Logout
document.getElementById('logoutBtn').addEventListener('click', async () => {
  await apiFetch('/logout', { method: 'POST' });
  state.username = null; showPage('authPage');
});

// ── Navigation ───────────────────────────────

function navigateTo(section) {
  document.querySelectorAll('.app-section').forEach(s => s.style.display = 'none');
  document.getElementById(`section-${section}`).style.display = 'block';
  setNavActive(`nav-${section}`);
  if (section === 'dashboard') loadDashboard();
  if (section === 'history')   loadHistory(1);
}

document.querySelectorAll('.nav-item[data-section]').forEach(item => {
  item.addEventListener('click', () => navigateTo(item.dataset.section));
});

// ── Analyzer ─────────────────────────────────

const reviewTA   = document.getElementById('reviewTextarea');
const charCount  = document.getElementById('charCount');
const analyzeBtn = document.getElementById('analyzeBtn');
const validMsg   = document.getElementById('validationMsg');

reviewTA.addEventListener('input', () => {
  charCount.textContent = `${reviewTA.value.length} characters`;
  validMsg.style.display = 'none';
});

analyzeBtn.addEventListener('click', analyzeReview);

async function analyzeReview() {
  const text = reviewTA.value.trim();
  if (!text) {
    validMsg.textContent = '⚠ Please enter a review to analyze.';
    validMsg.style.display = 'block'; reviewTA.focus(); return;
  }
  if (text.length < 10) {
    validMsg.textContent = '⚠ Review is too short (minimum 10 characters).';
    validMsg.style.display = 'block'; return;
  }

  analyzeBtn.classList.add('loading'); analyzeBtn.disabled = true;
  hideResult();

  const { ok, status, data } = await apiFetch('/predict', {
    method: 'POST', body: JSON.stringify({ review_text: text })
  });

  analyzeBtn.classList.remove('loading'); analyzeBtn.disabled = false;

  if (status === 0) {
    validMsg.textContent = '⚠ Server not running. Start Flask: cd backend && python app.py';
    validMsg.style.display = 'block'; showServerDownBanner(); return;
  }
  if (ok) {
    displayResult(data);
  } else {
    validMsg.textContent = `⚠ ${data.error || 'Prediction failed.'}`;
    validMsg.style.display = 'block';
    showToast(data.error || 'Prediction failed.', 'error');
  }
}

function hideResult() {
  document.getElementById('resultEmpty').style.display = 'flex';
  document.getElementById('resultDisplay').style.display = 'none';
}

function displayResult(data) {
  document.getElementById('resultEmpty').style.display = 'none';
  const rd = document.getElementById('resultDisplay');
  rd.style.display = 'block';

  const isFake = data.is_fake;
  const conf   = data.confidence;
  const cls    = isFake ? 'fake' : 'genuine';

  const banner = document.getElementById('verdictBanner');
  banner.className = `verdict-banner ${cls}`;
  document.getElementById('verdictIcon').textContent  = isFake ? '🚨' : '✅';
  document.getElementById('verdictLabel').textContent = isFake ? 'Fake Review' : 'Genuine Review';
  document.getElementById('verdictSub').textContent   = isFake
    ? 'This review shows signs of being inauthentic.'
    : 'This review appears to be authentic.';

  document.getElementById('confValue').textContent = `${conf.toFixed(1)}%`;
  const fill = document.getElementById('confBarFill');
  fill.className = `confidence-bar-fill ${cls}`;
  fill.style.width = '0%';
  setTimeout(() => { fill.style.width = `${conf}%`; }, 50);

  const sigWrap = document.getElementById('signalsWrap');
  const sigCont = document.getElementById('signalsContainer');
  sigCont.innerHTML = '';
  if (data.signals && data.signals.length > 0) {
    sigWrap.style.display = 'block';
    data.signals.forEach(s => {
      const chip = document.createElement('span');
      chip.className = 'signal-chip';
      chip.textContent = `⚠ ${s}`;
      sigCont.appendChild(chip);
    });
  } else {
    sigWrap.style.display = 'none';
  }

  rd.style.animation = 'none'; void rd.offsetHeight; rd.style.animation = 'fadeIn .35s ease';
}

document.getElementById('clearBtn').addEventListener('click', () => {
  reviewTA.value = ''; charCount.textContent = '0 characters';
  validMsg.style.display = 'none'; hideResult();
});

// ── Dashboard ────────────────────────────────

async function loadDashboard() {
  const loading = document.getElementById('dashLoading');
  const content = document.getElementById('dashContent');
  loading.classList.add('show'); content.style.display = 'none';

  const { ok, data } = await apiFetch('/dashboard');
  loading.classList.remove('show');
  if (!ok) { showToast(data.error || 'Failed to load dashboard.', 'error'); return; }

  const s = data.stats;
  document.getElementById('statTotal').textContent   = s.total || 0;
  document.getElementById('statFake').textContent    = s.fake_count || 0;
  document.getElementById('statGenuine').textContent = s.genuine_count || 0;
  document.getElementById('statAvg').textContent     = s.avg_confidence
    ? `${parseFloat(s.avg_confidence).toFixed(1)}%` : '—';

  renderDonut(s.fake_count || 0, s.genuine_count || 0);
  renderTrend(data.trend || []);
  renderRecentTable(data.recent || []);
  content.style.display = 'block';
}

function renderDonut(fake, genuine) {
  const ctx = document.getElementById('donutChart').getContext('2d');
  if (state.dashChart1) state.dashChart1.destroy();
  state.dashChart1 = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Fake', 'Genuine'],
      datasets: [{ data: [fake, genuine],
        backgroundColor: ['rgba(252,129,129,.85)', 'rgba(104,211,145,.85)'],
        borderColor: ['#fc8181','#68d391'], borderWidth: 1, hoverOffset: 6 }]
    },
    options: { cutout: '72%',
      plugins: { legend: { position: 'bottom', labels: { color: '#7a8498', padding: 16, font: { size: 12 } } } },
      animation: { duration: 800 } }
  });
}

function renderTrend(trend) {
  const ctx = document.getElementById('trendChart').getContext('2d');
  if (state.dashChart2) state.dashChart2.destroy();
  state.dashChart2 = new Chart(ctx, {
    type: 'bar',
    data: { labels: trend.map(t => t.day), datasets: [
      { label:'Fake',    data: trend.map(t=>t.fake||0),    backgroundColor:'rgba(252,129,129,.7)', borderRadius:4 },
      { label:'Genuine', data: trend.map(t=>t.genuine||0), backgroundColor:'rgba(104,211,145,.7)', borderRadius:4 }
    ]},
    options: { responsive:true, maintainAspectRatio:false,
      scales: {
        x: { ticks:{color:'#7a8498',font:{size:11}}, grid:{color:'rgba(255,255,255,.04)'} },
        y: { ticks:{color:'#7a8498',font:{size:11}}, grid:{color:'rgba(255,255,255,.06)'}, beginAtZero:true }
      },
      plugins: { legend: { labels: { color:'#7a8498', font:{size:12} } } },
      animation: { duration: 600 } }
  });
}

function renderRecentTable(reviews) {
  const tbody = document.getElementById('recentTableBody');
  tbody.innerHTML = '';
  if (!reviews.length) {
    tbody.innerHTML = `<tr><td colspan="4"><div class="empty-state">
      <div class="empty-state-icon">📭</div>
      <div class="empty-state-text">No reviews analyzed yet.</div>
    </div></td></tr>`;
    return;
  }
  reviews.forEach(r => {
    const tr = document.createElement('tr');
    const cls = r.prediction === 'Fake' ? 'fake' : 'genuine';
    tr.innerHTML = `
      <td><div class="review-snippet">${escapeHtml(r.review_text)}</div></td>
      <td><span class="badge ${cls}">${r.prediction}</span></td>
      <td class="mono">${parseFloat(r.confidence).toFixed(1)}%</td>
      <td class="mono text-muted">${r.created_at}</td>`;
    tbody.appendChild(tr);
  });
}

// ── History ──────────────────────────────────

async function loadHistory(page = 1) {
  state.histPage = page;
  const list   = document.getElementById('historyList');
  const pgWrap = document.getElementById('paginationWrap');
  list.innerHTML = `<div class="loading-overlay show"><div class="page-spinner"></div> Loading…</div>`;

  const { ok, data } = await apiFetch(`/history?page=${page}`);
  if (!ok) {
    list.innerHTML = `<div class="empty-state">
      <div class="empty-state-icon">⚠</div>
      <div class="empty-state-text">${data.error || 'Failed to load history.'}</div></div>`;
    return;
  }
  list.innerHTML = '';
  if (!data.reviews || !data.reviews.length) {
    list.innerHTML = `<div class="empty-state">
      <div class="empty-state-icon">📭</div>
      <div class="empty-state-text">No reviews yet. Analyze something first!</div></div>`;
    pgWrap.innerHTML = ''; return;
  }
  data.reviews.forEach(r => {
    const cls = r.prediction === 'Fake' ? 'fake' : 'genuine';
    const div = document.createElement('div');
    div.className = 'history-item';
    div.innerHTML = `
      <div><div class="history-review">${escapeHtml(r.review_text)}</div></div>
      <div class="history-meta">
        <span class="badge ${cls}">${r.prediction}</span>
        <span class="history-conf">${parseFloat(r.confidence).toFixed(1)}%</span>
        <span class="history-time">${r.created_at}</span></div>`;
    list.appendChild(div);
  });
  pgWrap.innerHTML = '';
  if (data.pages > 1) {
    for (let i = 1; i <= data.pages; i++) {
      const btn = document.createElement('button');
      btn.className = `btn ${i === page ? 'btn-primary' : 'btn-ghost'}`;
      btn.style.padding = '8px 14px'; btn.textContent = i;
      btn.addEventListener('click', () => loadHistory(i));
      pgWrap.appendChild(btn);
    }
  }
}

// ── Helpers ──────────────────────────────────

function escapeHtml(str) {
  const d = document.createElement('div');
  d.appendChild(document.createTextNode(str));
  return d.innerHTML;
}

// ── Init ─────────────────────────────────────
checkAuthAndRoute();