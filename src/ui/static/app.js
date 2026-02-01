// Utility functions
function $(id) {
  return document.getElementById(id);
}

function parseTickers(raw) {
  return raw
    .split(",")
    .map((s) => s.trim())
    .filter((s) => s.length > 0)
    .map((s) => s.toUpperCase());
}

// Human-friendly name hints for common symbols (extend anytime)
const SYMBOL_HINTS = {
  SPY: "SPY = S&P 500 ETF",
  QQQ: "QQQ = Nasdaq-100 ETF",
  VTI: "VTI = Total US Stock Market ETF",
  VT: "VT = Total World Stock ETF",
  AAPL: "AAPL = Apple",
  MSFT: "MSFT = Microsoft",
  TSLA: "TSLA = Tesla",
  AMZN: "AMZN = Amazon",
  NVDA: "NVDA = Nvidia",
};

function formatSymbolsHelp(symbols) {
  const uniq = Array.from(new Set((symbols || []).map(s => String(s).toUpperCase())));
  if (uniq.length === 0) return "Examples: SPY (S&P 500), QQQ (Nasdaq-100), AAPL (Apple).";

  const known = uniq
    .filter(s => SYMBOL_HINTS[s])
    .slice(0, 4)
    .map(s => SYMBOL_HINTS[s]);

  if (known.length === 0) return "Examples: SPY (S&P 500), QQQ (Nasdaq-100), AAPL (Apple).";
  return known.join(" • ");
}

// Optional: show help text if your HTML contains an element with id="tickers-help"
function updateTickersHelp() {
  const input = $("tickers");
  const helpEl = $("tickers-help"); // optional HTML element

  if (!input) return;

  const symbols = parseTickers(input.value || "");
  const msg = formatSymbolsHelp(symbols);

  // Always-visible hint
  input.placeholder =
    "Examples: SPY (S&P 500), QQQ (Nasdaq-100), AAPL (Apple)";

  // Hover tooltip
  input.title = msg;

  // Optional visible text below input
  if (helpEl) {
    helpEl.textContent = msg;
  }
}


// Quick-add: supports buttons like onclick="addSymbol('SPY')"
function addSymbol(sym) {
  const el = $("tickers");
  if (!el) return;

  const current = el.value || "";
  const parts = current
    .split(",")
    .map(s => s.trim().toUpperCase())
    .filter(Boolean);

  const S = String(sym || "").trim().toUpperCase();
  if (!S) return;

  if (!parts.includes(S)) parts.push(S);
  el.value = parts.join(", ");
  updateTickersHelp();
  el.focus();
}


function setError(msg) {
  const el = $("error");
  if (!msg) {
    el.hidden = true;
    el.textContent = "";
    return;
  }
  el.hidden = false;
  el.textContent = msg;
}

function fmtPct(x) {
  if (typeof x !== "number" || Number.isNaN(x)) return "—";
  return `${(x * 100).toFixed(2)}%`;
}

function fmtNum(x) {
  if (typeof x !== "number" || Number.isNaN(x)) return "—";
  return x.toFixed(4);
}

