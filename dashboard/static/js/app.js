const state = {
  currentPlan: null,
  currentExecutionId: null,
  currentPytestRunId: null,
  pytestCases: [],
  pytestFilter: "All",
  eventSource: null,
  pytestPollTimer: null,
};

const SECTION_TITLES = {
  overview: "Overview",
  runner: "Test Runner",
  "test-cases": "Test Cases",
  history: "Execution History",
  reports: "Reports",
  settings: "Settings",
};

const PROMPT_TEMPLATES = {
  duplicate: {
    url: "http://127.0.0.1:3000/register",
    prompt: "Register a user using a valid email address. Attempt registration again using the same email address. Verify that duplicate registration is prevented and an appropriate error is displayed.",
    expected: "Duplicate registration must be rejected with a meaningful validation message.",
    data: {
      name: "Test User",
      email: "testuser@example.com",
      password: "StrongPassword@123",
      confirm_password: "StrongPassword@123",
    },
  },
  empty: {
    url: "http://127.0.0.1:3000/register",
    prompt: "Submit the registration form with empty fields and verify that required validation errors are displayed.",
    expected: "Application prevents submission and shows required-field validation.",
    data: {},
  },
  invalid: {
    url: "https://www.saucedemo.com/",
    prompt: "Attempt to login using invalid credentials and verify an authentication error message is shown.",
    expected: "Login fails and displays an error message.",
    data: {
      username: "invalid_user",
      password: "wrong_password",
    },
  },
};

function showToast(message, type = "info") {
  const container = document.getElementById("toastContainer");
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4500);
}

async function fetchJson(url, options = {}) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

function switchSection(sectionKey) {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.section === sectionKey);
  });
  document.querySelectorAll(".view-section").forEach((sec) => {
    sec.classList.toggle("active", sec.id === `section-${sectionKey}`);
  });
  document.getElementById("headerTitle").textContent = SECTION_TITLES[sectionKey] || "Workspace";
  document.getElementById("sidebar").classList.remove("open");
}

async function loadInitialMetadata() {
  try {
    const [agentStatus, projectInfo] = await Promise.all([
      fetchJson("/api/agent/status"),
      fetchJson("/api/project"),
    ]);

    const plannerText = agentStatus.llm_configured
      ? `LLM (${agentStatus.model})`
      : "Rule-Based Fallback";
    document.getElementById("plannerModeLabel").textContent = plannerText;
    document.getElementById("metaPlannerMode").textContent = plannerText;
    document.getElementById("settingsPlannerPill").textContent = plannerText;

    document.getElementById("headerTarget").textContent = `Target: ${projectInfo.target_website}`;
    document.getElementById("kpiTotalCases").textContent = projectInfo.total_tests;
    document.getElementById("kpiBrowser").textContent = projectInfo.browser;
    document.getElementById("kpiBrowserMode").textContent = projectInfo.framework;

    document.getElementById("metaProjectName").textContent = projectInfo.project_name;
    document.getElementById("metaTargetUrl").textContent = projectInfo.target_website;
    document.getElementById("metaFramework").textContent = projectInfo.framework;
    document.getElementById("metaRunner").textContent = projectInfo.test_runner;
  } catch (err) {
    showToast(`Failed to load workspace metadata: ${err.message}`, "error");
  }
}

function renderPlan(plan) {
  state.currentPlan = plan;
  const badge = document.getElementById("planSourceBadge");
  badge.textContent = plan.planner_mode === "llm" ? "LLM Plan" : "Rule-Based Fallback";
  badge.className = `status-pill status-${plan.planner_mode}`;

  const noteBox = document.getElementById("plannerNoteBox");
  if (plan.planner_note) {
    noteBox.textContent = plan.planner_note;
    noteBox.classList.remove("hidden");
  } else {
    noteBox.classList.add("hidden");
  }

  const stepsHtml = plan.browser_actions
    .map((s) => `<li><code>${s.action}</code> &mdash; ${s.description}</li>`)
    .join("");

  document.getElementById("planContainer").innerHTML = `
    <div style="font-size: 13px;">
      <div><strong>Objective:</strong> ${plan.objective}</div>
      <div class="muted" style="margin-top: 4px;"><strong>Steps (${plan.browser_actions.length}):</strong></div>
      <ol class="plan-steps">${stepsHtml}</ol>
    </div>
  `;
}

async function generatePlan() {
  const websiteUrl = document.getElementById("websiteUrlInput").value.trim();
  const prompt = document.getElementById("promptInput").value.trim();
  const expectedBehavior = document.getElementById("expectedInput").value.trim();

  let testData = {};
  try {
    const raw = document.getElementById("testDataInput").value.trim();
    testData = raw ? JSON.parse(raw) : {};
  } catch (err) {
    showToast(`Invalid JSON in Test Data: ${err.message}`, "error");
    return null;
  }

  const resp = await fetchJson("/api/plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      website_url: websiteUrl,
      prompt,
      expected_behavior: expectedBehavior,
      test_data: testData,
    }),
  });
  renderPlan(resp.plan);
  return resp.plan;
}

