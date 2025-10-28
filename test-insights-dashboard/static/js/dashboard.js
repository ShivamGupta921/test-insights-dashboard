async function fetchSummary() {
  const res = await fetch("/api/summary");
  return res.json();
}

async function fetchRuns() {
  const res = await fetch("/api/runs");
  return res.json();
}

function updateCards(summary) {
  document.getElementById("totalTests").innerText = summary.total || 0;
  document.getElementById("passedTests").innerText = summary.passed || 0;
  document.getElementById("failedTests").innerText = summary.failed || 0;
  document.getElementById("skippedTests").innerText = summary.skipped || 0;
}

function populateTable(runs) {
  const tbody = document.querySelector("#runsTable tbody");
  tbody.innerHTML = "";
  runs.forEach((r, i) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${i + 1}</td>
      <td>${r.project}</td>
      <td>${r.module || "-"}</td>
      <td>${r.date}</td>
      <td>${r.total}</td>
      <td>${r.passed}</td>
      <td>${r.failed}</td>
      <td>${r.skipped}</td>`;
    tbody.appendChild(tr);
  });
}

let pieChart, lineChart, barChart;

function drawPie(summary) {
  const ctx = document.getElementById("pieChart").getContext("2d");
  const data = {
    labels: ["Passed", "Failed", "Skipped"],
    datasets: [
      {
        data: [summary.passed, summary.failed, summary.skipped],
        backgroundColor: ["#28a745", "#dc3545", "#ffc107"],
      },
    ],
  };
  if (pieChart) pieChart.destroy();
  pieChart = new Chart(ctx, { type: "pie", data });
}

function drawLine(runs) {
  // group by date
  const grouped = {};
  runs.forEach((r) => {
    grouped[r.date] = (grouped[r.date] || 0) + (r.passed || 0);
  });
  const labels = Object.keys(grouped).sort();
  const values = labels.map((d) => grouped[d]);
  const ctx = document.getElementById("lineChart").getContext("2d");
  if (lineChart) lineChart.destroy();
  lineChart = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        { label: "Passed tests", data: values, fill: false, tension: 0.2 },
      ],
    },
  });
}

function drawBar(projects) {
  const labels = projects.map((p) => p.project);
  const values = projects.map((p) => p.passed);
  const ctx = document.getElementById("barChart").getContext("2d");
  if (barChart) barChart.destroy();
  barChart = new Chart(ctx, {
    type: "bar",
    data: { labels, datasets: [{ label: "Passed", data: values }] },
  });
}

async function refreshAll() {
  const sumRes = await fetchSummary();
  updateCards(sumRes.summary);
  drawPie(sumRes.summary);
  drawBar(sumRes.projects);
  const runsRes = await fetchRuns();
  populateTable(runsRes.runs);
  drawLine(runsRes.runs);
}

document.getElementById("uploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = document.getElementById("fileInput").files[0];
  if (!f) {
    document.getElementById("uploadMsg").innerText = "Select a JSON file first";
    return;
  }
  const form = new FormData();
  form.append("file", f);
  const res = await fetch("/upload", { method: "POST", body: form });
  const data = await res.json();
  document.getElementById("uploadMsg").innerText =
    data.message || data.error || "Uploaded";
  setTimeout(() => (document.getElementById("uploadMsg").innerText = ""), 3000);
  await refreshAll();
});

window.onload = () => {
  refreshAll().catch((err) => console.error(err));
};