function fmtCurrency(value) {
  return `€${value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

function fmtDate(dateStr) {
  if (!dateStr) return "—";
  const d = new Date(dateStr);
  return Number.isNaN(d.getTime()) ? "—" : d.toLocaleDateString();
}

// Escape HTML to avoid injection, then convert simple markdown-like lists
function escapeHtml(unsafe) {
  if (!unsafe && unsafe !== 0) return "";
  return String(unsafe)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function formatRecommendation(text) {
  if (!text) return "";
  const esc = escapeHtml(text);
  const lines = esc.split(/\r?\n/);
  let html = "";
  let inList = false;

  for (const rawLine of lines) {
    const line = rawLine.trim();
    // Headings marked with ### or ## become section headings
    if (/^###?\s+/.test(line)) {
      if (inList) { html += '</ul>'; inList = false; }
      const heading = line.replace(/^###?\s+/, '');
      html += `<h3 class="rec-heading">${heading}</h3>`;
      continue;
    }
    if (/^[-*]\s+/.test(line)) {
      if (!inList) { html += '<ul class="rec-list">'; inList = true; }
      html += `<li>${line.replace(/^[-*]\s+/, "")}</li>`;
    } else {
      if (inList) { html += '</ul>'; inList = false; }
      if (line === "") {
        html += '<p class="rec-paragraph rec-empty"></p>';
      } else {
        html += `<p class="rec-paragraph">${line}</p>`;
      }
    }
  }
  if (inList) html += '</ul>';
  return html;
}

// Copy recommendation plain text to clipboard and show a small toast
function copyRecommendation() {
  const raw = window.__lastRecommendationRaw || (document.getElementById('recommendation-text') && document.getElementById('recommendation-text').innerText) || '';
  if (!raw) return showCopyToast('Nothing to copy');

  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(raw).then(() => showCopyToast('Copied!'))
      .catch(() => fallbackCopy(raw));
  } else {
    fallbackCopy(raw);
  }
}

function fallbackCopy(text) {
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed'; ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    showCopyToast('Copied!');
  } catch (e) {
    showCopyToast('Copy failed');
  }
}

function showCopyToast(message) {
  const toast = document.createElement('div');
  toast.className = 'copy-toast';
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => { toast.classList.add('visible'); }, 10);
  setTimeout(() => { toast.classList.remove('visible'); setTimeout(() => toast.remove(), 300); }, 1800);
}

// Mock data for dashboard
const mockData = {
  income: 4500,
  spending: 2800,
  savings: 1700,
  spendingCategories: [
    { name: "Groceries", value: 800, color: "#10B981" },
    { name: "Transport", value: 450, color: "#3B82F6" },
    { name: "Entertainment", value: 350, color: "#8B5CF6" },
    { name: "Utilities", value: 400, color: "#F59E0B" },
    { name: "Other", value: 800, color: "#6B7280" }
  ],
  portfolio: [
    { name: "SPY", value: 5200, percentage: 40 },
    { name: "QQQ", value: 3900, percentage: 30 },
    { name: "Savings", value: 3806, percentage: 30 }
  ]
};

// Initialize dashboard
function initDashboard() {
  updateSummaryCards();
  renderSpendingChart();
  renderPortfolioChart();
  renderSpendingCategories();
  renderPortfolioList();
  primeBudgetFormDefaults();
}

function setTextSafe(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}

function setStyleSafe(id, prop, value) {
  const el = document.getElementById(id);
  if (el) el.style[prop] = value;
}

function updateSummaryCards() {
  setTextSafe("income-value", fmtCurrency(mockData?.income ?? 0));
  setTextSafe("spending-value", fmtCurrency(mockData?.spending ?? 0));
  setTextSafe("savings-value", fmtCurrency(mockData?.savings ?? 0));

  const savingsRate =
    mockData?.income > 0
      ? (mockData.savings / mockData.income) * 100
      : 0;

  setStyleSafe("savings-progress", "width", `${savingsRate}%`);
}


function renderSpendingChart() {
  const canvas = document.getElementById("spending-chart");
  if (!canvas || !canvas.parentElement) return;
  const container = canvas.parentElement;
  const width = container.clientWidth;
  const height = 200;
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  const padding = 40;
  const chartWidth = width - padding * 2;
  const chartHeight = height - padding * 2;

  // Clear canvas
  ctx.clearRect(0, 0, width, height);

  const categories = mockData.spendingCategories;
  const maxValue = Math.max(...categories.map(c => c.value));
  const barWidth = chartWidth / categories.length;
  const spacing = barWidth * 0.2;

  // Draw bars
  categories.forEach((category, index) => {
    const barHeight = (category.value / maxValue) * chartHeight;
    const x = padding + index * barWidth + spacing / 2;
    const y = height - padding - barHeight;

    // Draw bar
    ctx.fillStyle = category.color;
    ctx.fillRect(x, y, barWidth - spacing, barHeight);

    // Draw value label
    ctx.fillStyle = "#111827";
    ctx.font = "12px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(fmtCurrency(category.value), x + (barWidth - spacing) / 2, y - 5);

    // Draw category label
    ctx.fillStyle = "#6B7280";
    ctx.font = "10px sans-serif";
    ctx.fillText(category.name, x + (barWidth - spacing) / 2, height - padding + 15);
  });

  // Draw axes
  ctx.strokeStyle = "#E5E7EB";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(padding, height - padding);
  ctx.lineTo(width - padding, height - padding);
  ctx.stroke();
}

function renderSpendingCategories() {
  const container = $("spending-categories");
  container.innerHTML = "";
  
  mockData.spendingCategories.forEach(category => {
    const item = document.createElement("div");
    item.className = "category-item";
    item.innerHTML = `
      <div class="category-name">${category.name}</div>
      <div class="category-value">${fmtCurrency(category.value)}</div>
    `;
    container.appendChild(item);
  });
}

function renderPortfolioChart() {
  const canvas = $("portfolio-chart");
  const size = 200;
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  const width = size;
  const height = size;
  const centerX = width / 2;
  const centerY = height / 2;
  const radius = Math.min(width, height) / 2 - 10;

  // Clear canvas
  ctx.clearRect(0, 0, width, height);

  const portfolio = mockData.portfolio;
  const colors = ["#10B981", "#3B82F6", "#8B5CF6"];
  let currentAngle = -Math.PI / 2;

  portfolio.forEach((item, index) => {
    const sliceAngle = (item.percentage / 100) * 2 * Math.PI;
    
    // Draw slice
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, currentAngle, currentAngle + sliceAngle);
    ctx.closePath();
    ctx.fillStyle = colors[index % colors.length];
    ctx.fill();
    ctx.strokeStyle = "#FFFFFF";
    ctx.lineWidth = 2;
    ctx.stroke();

    currentAngle += sliceAngle;
  });
}

function renderPortfolioList() {
  const container = $("portfolio-list");
  container.innerHTML = "";
  
  mockData.portfolio.forEach(item => {
    const listItem = document.createElement("div");
    listItem.className = "portfolio-item";
    listItem.innerHTML = `
      <div class="portfolio-item-name">${item.name}</div>
      <div class="portfolio-item-value">${fmtCurrency(item.value)}</div>
    `;
    container.appendChild(listItem);
  });

  const total = mockData.portfolio.reduce((sum, item) => sum + item.value, 0);
  $("portfolio-total").textContent = fmtCurrency(total);
}

// Investment comparison functions
function buildRequest() {
  const tickers = parseTickers($("tickers").value);
  const years = parseInt($("years").value, 10);
  const riskPref = $("risk_preference").value;
  const includeSavings = $("include_savings").checked;
  return {
    tickers,
    years,
    risk_preference: riskPref === "" ? null : riskPref,
    include_savings: includeSavings,
  };
}

async function postJson(url, payload) {
  const token = localStorage.getItem('access_token');
  const headers = { "Content-Type": "application/json" };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(url, {
    method: "POST",
    headers: headers,
    body: JSON.stringify(payload),
  });
  const text = await res.text();
  let data;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!res.ok) {
    let detail = "Unknown error";
    
    if (data && typeof data === "object") {
      // Handle error responses with detail field
      if (data.detail) {
        if (typeof data.detail === "string") {
          detail = data.detail;
        } else if (data.detail.error) {
          // Handle guardrails error format
          detail = data.detail.error;
          if (data.detail.errors && Array.isArray(data.detail.errors)) {
            detail += ": " + data.detail.errors.join("; ");
          }
        } else {
          detail = JSON.stringify(data.detail);
        }
      } else if (data.message) {
        detail = data.message;
      } else {
        detail = JSON.stringify(data);
      }
    } else if (typeof data === "string") {
      detail = data;
    }
    
    throw new Error(detail || `Request failed (${res.status})`);
  }

  return data;
}

function renderHighlights(comparison) {
  const root = $("highlights");
  root.innerHTML = "";

  const items = [
    ["Best return", comparison.best_return],
    ["Lowest risk", comparison.lowest_risk],
    ["Best for preference", comparison.best_for_preference],
  ];

  for (const [label, opt] of items) {
    const card = document.createElement("div");
    card.className = "mini-card";
    card.innerHTML = `
      <div class="mini-title">${label}</div>
      <div class="mini-main">${opt ? opt.name : "—"}</div>
      <div class="mini-sub">Return: ${opt ? fmtPct(opt.expected_return) : "—"} · Vol: ${opt ? fmtNum(opt.volatility) : "—"} · Risk: ${opt ? opt.risk_level : "—"}</div>
    `;
    root.appendChild(card);
  }
}

function renderTable(options) {
  const tbody = $("options-table").querySelector("tbody");
  tbody.innerHTML = "";
  for (const opt of options || []) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${opt.name}</td>
      <td>${opt.type}</td>
      <td>${fmtPct(opt.expected_return)}</td>
      <td>${fmtNum(opt.volatility)}</td>
      <td>${opt.risk_level}</td>
      <td>${opt.data_source}</td>
    `;
    tbody.appendChild(tr);
  }
}

