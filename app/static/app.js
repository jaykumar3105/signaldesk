"use strict";

const readOnly = document.body.dataset.readOnly === "true";
const $ = (id) => document.getElementById(id);
const statusChoices = ["open", "investigating", "resolved"];

async function callApi(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const result = await response.json().catch(() => ({}));
    throw new Error(typeof result.detail === "string" ? result.detail : `Request failed (${response.status})`);
  }
  return response.status === 204 ? null : response.json();
}

function makeCell(text) {
  const cell = document.createElement("td");
  cell.textContent = String(text);
  return cell;
}

function renderFindings(findings) {
  const tbody = $("finding-rows");
  tbody.replaceChildren();
  $("results-count").textContent = `${findings.length} shown`;
  if (findings.length === 0) {
    const row = document.createElement("tr");
    const cell = makeCell("No matching findings. Try clearing the filters.");
    cell.colSpan = 6;
    row.append(cell);
    tbody.append(row);
    return;
  }
  findings.forEach((finding) => {
    const tr = document.createElement("tr");
    const title = makeCell(finding.title);
    title.className = "finding-title";
    const severity = makeCell(finding.severity);
    severity.className = `severity severity-${finding.severity}`;
    const source = makeCell(finding.source);
    const status = document.createElement("td");
    const statusSelect = document.createElement("select");
    statusSelect.className = "status-select";
    statusSelect.setAttribute("aria-label", `Status of ${finding.title}`);
    statusChoices.forEach((value) => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = value[0].toUpperCase() + value.slice(1);
      statusSelect.append(option);
    });
    statusSelect.value = finding.status;
    statusSelect.disabled = readOnly;
    statusSelect.addEventListener("change", async () => {
      try {
        await callApi(`/api/findings/${finding.id}`, {
          method: "PATCH", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status: statusSelect.value }),
        });
        await refresh();
      } catch (error) {
        $("message").textContent = error.message;
        statusSelect.value = finding.status;
      }
    });
    status.append(statusSelect);
    const created = makeCell(new Date(finding.created_at).toLocaleDateString());
    const action = document.createElement("td");
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "remove-button";
    remove.textContent = "Delete";
    remove.disabled = readOnly;
    remove.addEventListener("click", async () => {
      if (!confirm(`Delete finding #${finding.id}?`)) return;
      try {
        await callApi(`/api/findings/${finding.id}`, { method: "DELETE" });
        await refresh();
      } catch (error) { $("message").textContent = error.message; }
    });
    action.append(remove);
    tr.append(title, severity, source, status, created, action);
    tbody.append(tr);
  });
}

async function refresh() {
  $("message").textContent = "";
  const params = new URLSearchParams();
  if ($("severity-filter").value) params.set("severity", $("severity-filter").value);
  if ($("status-filter").value) params.set("status", $("status-filter").value);
  if ($("search").value.trim()) params.set("q", $("search").value.trim());
  try {
    const [findings, stats] = await Promise.all([
      callApi(`/api/findings?${params.toString()}`), callApi("/api/stats")
    ]);
    renderFindings(findings);
    ["total", "critical", "high", "resolved"].forEach((key) => {
      $(`count-${key}`).textContent = stats[key];
    });
  } catch (error) {
    $("message").textContent = `Could not load data: ${error.message}`;
  }
}

const dialog = $("new-finding-dialog");
$("open-dialog").disabled = readOnly;
$("read-only-banner").hidden = !readOnly;
$("open-dialog").addEventListener("click", () => dialog.showModal());
$("close-dialog").addEventListener("click", () => dialog.close());
$("new-finding-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("form-error").textContent = "";
  const form = event.currentTarget;
  const payload = Object.fromEntries(new FormData(form).entries());
  try {
    await callApi("/api/findings", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload)
    });
    form.reset();
    dialog.close();
    await refresh();
  } catch (error) { $("form-error").textContent = error.message; }
});
let typingDelay;
$("search").addEventListener("input", () => {
  clearTimeout(typingDelay);
  typingDelay = setTimeout(refresh, 250);
});
$("severity-filter").addEventListener("change", refresh);
$("status-filter").addEventListener("change", refresh);
refresh();