function renderExecution(rec) {
  state.currentExecutionId = rec.execution_id;
  document.getElementById("activeExecutionId").textContent = rec.execution_id;

  const isRunning = rec.status === "Running";
  const globalPill = document.getElementById("globalStatusPill");
  globalPill.textContent = isRunning ? "Running" : rec.verdict;
  globalPill.className = `status-pill status-${isRunning ? "Running" : rec.verdict}`;

  const verdictBadge = document.getElementById("resultVerdictBadge");
  verdictBadge.textContent = rec.verdict;
  verdictBadge.className = `status-pill status-${rec.verdict}`;

  document.getElementById("resultExpected").textContent = rec.expected_result || "-";
  document.getElementById("resultActual").textContent = rec.actual_result || "-";
  document.getElementById("resultDuration").textContent = rec.duration ? `${rec.duration}s` : "Running...";

  const steps = rec.execution_steps || [];
  const completedCount = steps.filter((s) => s.status !== "Pending" && s.status !== "Running").length;
  const pct = steps.length ? Math.round((completedCount / steps.length) * 100) : 0;
  document.getElementById("runnerProgressFill").style.width = `${pct}%`;
  document.getElementById("stepProgressLabel").textContent = `${completedCount} / ${steps.length} steps`;

  const assertionsEl = document.getElementById("assertionsList");
  assertionsEl.innerHTML = (rec.assertion_results || [])
    .map(
      (a) => `
      <div class="assertion-box ${a.passed ? "pass" : "fail"}">
        <strong>${a.passed ? "PASS" : "FAIL"}:</strong> ${a.rule}
        <div class="mono" style="margin-top: 4px;">${a.evidence}</div>
      </div>
    `
    )
    .join("");

  const viewBtn = document.getElementById("viewHtmlReportBtn");
  const dlBtn = document.getElementById("downloadHtmlReportBtn");
  const repViewBtn = document.getElementById("reportsViewExecBtn");
  const repDlBtn = document.getElementById("reportsDownloadExecBtn");

  if (rec.status === "Completed") {
    const viewUrl = `/api/execution/${rec.execution_id}/report`;
    const dlUrl = `/api/execution/${rec.execution_id}/report?download=true`;
    viewBtn.href = viewUrl;
    dlBtn.href = dlUrl;
    viewBtn.classList.remove("hidden");
    dlBtn.classList.remove("hidden");

    document.getElementById("reportsSelectedExec").textContent = rec.execution_id;
    repViewBtn.href = viewUrl;
    repDlBtn.href = dlUrl;
    repViewBtn.classList.remove("disabled");
    repDlBtn.classList.remove("disabled");
  } else {
    viewBtn.classList.add("hidden");
    dlBtn.classList.add("hidden");
  }

  document.getElementById("stepsTableBody").innerHTML = steps
    .map(
      (s) => `
      <tr>
        <td>${s.step_number}</td>
        <td class="mono">${s.action}</td>
        <td>${s.description}${s.details ? `<div class="muted">${s.details}</div>` : ""}</td>
        <td><span class="status-pill status-${s.status}">${s.status}</span></td>
        <td class="mono">${s.duration ? s.duration + "s" : "-"}</td>
      </tr>
    `
    )
    .join("");

  const logsBox = document.getElementById("logsContainer");
  if (rec.logs && rec.logs.length) {
    logsBox.innerHTML = rec.logs
      .map((l) => `<div class="log-entry log-${l.level}">[${l.level}] ${l.message}</div>`)
      .join("");
    logsBox.scrollTop = logsBox.scrollHeight;
  }

  const gallery = document.getElementById("screenshotsGallery");
  if (rec.screenshots && rec.screenshots.length) {
    gallery.innerHTML = rec.screenshots
      .map(
        (img) => `
        <div class="screenshot-card">
          <a href="${img.url}" target="_blank" rel="noopener">
            <img src="${img.url}" alt="${img.filename}" />
          </a>
          <div class="caption mono">${img.label}</div>
        </div>
      `
      )
      .join("");
  } else {
    gallery.innerHTML = `<div class="empty-state">No screenshots captured yet.</div>`;
  }
}

function setExecuteUi(running) {
  document.getElementById("executeTestBtn").disabled = running;
  document.getElementById("quickRunBtn").disabled = running;
  document.getElementById("execSpinner").classList.toggle("hidden", !running);
  document.getElementById("execPlayIcon").classList.toggle("hidden", running);
  document.getElementById("execBtnText").textContent = running ? "Executing..." : "Execute Test";
}

