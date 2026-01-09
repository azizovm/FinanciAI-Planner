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
}

function updateSummaryCards() {
  $("income-value").textContent = fmtCurrency(mockData.income);
  $("spending-value").textContent = fmtCurrency(mockData.spending);
  $("savings-value").textContent = fmtCurrency(mockData.savings);
  
  const savingsRate = (mockData.savings / mockData.income) * 100;
  $("savings-progress").style.width = `${savingsRate}%`;
}

function renderSpendingChart() {
  const canvas = $("spending-chart");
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
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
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
  const payload = window.__lastPayload || buildRequest();
  if (!payload.tickers.length) {
    setError("Please enter at least one ticker before asking for an explanation.");
    return;
  }

  const data = await postJson("/api/investments/explain", payload);
  $("explanation-text").textContent = data.explanation || "";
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

function renderBudgetResults(analysis) {
  // Update summary stats
  $("budget-income").textContent = fmtCurrency(analysis.monthly_income);
  $("budget-expenses").textContent = fmtCurrency(analysis.total_expenses);
  $("budget-available").textContent = fmtCurrency(analysis.available_for_savings);
  $("budget-savings-rate").textContent = fmtPct(analysis.savings_rate / 100);
  
  // Render insights (shortened, with bold titles)
  const insightsList = $("budget-insights-list");
  insightsList.innerHTML = "";
  const rawInsights = (analysis.insights || []);
  const maxInsights = 6;
  rawInsights.slice(0, maxInsights).forEach(insight => {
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

    const strong = document.createElement("strong");
    strong.textContent = title + (title.endsWith(":") ? "" : ":");
    li.appendChild(strong);

    if (body) {
      const span = document.createElement("span");
      const maxLen = 140;
      span.textContent = " " + (body.length > maxLen ? body.slice(0, maxLen - 3) + "..." : body);
      li.appendChild(span);
    }

    insightsList.appendChild(li);
  });
  if (rawInsights.length > maxInsights) {
    const more = document.createElement("li");
    more.className = "muted";
    more.textContent = `...and ${rawInsights.length - maxInsights} more insights.`;
    insightsList.appendChild(more);
  }
  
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
  
  // Render chart
  renderBudgetChart(analysis.categories);
  
  $("budget-results").hidden = false;
  $("budget-results").scrollIntoView({ behavior: "smooth", block: "nearest" });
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
  setBudgetError(null);
  $("budget-results").hidden = true;
  $("budget-recommendation").hidden = true;
  
  const payload = buildBudgetRequest();
  
  if (!payload.monthly_income || payload.monthly_income <= 0) {
    setBudgetError("Please enter a valid monthly income.");
    return;
  }
  
  if (payload.expenses.length === 0) {
    setBudgetError("Please provide at least one expense amount (rent, groceries, transport, entertainment).");
    return;
  }
  if (!payload.saving_goal || payload.saving_goal <= 0) {
    setBudgetError("Please enter a valid monthly saving goal (greater than 0).");
    return;
  }
  
  try {
    const analysis = await postJson("/api/budget/analyze", payload);
    renderBudgetResults(analysis);
  } catch (err) {
    setBudgetError(err.message || String(err));
  }
}

async function handleGetRecommendation() {
  setBudgetError(null);
  $("budget-recommendation").hidden = true;
  
  const payload = buildBudgetRequest();
  
  if (!payload.monthly_income || payload.monthly_income <= 0) {
    setBudgetError("Please enter a valid monthly income.");
    return;
  }
  
  if (payload.expenses.length === 0) {
    setBudgetError("Please provide at least one expense amount (rent, groceries, transport, entertainment).");
    return;
  }
  if (!payload.saving_goal || payload.saving_goal <= 0) {
    setBudgetError("Please enter a valid monthly saving goal (greater than 0).");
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
  messageDiv.innerHTML = `<p>${text}</p>`;
  messagesContainer.appendChild(messageDiv);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function handleChatSend() {
  const input = $("chat-input");
  const message = input.value.trim();
  
  if (!message) return;
  
  addChatMessage(message, true);
  input.value = "";
  
  // Simple bot response (can be enhanced with actual LLM integration)
  setTimeout(() => {
    const responses = [
      "I can help you analyze your investments. Try using the comparison tool below!",
      "Based on your portfolio, I'd recommend diversifying across different asset classes.",
      "Your current savings rate is good! Consider increasing your investment allocation for better long-term growth.",
      "Would you like me to explain any of the investment options in more detail?"
    ];
    const randomResponse = responses[Math.floor(Math.random() * responses.length)];
    addChatMessage(randomResponse, false);
  }, 500);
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

$("budget-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await handleAnalyzeBudget();
});


$("btn-get-recommendation").addEventListener("click", async (e) => {
  e.preventDefault();
  await handleGetRecommendation();
});

$("chat-send").addEventListener("click", handleChatSend);

$("chat-input").addEventListener("keypress", (e) => {
  if (e.key === "Enter") {
    handleChatSend();
  }
});

// Initialize dashboard on load
document.addEventListener("DOMContentLoaded", () => {
  initDashboard();
  // UI uses fixed expense inputs now
  const copyBtn = $("btn-copy-recommendation");
  if (copyBtn) copyBtn.addEventListener('click', copyRecommendation);
});