async function handleCompare() {
  setError(null);
  $("explanation").hidden = true;

  const payload = buildRequest();
  if (!payload.tickers.length) {
    setError("Please enter at least one ticker (e.g., SPY, QQQ).");
    return;
  }

  const comparison = await postJson("/api/investments/compare", payload);

  // Save latest comparison for explain
  window.__lastPayload = payload;
  window.__lastComparison = comparison;

  renderHighlights(comparison);
  renderTable(comparison.all_options);
  $("note").textContent = comparison.note || "";
  $("results").hidden = false;
  
  // Scroll to results
  $("results").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function handleExplain() {
  setError(null);
  const payload = buildRequest();
  if (!payload.tickers.length) {
    setError("Please enter at least one ticker before asking for an explanation.");
    return;
  }

  const data = await postJson("/api/investments/explain", payload);
  $("explanation-text").innerHTML = marked.parse(data.explanation || "");
  $("disclaimer").textContent = data.disclaimer || "";
  $("explanation").hidden = false;
  
  // Scroll to explanation
  $("explanation").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function setLoading(isLoading) {
  $("btn-compare").disabled = isLoading;
  $("btn-explain").disabled = isLoading;
  $("btn-compare").textContent = isLoading ? "Working…" : "Compare";
}

// ============ BUDGET CRUD (links API /api/budgets) ============

const uiUserId = 1; // TODO: replace with authenticated user id once auth is wired

function primeBudgetFormDefaults() {
  const start = $("budget_start");
  if (start && !start.value) {
    start.valueAsDate = new Date();
  }
}

function setBudgetCrudError(msg) {
  const el = $("budget-crud-error");
  if (!el) return;
  if (!msg) {
    el.hidden = true;
    el.textContent = "";
    return;
  }
  el.hidden = false;
  el.textContent = msg;
}

function computeEndDate(period, startDateStr) {
  const d = startDateStr ? new Date(startDateStr) : new Date();
  if (Number.isNaN(d.getTime())) return null;
  const copy = new Date(d.getTime());
  switch (period) {
    case "weekly":
      copy.setDate(copy.getDate() + 7);
      break;
    case "biweekly":
      copy.setDate(copy.getDate() + 14);
      break;
    case "monthly":
      copy.setMonth(copy.getMonth() + 1);
      break;
    case "quarterly":
      copy.setMonth(copy.getMonth() + 3);
      break;
    case "annual":
      copy.setFullYear(copy.getFullYear() + 1);
      break;
    default:
      copy.setMonth(copy.getMonth() + 1);
  }
  return copy.toISOString();
}

async function fetchBudgets() {
  const token = localStorage.getItem('access_token');
  const headers = {};
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(`/api/budgets/user/${uiUserId}`, {
    headers: headers
  });
  if (!res.ok) {
    throw new Error(`Failed to load budgets (${res.status})`);
  }
  return res.json();
}

function renderBudgets(budgets) {
  const tbody = $("budget-table")?.querySelector("tbody");
  const empty = $("budget-empty-state");
  if (!tbody) return;
  tbody.innerHTML = "";

  if (!budgets || budgets.length === 0) {
    if (empty) empty.hidden = false;
    return;
  }
  if (empty) empty.hidden = true;

  budgets.forEach((b) => {
    const tr = document.createElement("tr");
    const remaining = Math.max((b.allocated_amount || 0) - (b.spent_amount || 0), 0);
    const badgeClass = b.status === "active" ? "success" : b.status === "warning" ? "warning" : b.status === "exceeded" ? "danger" : "neutral";
    tr.innerHTML = `
      <td>${escapeHtml(b.category)}</td>
      <td>${fmtCurrency(b.allocated_amount || 0)}</td>
      <td>${fmtCurrency(b.spent_amount || 0)}</td>
      <td>${fmtCurrency(remaining)}</td>
      <td><span class="badge ${badgeClass}">${escapeHtml(b.status || "—")}</span></td>
    `;
    tbody.appendChild(tr);
  });
}

async function refreshBudgets() {
  try {
    setBudgetCrudError(null);
    const budgets = await fetchBudgets();
    renderBudgets(budgets);
  } catch (err) {
    setBudgetCrudError(err.message || String(err));
  }
}

async function handleCreateBudget(evt) {
  evt.preventDefault();
  setBudgetCrudError(null);

  const category = $("budget_category")?.value.trim();
  const allocated = parseFloat($("budget_amount")?.value);
  const period = $("budget_period")?.value;
  const startDateStr = $("budget_start")?.value;
  const endIso = computeEndDate(period, startDateStr);

  if (!category) return setBudgetCrudError("Category is required.");
  if (!Number.isFinite(allocated) || allocated <= 0) return setBudgetCrudError("Allocated amount must be greater than 0.");
  if (!endIso) return setBudgetCrudError("Please choose a valid start date.");

  const payload = {
    user_id: uiUserId,
    category,
    allocated_amount: allocated,
    spent_amount: 0,
    period,
    start_date: startDateStr ? new Date(startDateStr).toISOString() : new Date().toISOString(),
    end_date: endIso,
    currency: "EUR",
    status: "active",
    is_flexible: false,
    rollover_unused: false,
  };

  try {
    await postJson("/api/budgets/", payload);
    await refreshBudgets();
    const form = document.getElementById("budget-crud-form");
    if (form) form.reset();
    primeBudgetFormDefaults();
  } catch (err) {
    setBudgetCrudError(err.message || String(err));
  }
}

// ============ BUDGET FUNCTIONALITY ============

// Fixed expense inputs are used now (rent, groceries, transport, entertainment)
// City coefficients are used to adjust recommendations by locality
const cityCoefficients = {
  // Coefficients approximate relative cost-of-living vs German average
  Berlin: 1.12,
  Munich: 1.35,
  Hamburg: 1.20,
  Cologne: 1.12,
  Frankfurt: 1.25,
  Stuttgart: 1.20,
  Dusseldorf: 1.18,
  Leipzig: 0.92,
  Dresden: 0.90,
  Nuremberg: 1.00,
};

function buildBudgetRequest() {
  const income = parseFloat($("monthly_income").value);
  const goal = parseFloat($("saving_goal").value);
  const risk = $("risk_preference_budget").value;
  const city = $("city").value;

  const rent = parseFloat($("expense_rent").value) || 0;
  const groceries = parseFloat($("expense_groceries").value) || 0;
  const transport = parseFloat($("expense_transport").value) || 0;
  const entertainment = parseFloat($("expense_entertainment").value) || 0;

  const expenses = [];
  if (rent > 0) expenses.push({ name: "Rent", amount: rent });
  if (groceries > 0) expenses.push({ name: "Groceries", amount: groceries });
  if (transport > 0) expenses.push({ name: "Transport", amount: transport });
  if (entertainment > 0) expenses.push({ name: "Entertainment", amount: entertainment });

  const coefficient = city && cityCoefficients[city] ? cityCoefficients[city] : 1.0;

  return {
    monthly_income: income,
    expenses,
    saving_goal: Number.isFinite(goal) ? goal : null,
    current_savings: 0,
    risk_preference: risk || null,
    city: city || null,
    city_coefficient: coefficient,
  };
}

function setBudgetError(msg) {
  const el = $("budget-error");
  if (!msg) {
    el.hidden = true;
    el.textContent = "";
    return;
  }
  el.hidden = false;
  el.textContent = msg;
}

function clearBudgetFieldErrors() {
  const incomeInput = $("monthly_income");
  const goalInput = $("saving_goal");
  if (incomeInput) incomeInput.classList.remove("input-error");
  if (goalInput) goalInput.classList.remove("input-error");
}

function markBudgetFieldErrors(missingFields) {
  if (missingFields.includes("income")) {
    const incomeInput = $("monthly_income");
    if (incomeInput) incomeInput.classList.add("input-error");
  }
  if (missingFields.includes("goal")) {
    const goalInput = $("saving_goal");
    if (goalInput) goalInput.classList.add("input-error");
  }
}

function validateBudgetRequiredFields() {
  const income = parseFloat($("monthly_income")?.value);
  const goal = parseFloat($("saving_goal")?.value);
  const missingFields = [];

  if (!Number.isFinite(income) || income <= 0) {
    missingFields.push("income");
  }
  if (!Number.isFinite(goal) || goal <= 0) {
    missingFields.push("goal");
  }

  return missingFields;
}

function renderBudgetResults(analysis) {
  // Update summary stats
  $("budget-income").textContent = fmtCurrency(analysis.monthly_income);
  $("budget-expenses").textContent = fmtCurrency(analysis.total_expenses);
  $("budget-available").textContent = fmtCurrency(analysis.available_for_savings);
  $("budget-savings-rate").textContent = fmtPct(analysis.savings_rate / 100);
  
  // Render insights (Key Insights + Investment Overview)
  const rawInsights = (analysis.insights || []);
  const { keyInsights, observations, investmentInsights } = splitBudgetInsights(rawInsights);

  const orderedKeyInsights = sortInsightsByPrefix(keyInsights, [
    "context",
    "explanation",
    "savings interpretation",
    "trade-offs",
  ]);

  // Render all key insights (no toggle)
  renderInsights(orderedKeyInsights, orderedKeyInsights.length);

  // Render investment overview (if present)
  renderInvestmentOverview(investmentInsights);

  // Render observations (if present)
  renderBudgetObservations(observations);
  
  // Render expense categories
  const categoriesContainer = $("budget-categories-list");
  categoriesContainer.innerHTML = "";
  (analysis.categories || []).forEach(cat => {
    const item = document.createElement("div");
    item.className = "budget-category-item";
    item.innerHTML = `
      <div class="category-name">${cat.name}</div>
      <div class="category-amount">${fmtCurrency(cat.amount)}</div>
      <div class="category-pct">${cat.percentage.toFixed(1)}% of income</div>
    `;
    categoriesContainer.appendChild(item);
  });
  
  // Show results container first
  $("budget-results").hidden = false;
  
  // Render chart after DOM has updated
  requestAnimationFrame(() => {
    renderBudgetChart(analysis.categories);
    $("budget-results").scrollIntoView({ behavior: "smooth", block: "nearest" });
  });
}

function sortInsightsByPrefix(items, orderedPrefixes) {
  const order = new Map((orderedPrefixes || []).map((k, i) => [String(k).toLowerCase(), i]));
  return (items || [])
    .map((text, idx) => {
      const raw = String(text || "");
      const colon = raw.indexOf(":");
      const prefix = (colon !== -1 ? raw.slice(0, colon) : "").trim().toLowerCase();
      const rank = order.has(prefix) ? order.get(prefix) : Number.POSITIVE_INFINITY;
      return { text: raw, idx, rank };
    })
    .sort((a, b) => (a.rank - b.rank) || (a.idx - b.idx))
    .map((x) => x.text);
}

function splitBudgetInsights(rawInsights) {
  const keyInsights = [];
  const observations = [];
  const investmentInsights = [];
  let inInvestment = false;

  for (const raw of rawInsights || []) {
    const text = String(raw || "").trim();
    if (!text) continue;

    const lower = text.toLowerCase();
    if (/^investment\s+overview\b/i.test(text)) {
      inInvestment = true;
      continue;
    }

    if (inInvestment || /^[-*]\s+/.test(text)) {
      investmentInsights.push(text);
    } else if (/^observation\s*:/i.test(text)) {
      observations.push(text);
    } else {
      keyInsights.push(text);
    }
  }

  return { keyInsights, observations, investmentInsights };
}

function renderBudgetObservations(items) {
  const container = $("budget-observations");
  const list = $("budget-observations-list");
  if (!container || !list) return;

  list.innerHTML = "";

  if (!items || items.length === 0) {
    container.hidden = true;
    return;
  }

  container.hidden = false;
  const titleCounts = Object.create(null);

  items.forEach((insight) => {
    const li = document.createElement("li");

    let title = "", body = "";
    const idx = insight.indexOf(":");
    if (idx !== -1) {
      title = insight.slice(0, idx).trim();
      body = insight.slice(idx + 1).trim();
    } else {
      title = "Observation";
      body = String(insight || "").trim();
    }

    const displayTitle = rotateInsightTitle(title, titleCounts);
    const strong = document.createElement("strong");
    strong.textContent = displayTitle + ":";
    li.appendChild(strong);

    if (body) {
      const span = document.createElement("span");
      span.textContent = " " + body;
      li.appendChild(span);
    }

    list.appendChild(li);
  });
}

function renderInvestmentOverview(items) {
  const container = $("budget-investment-overview");
  const list = $("budget-investment-list");
  if (!container || !list) return;

  list.innerHTML = "";

  if (!items || items.length === 0) {
    container.hidden = true;
    return;
  }

  container.hidden = false;

  items.forEach((raw) => {
    const text = String(raw || "").trim();
    if (!text) return;
    const li = document.createElement("li");

    // Bullet items: "- Name — Risk level: ..."
    const cleaned = text.replace(/^[-*]\s+/, "");
    const dashIdx = cleaned.indexOf("—");
    if (dashIdx !== -1) {
      const name = cleaned.slice(0, dashIdx).trim();
      const rest = cleaned.slice(dashIdx + 1).trim();
      const strong = document.createElement("strong");
      strong.textContent = name + ":";
      li.appendChild(strong);
      if (rest) {
        const span = document.createElement("span");
        span.textContent = " " + rest;
        li.appendChild(span);
      }
    } else {
      li.textContent = cleaned;
    }

    list.appendChild(li);
  });
}

function renderInsights(insights, count) {
  const insightsList = $("budget-insights-list");
  insightsList.innerHTML = "";

  const titleCounts = Object.create(null);
  
  insights.slice(0, count).forEach((insight) => {
    const li = document.createElement("li");

    // Split into title and body using first ':' if present
    let title = "", body = "";
    const idx = insight.indexOf(":");
    if (idx !== -1) {
      title = insight.slice(0, idx).trim();
      body = insight.slice(idx + 1).trim();
    } else {
      const parts = insight.split(/\s+/);
      title = parts.slice(0, 6).join(" ");
      body = parts.slice(6).join(" ");
    }

    const displayTitle = rotateInsightTitle(title, titleCounts);

    const strong = document.createElement("strong");
    strong.textContent = displayTitle + (displayTitle.endsWith(":") ? "" : ":");
    li.appendChild(strong);

    if (body) {
      const span = document.createElement("span");
      // Do not truncate; let CSS wrap text naturally.
      span.textContent = " " + body;
      li.appendChild(span);
    }

    insightsList.appendChild(li);
  });
}

function rotateInsightTitle(title, titleCounts) {
  const raw = String(title || "").trim();
  if (!raw) return raw;
  const key = raw.toLowerCase();

  const aliases = {
    "observation": ["Observation", "Finding", "Note", "Key Point"],
    "context": ["Context", "Background", "Situation", "Perspective"],
    "explanation": ["Explanation", "Detail", "Rationale", "Why it matters"],
    "savings interpretation": ["Savings Interpretation", "Savings Takeaway", "Savings Insight", "Savings Meaning"],
    "trade-offs": ["Trade-offs", "Considerations", "Pros & Cons", "Balance"],
  };

  if (!aliases[key]) return raw;

  const idx = titleCounts[key] || 0;
  titleCounts[key] = idx + 1;
  return aliases[key][idx % aliases[key].length];
}



function renderBudgetChart(categories) {
  const canvas = $("budget-chart");
  const container = canvas.parentElement;
  const width = container.clientWidth;
  const height = 250;
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  const padding = 50;
  const chartWidth = width - padding * 2;
  const chartHeight = height - padding * 2;

  // Clear canvas
  ctx.clearRect(0, 0, width, height);

  if (!categories || categories.length === 0) return;

  const colors = ["#10B981", "#3B82F6", "#8B5CF6", "#F59E0B", "#EF4444", "#EC4899"];
  const maxValue = Math.max(...categories.map(c => c.amount));
  const barWidth = chartWidth / categories.length;
  const spacing = barWidth * 0.15;

  // Draw bars
  categories.forEach((category, index) => {
    const barHeight = (category.amount / maxValue) * chartHeight;
    const x = padding + index * barWidth + spacing / 2;
    const y = height - padding - barHeight;

    // Draw bar
    ctx.fillStyle = colors[index % colors.length];
    ctx.fillRect(x, y, barWidth - spacing, barHeight);

    // Draw value label
    ctx.fillStyle = "#111827";
    ctx.font = "bold 12px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(fmtCurrency(category.amount), x + (barWidth - spacing) / 2, y - 5);

    // Draw category label
    ctx.fillStyle = "#6B7280";
    ctx.font = "10px sans-serif";
    ctx.fillText(category.name, x + (barWidth - spacing) / 2, height - padding + 15);
  });

  // Draw axes
  ctx.strokeStyle = "#E5E7EB";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(padding, height - padding);
  ctx.lineTo(width - padding, height - padding);
  ctx.stroke();
}

async function handleAnalyzeBudget() {
  clearBudgetFieldErrors();
  setBudgetError(null);
  $("budget-recommendation").hidden = true;
  
  const missingFields = validateBudgetRequiredFields();
  if (missingFields.length > 0) {
    markBudgetFieldErrors(missingFields);
    setBudgetError("Monthly Income and Monthly Saving Goal fields cannot be empty and must be greater than 0.");
    return;
  }
  
  const payload = buildBudgetRequest();
  
  if (payload.expenses.length === 0) {
    setBudgetError("Please provide at least one expense amount (rent, groceries, transport, entertainment).");
    return;
  }
  
  try {
    const analysis = await postJson("/api/budget/analyze", payload);
    renderBudgetResults(analysis);
  } catch (err) {
    setBudgetError(err.message || String(err));
  }
}

async function handleAddPortfolioItem() {
  const symbol = document.getElementById("pf-symbol")?.value;
  const quantity = document.getElementById("pf-qty")?.value;
  const price = document.getElementById("pf-avg")?.value;

  if (!symbol || !quantity || !price) {
    setError("Please fill all portfolio fields.");
    return;
  }

  const token = localStorage.getItem('access_token');
  const headers = { "Content-Type": "application/json" };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch("/portfolio/holdings", {
    method: "POST",
    headers: headers,
    body: JSON.stringify({
      symbol: symbol.toUpperCase().trim(),
      quantity: Number(quantity),
      avg_cost: Number(price),
      currency: "EUR"
    })
  });


  if (!res.ok) {
    const err = await res.text();
    throw new Error(err);
  }

  const data = await res.json();
  console.log("Portfolio item added:", data);

  await loadPortfolio();

  document.getElementById("pf-symbol").value = "";
  document.getElementById("pf-qty").value = "";
  document.getElementById("pf-avg").value = "";

}

let portfolioPieChart = null;

async function loadPortfolio() {
  try {
    const token = localStorage.getItem('access_token');
    const headers = {};
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const res = await fetch("/portfolio/summary", {
    headers: headers
    });

    if (!res.ok) {
      console.error("loadPortfolio failed:", res.status);
      return;
    }

    const payload = await res.json();
    const items = payload.items;
    const totals = payload.totals ?? {};

    const list = document.getElementById("portfolio-holdings");
    const totalEl = document.getElementById("portfolio-total");
    const costEl = document.getElementById("portfolio-cost");
    const mvEl = document.getElementById("portfolio-mv");
    const plEl = document.getElementById("portfolio-pl");


    if (!list || !totalEl || !costEl || !mvEl || !plEl) {
      console.error("Missing portfolio DOM elements");
      return;
    }


    list.innerHTML = "";

    items.forEach((item) => {
      const tr = document.createElement("tr");

      const pl = Number(item.profit_loss ?? 0);
      const plPct = Number(item.profit_loss_pct ?? 0);

      tr.innerHTML = `
        <td><strong>${item.symbol}</strong></td>
        <td>${Number(item.quantity ?? 0).toFixed(4)}</td>
        <td>€${Number(item.avg_cost ?? 0).toFixed(2)}</td>
        <td>€${Number(item.last_price ?? 0).toFixed(2)}</td>
        <td>€${Number(item.cost_basis ?? 0).toFixed(2)}</td>
        <td>€${Number(item.market_value ?? 0).toFixed(2)}</td>
        <td>
          €${pl.toFixed(2)}
          <span class="${pl >= 0 ? "pl-pos" : "pl-neg"}">(${plPct.toFixed(2)}%)</span>
        </td>
      `;

      list.appendChild(tr);
    });

    // Build allocation by SYMBOL (or by ticker)
    const allocation = new Map();
    items.forEach((item) => {
      const sym = (item.symbol || "").toUpperCase();
      const mv = Number(item.market_value ?? 0);
      allocation.set(sym, (allocation.get(sym) ?? 0) + mv);
    });

    // Convert to arrays and optionally sort desc
    const entries = Array.from(allocation.entries()).sort((a, b) => b[1] - a[1]);
    const labels = entries.map(([sym]) => sym);
    const values = entries.map(([, mv]) => mv);

    const canvas = document.getElementById("portfolio-chart");
    if (!canvas) return;

    const backgroundColors = [
    "#10B981", // Green
    "#3B82F6", // Blue
    "#F59E0B", // Orange
    "#EF4444", // Red
    "#8B5CF6", // Purple
    "#EC4899", // Pink
    "#6366F1", // Indigo
    "#14B8A6", // Teal
    ];

    if (portfolioPieChart) {
      // Update existing chart
      portfolioPieChart.data.labels = labels;
      portfolioPieChart.data.datasets[0].data = values;
      portfolioPieChart.update();
    } else {
      // Create chart first time
      portfolioPieChart = new Chart(canvas, {
        type: "pie",
        data: {
          labels,
          datasets: [
            {
              data: values,
              backgroundColor: backgroundColors,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false, // important because you set a fixed height in CSS
          plugins: {
            legend: { position: "bottom" },
            tooltip: {
              callbacks: {
                label: (ctx) => {
                  const v = ctx.parsed;
                  const total = values.reduce((a, b) => a + b, 0) || 1;
                  const pct = (v / total) * 100;
                  return `${ctx.label}: €${v.toFixed(2)} (${pct.toFixed(1)}%)`;
                },
              },
            },
          },
        },
      });
    }


    document.getElementById("portfolio-total").textContent =
      `€${Number(totals.market_value ?? 0).toFixed(2)}`;

    document.getElementById("portfolio-cost").textContent =
      `€${Number(totals.cost_basis ?? 0).toFixed(2)}`;

    document.getElementById("portfolio-mv").textContent =
      `€${Number(totals.market_value ?? 0).toFixed(2)}`;

    document.getElementById("portfolio-pl").textContent =
      `€${Number(totals.profit_loss ?? 0).toFixed(2)}`;




  } catch (e) {
    console.error("loadPortfolio error:", e);
  }
}



async function handleGetRecommendation() {
  clearBudgetFieldErrors();
  setBudgetError(null);
  $("budget-recommendation").hidden = true;
  
  const missingFields = validateBudgetRequiredFields();
  if (missingFields.length > 0) {
    markBudgetFieldErrors(missingFields);
    setBudgetError("Monthly Income and Monthly Saving Goal fields cannot be empty and must be greater than 0.");
    return;
  }
  
  const payload = buildBudgetRequest();
  
  if (payload.expenses.length === 0) {
    setBudgetError("Please provide at least one expense amount (rent, groceries, transport, entertainment).");
    return;
  }
  
  try {
    const data = await postJson("/api/budget/recommend", payload);
    
    // Show results first
    renderBudgetResults(data.analysis);
    
    // Then show recommendation (rendered with simple formatting)
    window.__lastRecommendationRaw = data.recommendation || "";
    $("recommendation-text").innerHTML = formatRecommendation(data.recommendation || "");
    $("budget-recommendation").hidden = false;
    $("budget-recommendation").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (err) {
    setBudgetError(err.message || String(err));
  }
}

// Chat functionality
function addChatMessage(text, isUser = false) {
  const messagesContainer = $("chat-messages");
  const messageDiv = document.createElement("div");
  messageDiv.className = `chat-message ${isUser ? "user" : "bot"}`;
  if (isUser) {
      // User messages are usually just plain text
      messageDiv.innerHTML = `<p>${text}</p>`;
  } else {
      // Bot messages need formatting (Bold, Lists, etc.)
      messageDiv.innerHTML = marked.parse(text);
  }
  messagesContainer.appendChild(messageDiv);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

async function handleChatSend() {
  const input = $("chat-input");
  const message = input.value.trim();
  
  if (!message) return;
  
  addChatMessage(message, true);
  input.value = "";
  
  // Simple bot response (can be enhanced with actual LLM integration)
  try {
    // Show a temporary "Thinking..." bubble (optional, but looks nice)
    // addChatMessage("Thinking...", false);
    const token = localStorage.getItem('access_token');
    console.log("🔍 DEBUG: Found Token:", token);
    const headers = { "Content-Type": "application/json" };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
      console.log("🔍 DEBUG: Authorization Header:", headers["Authorization"]);
    } else {
    console.error("❌ CRITICAL: No token found in localStorage! You are not logged in.");
    addChatMessage("Error: You are not logged in.", false);
    return; // Stop here if no token
  }

    const response = await fetch("/api/chat", {
      method: "POST",
      headers: headers,
      body: JSON.stringify({
          message: message,
      })
    });

    if (!response.ok) {
        throw new Error("Backend error");
    }

    const data = await response.json();

    // 3. Show the Real AI Response
    // We check 'advice_notes', 'response', or just dump the data
    const aiText = data.response || data.advice_notes || JSON.stringify(data);
    addChatMessage(aiText, false);

  } catch (err) {
    console.error("Chat Error:", err);
    addChatMessage("Error: I cannot reach the backend. Is the Python server running?", false);
  }
}

// Event listeners
$("compare-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    setLoading(true);
    await handleCompare();
  } catch (err) {
    setError(err.message || String(err));
  } finally {
    setLoading(false);
  }
});

$("btn-explain").addEventListener("click", async () => {
  try {
    setLoading(true);
    await handleExplain();
  } catch (err) {
    setError(err.message || String(err));
  } finally {
    setLoading(false);
  }
});
$("portfolio-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    setLoading(true);
    await handleAddPortfolioItem();
  } catch (err) {
    setError(err.message || String(err));
  } finally {
    setLoading(false);
  }
});


$("budget-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await handleAnalyzeBudget();
});