function subscribeExecution(executionId) {
  if (state.eventSource) state.eventSource.close();
  setExecuteUi(true);
  switchSection("runner");

  const es = new EventSource(`/api/execution/${executionId}/stream`);
  state.eventSource = es;

  es.onmessage = async (event) => {
    const rec = JSON.parse(event.data);
    renderExecution(rec);
    if (rec.status !== "Running") {
      es.close();
      state.eventSource = null;
      setExecuteUi(false);
      await loadHistory();
      showToast(`Execution finished: ${rec.verdict}`, rec.verdict === "PASS" ? "success" : "error");
    }
  };

  es.onerror = () => {
    es.close();
    state.eventSource = null;
    setExecuteUi(false);
  };
}

async function handleExecuteTest() {
  try {
    const plan = await generatePlan();
    if (!plan) return;
    const resp = await fetchJson("/api/execute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        website_url: document.getElementById("websiteUrlInput").value.trim(),
        prompt: document.getElementById("promptInput").value.trim(),
        expected_behavior: document.getElementById("expectedInput").value.trim(),
        plan,
        headed: document.getElementById("headedToggle").checked,
      }),
    });
    showToast(`Started execution ${resp.execution_id}`, "info");
    subscribeExecution(resp.execution_id);
  } catch (err) {
    showToast(err.message, "error");
    setExecuteUi(false);
  }
}

async function loadHistory() {
  try {
    const data = await fetchJson("/api/history");
    const history = data.history || [];
    document.getElementById("kpiAgentRuns").textContent = history.length;

    if (history.length > 0) {
      document.getElementById("kpiLastVerdict").textContent = history[0].verdict;
      document.getElementById("kpiLastDuration").textContent = `Duration: ${history[0].duration}s`;
    }

    const mini = document.getElementById("overviewHistoryList");
    mini.innerHTML = history.length
      ? history.slice(0, 4).map(
          (h) => `
          <div class="mini-item" onclick="inspectExecution('${h.execution_id}')">
            <div>
              <div class="mono">${h.execution_id}</div>
              <div class="muted">${h.user_prompt.slice(0, 55)}...</div>
            </div>
            <span class="status-pill status-${h.verdict}">${h.verdict}</span>
          </div>
        `
        ).join("")
      : `<div class="empty-state">No executions recorded yet.</div>`;

    document.getElementById("historyTableBody").innerHTML = history.length
      ? history
          .map(
            (h) => `
            <tr>
              <td class="mono">${h.execution_id}</td>
              <td>${new Date(h.timestamp).toLocaleString()}</td>
              <td class="mono">${h.website_url}</td>
              <td>${h.user_prompt.slice(0, 65)}${h.user_prompt.length > 65 ? "..." : ""}</td>
              <td><span class="status-pill status-${h.verdict}">${h.verdict}</span></td>
              <td class="mono">${h.duration}s</td>
              <td><button class="btn btn-secondary btn-sm" onclick="inspectExecution('${h.execution_id}')">Inspect</button></td>
            </tr>
          `
          )
          .join("")
      : `<tr><td colspan="7" class="empty-cell">No execution history yet.</td></tr>`;
  } catch (err) {
    showToast(`Failed to load history: ${err.message}`, "error");
  }
}

window.inspectExecution = async (executionId) => {
  try {
    const rec = await fetchJson(`/api/execution/${executionId}`);
    if (rec.generated_plan) renderPlan(rec.generated_plan);
    renderExecution(rec);
    switchSection("runner");
  } catch (err) {
    showToast(err.message, "error");
  }
};