$("btn-get-recommendation").addEventListener("click", async (e) => {
  e.preventDefault();
  await handleGetRecommendation();
});

const budgetCrudForm = document.getElementById("budget-crud-form");
if (budgetCrudForm) {
  budgetCrudForm.addEventListener("submit", handleCreateBudget);
}

const refreshBudgetsBtn = document.getElementById("btn-refresh-budgets");
if (refreshBudgetsBtn) {
  refreshBudgetsBtn.addEventListener("click", () => refreshBudgets());
}

$("chat-send").addEventListener("click", handleChatSend);

$("chat-input").addEventListener("keypress", (e) => {
  if (e.key === "Enter") {
    handleChatSend();
  }
});

// =============================================================================
// FINANCIAL SUMMARY FUNCTIONS
// =============================================================================

async function loadFinancialSummary(period = null) {
  const userId = localStorage.getItem('user_id');
  const token = localStorage.getItem('access_token');
  
  if (!userId || !token) {
    console.error('User not authenticated');
    return;
  }

  const summaryContent = $('summary-content');
  const summaryEmpty = $('summary-empty');
  const summaryLoading = $('summary-loading');
  const summaryError = $('summary-error');

  // Show loading state
  if (summaryContent) summaryContent.hidden = true;
  if (summaryEmpty) summaryEmpty.hidden = true;
  if (summaryLoading) summaryLoading.hidden = false;
  if (summaryError) summaryError.hidden = true;

  try {
    const periodParam = period || $('summary-period-select').value;
    const url = `/api/users/${userId}/financial-summary${periodParam ? `?period=${encodeURIComponent(periodParam)}` : ''}`;
    
    const response = await fetch(url, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });

    if (summaryLoading) summaryLoading.hidden = true;

    if (response.status === 404) {
      // No summary exists for this period
      if (summaryEmpty) summaryEmpty.hidden = false;
      return;
    }

    if (!response.ok) {
      throw new Error(`Failed to load summary: ${response.statusText}`);
    }

    const data = await response.json();
    displayFinancialSummary(data);
    if (summaryContent) summaryContent.hidden = false;

  } catch (error) {
    console.error('Error loading financial summary:', error);
    if (summaryLoading) summaryLoading.hidden = true;
    if (summaryError) {
      summaryError.textContent = error.message || 'Failed to load financial summary';
      summaryError.hidden = false;
    }
  }
}

async function generateFinancialSummary(force = false) {
  const userId = localStorage.getItem('user_id');
  const token = localStorage.getItem('access_token');
  
  if (!userId || !token) {
    console.error('User not authenticated');
    return;
  }

  const summaryContent = $('summary-content');
  const summaryEmpty = $('summary-empty');
  const summaryLoading = $('summary-loading');
  const summaryError = $('summary-error');

  // Show loading state
  if (summaryContent) summaryContent.hidden = true;
  if (summaryEmpty) summaryEmpty.hidden = true;
  if (summaryLoading) summaryLoading.hidden = false;
  if (summaryError) summaryError.hidden = true;

  try {
    const period = $('summary-period-select').value;
    const url = `/api/users/${userId}/financial-summary?period=${encodeURIComponent(period)}&force=${force}`;
    
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });

    if (summaryLoading) summaryLoading.hidden = true;

    if (!response.ok) {
      throw new Error(`Failed to generate summary: ${response.statusText}`);
    }

    const data = await response.json();
    displayFinancialSummary(data);
    if (summaryContent) summaryContent.hidden = false;

  } catch (error) {
    console.error('Error generating financial summary:', error);
    if (summaryLoading) summaryLoading.hidden = true;
    if (summaryError) {
      summaryError.textContent = error.message || 'Failed to generate financial summary';
      summaryError.hidden = false;
    }
  }
}