function renderPytestCases() {
  const filtered = state.pytestCases.filter(
    (tc) => state.pytestFilter === "All" || tc.status === state.pytestFilter
  );
  const tbody = document.getElementById("pytestCasesBody");
  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="6" class="empty-cell">No test cases match "${state.pytestFilter}".</td></tr>`;
    return;
  }
  tbody.innerHTML = filtered
    .map((tc) => {
      const detailBtn = tc.error_message
        ? `<button class="btn btn-secondary btn-sm" onclick="openModal('${tc.test_id} Traceback', '${encodeURIComponent(tc.error_message)}')">View Error</button>`
        : `<span class="muted">${tc.status === "Passed" ? "OK" : "-"}</span>`;
      return `
        <tr>
          <td><strong>${tc.test_id}</strong></td>
          <td class="mono">${tc.name}</td>
          <td>${tc.description || "-"}</td>
          <td><span class="status-pill status-${tc.status}">${tc.status}</span></td>
          <td class="mono">${tc.duration ? tc.duration.toFixed(2) + "s" : "-"}</td>
          <td>${detailBtn}</td>
        </tr>
      `;
    })
    .join("");
}

async function loadPytestCases() {
  try {
    const data = await fetchJson("/api/test-cases");
    state.pytestCases = data.test_cases.map((tc) => ({
      ...tc,
      status: "Pending",
      duration: 0,
      error_message: "",
    }));
    document.getElementById("suiteTotal").textContent = state.pytestCases.length;
    renderPytestCases();
  } catch (err) {
    showToast(`Failed to load Pytest cases: ${err.message}`, "error");
  }
}

async function runPytestSuite() {
  try {
    const resp = await fetchJson("/api/run-tests", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ headed: document.getElementById("headedToggle").checked }),
    });
    state.currentPytestRunId = resp.run_id;
    document.getElementById("runPytestSuiteBtn").disabled = true;
    document.getElementById("pytestSpinner").classList.remove("hidden");
    showToast(`Started Pytest suite (${resp.run_id})`, "info");

    if (state.pytestPollTimer) clearInterval(state.pytestPollTimer);
    state.pytestPollTimer = setInterval(async () => {
      try {
        const run = await fetchJson(`/api/test-runs/${resp.run_id}`);
        state.pytestCases = run.tests;
        document.getElementById("suiteTotal").textContent = run.counts.total;
        document.getElementById("suitePassed").textContent = run.counts.passed;
        document.getElementById("suiteFailed").textContent = run.counts.failed;
        document.getElementById("suiteSkipped").textContent = run.counts.skipped;
        document.getElementById("suiteDuration").textContent = `${run.duration}s`;
        renderPytestCases();

        if (run.status !== "Running") {
          clearInterval(state.pytestPollTimer);
          document.getElementById("runPytestSuiteBtn").disabled = false;
          document.getElementById("pytestSpinner").classList.add("hidden");
          if (run.report_available) {
            document.getElementById("reportsSelectedPytest").textContent = run.run_id;
            const vBtn = document.getElementById("reportsViewPytestBtn");
            const dBtn = document.getElementById("reportsDownloadPytestBtn");
            vBtn.href = `/api/test-runs/${run.run_id}/report`;
            dBtn.href = `/api/test-runs/${run.run_id}/report?download=true`;
            vBtn.classList.remove("disabled");
            dBtn.classList.remove("disabled");
          }
          showToast(`Pytest suite finished: ${run.counts.passed} passed, ${run.counts.failed} failed`, run.counts.failed ? "error" : "success");
        }
      } catch {
        clearInterval(state.pytestPollTimer);
        document.getElementById("runPytestSuiteBtn").disabled = false;
        document.getElementById("pytestSpinner").classList.add("hidden");
      }
    }, 1500);
  } catch (err) {
    showToast(err.message, "error");
  }
}

window.openModal = (title, encodedText) => {
  document.getElementById("modalTitle").textContent = title;
  document.getElementById("modalBody").textContent = decodeURIComponent(encodedText);
  document.getElementById("detailModal").classList.remove("hidden");
};

document.addEventListener("DOMContentLoaded", async () => {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchSection(btn.dataset.section));
  });
  document.querySelectorAll("[data-goto]").forEach((btn) => {
    btn.addEventListener("click", () => switchSection(btn.dataset.goto));
  });
  document.getElementById("mobileMenuBtn").addEventListener("click", () => {
    document.getElementById("sidebar").classList.toggle("open");
  });

  document.querySelectorAll("[data-template]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const tpl = PROMPT_TEMPLATES[btn.dataset.template];
      if (!tpl) return;
      document.getElementById("websiteUrlInput").value = tpl.url;
      document.getElementById("promptInput").value = tpl.prompt;
      document.getElementById("expectedInput").value = tpl.expected;
      document.getElementById("testDataInput").value = JSON.stringify(tpl.data, null, 2);
      showToast("Loaded prompt template", "info");
    });
  });

  document.querySelectorAll(".seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".seg-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.pytestFilter = btn.dataset.filter;
      renderPytestCases();
    });
  });

  document.getElementById("generatePlanBtn").addEventListener("click", async () => {
    try {
      await generatePlan();
      showToast("Generated structured test plan", "success");
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  document.getElementById("executeTestBtn").addEventListener("click", handleExecuteTest);
  document.getElementById("quickRunBtn").addEventListener("click", handleExecuteTest);
  document.getElementById("runPytestSuiteBtn").addEventListener("click", runPytestSuite);
  document.getElementById("refreshHistoryBtn").addEventListener("click", loadHistory);
  document.getElementById("closeModalBtn").addEventListener("click", () => {
    document.getElementById("detailModal").classList.add("hidden");
  });

  await Promise.all([loadInitialMetadata(), loadHistory(), loadPytestCases()]);
});