function displayFinancialSummary(data) {
  // Update metrics
  $('summary-income').textContent = fmtCurrency(data.total_income || 0);
  $('summary-expenses').textContent = fmtCurrency(data.total_expenses || 0);
  $('summary-savings').textContent = fmtCurrency(data.total_savings || 0);
  $('summary-savings-rate').textContent = `${(data.savings_rate_percentage || 0).toFixed(1)}%`;
  
  if (data.net_worth) {
    $('summary-net-worth').textContent = `Net Worth: ${fmtCurrency(data.net_worth)}`;
  }

  // Update trends
  updateTrend('summary-income-trend', data.income_trend, data.income_trend_explanation);
  updateTrend('summary-expense-trend', data.expense_trend, data.expense_trend_explanation);
  updateTrend('summary-savings-trend', data.savings_trend, data.savings_trend_explanation);

  // Update insights
  updateInsightList('summary-insights', data.key_insights || []);
  updateInsightList('summary-achievements', data.achievements || []);
  updateInsightList('summary-improvements', data.improvements || []);
  updateInsightList('summary-recommendations', data.recommendations || []);
}

function updateTrend(elementId, trend, explanation) {
  const el = $(elementId);
  if (!el) return;

  el.textContent = '';
  el.className = 'metric-trend';

  if (trend && trend !== 'stable') {
    const icon = trend === 'increasing' ? '↑' : '↓';
    el.textContent = `${icon} ${trend.charAt(0).toUpperCase() + trend.slice(1)}`;
    el.className = `metric-trend ${trend}`;
    
    if (explanation) {
      el.title = explanation;
    }
  } else if (trend === 'stable') {
    el.textContent = '→ Stable';
    el.className = 'metric-trend stable';
    
    if (explanation) {
      el.title = explanation;
    }
  }
}

function updateInsightList(elementId, items) {
  const el = $(elementId);
  if (!el) return;

  el.innerHTML = '';
  
  if (!items || items.length === 0) {
    const li = document.createElement('li');
    li.textContent = 'No data available';
    li.style.color = 'var(--text-muted)';
    el.appendChild(li);
    return;
  }

  items.forEach(item => {
    const li = document.createElement('li');
    li.innerHTML = marked.parse(item);
    el.appendChild(li);
  });
}

// Financial Summary event listeners
const generateSummaryBtn = $("btn-generate-summary");
if (generateSummaryBtn) {
  generateSummaryBtn.addEventListener("click", () => generateFinancialSummary(false));
}

const refreshSummaryBtn = $("btn-refresh-summary");
if (refreshSummaryBtn) {
  refreshSummaryBtn.addEventListener("click", () => loadFinancialSummary());
}

const periodSelect = $("summary-period-select");
if (periodSelect) {
  periodSelect.addEventListener("change", () => loadFinancialSummary());
}

// Initialize dashboard on load
document.addEventListener("DOMContentLoaded", () => {
  initDashboard();
  // UI uses fixed expense inputs now
  const copyBtn = $("btn-copy-recommendation");
  if (copyBtn) copyBtn.addEventListener('click', copyRecommendation);
  refreshBudgets();

  const tickersInput = $("tickers");
  if (tickersInput) {
    updateTickersHelp();
    tickersInput.addEventListener("input", updateTickersHelp);
    tickersInput.addEventListener("focus", updateTickersHelp);
  }

  loadPortfolio();

  // Don't auto-load financial summary - let user click "Generate Summary" button
  // loadFinancialSummary();
});

