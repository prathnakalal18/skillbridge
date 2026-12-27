// SkillBridge Chart.js Visualization Helpers

window.SkillBridgeCharts = {
  colors: {
    primary: "#4f46e5",
    purple: "#7c3aed",
    success: "#16a34a",
    warning: "#d97706",
    danger: "#dc2626",
    slate: "#94a3b8",
  },

  renderDoughnut(canvasId, labels, values, colors) {
    const ctx = document.getElementById(canvasId);
    if (!ctx || typeof Chart === "undefined") return;
    new Chart(ctx, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: colors,
            borderWidth: 2,
            borderColor: "#ffffff",
            hoverOffset: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "66%",
        plugins: {
          legend: {
            position: "bottom",
            labels: {
              boxWidth: 12,
              padding: 16,
              font: { family: "Plus Jakarta Sans, sans-serif", size: 12, weight: "600" },
            },
          },
        },
      },
    });
  },

  renderTrendLine(canvasId, labels, values) {
    const ctx = document.getElementById(canvasId);
    if (!ctx || typeof Chart === "undefined") return;
    new Chart(ctx, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Compatibility Score (%)",
            data: values,
            borderColor: "#4f46e5",
            backgroundColor: "rgba(79, 70, 229, 0.1)",
            fill: true,
            tension: 0.36,
            borderWidth: 3,
            pointBackgroundColor: "#ffffff",
            pointBorderColor: "#4f46e5",
            pointBorderWidth: 2.5,
            pointRadius: 5,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            beginAtZero: true,
            max: 100,
            grid: { color: "#f1f5f9" },
            ticks: { callback: (v) => v + "%" },
          },
          x: {
            grid: { display: false },
          },
        },
        plugins: {
          legend: { display: false },
        },
      },
    });
  },

  renderStackedBar(canvasId, labels, matched, partial, missing) {
    const ctx = document.getElementById(canvasId);
    if (!ctx || typeof Chart === "undefined") return;
    new Chart(ctx, {
      type: "bar",
      data: {
        labels,
        datasets: [
          { label: "Matched", data: matched, backgroundColor: "#16a34a", borderRadius: 6 },
          { label: "Partial", data: partial, backgroundColor: "#d97706", borderRadius: 6 },
          { label: "Missing", data: missing, backgroundColor: "#dc2626", borderRadius: 6 },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { stacked: true, grid: { display: false } },
          y: { stacked: true, beginAtZero: true, ticks: { stepSize: 1 }, grid: { color: "#f1f5f9" } },
        },
        plugins: {
          legend: {
            position: "bottom",
            labels: { boxWidth: 12, padding: 14 },
          },
        },
      },
    });
  },

  renderSimpleBar(canvasId, labels, values, label = "Count") {
    const ctx = document.getElementById(canvasId);
    if (!ctx || typeof Chart === "undefined") return;
    new Chart(ctx, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label,
            data: values,
            backgroundColor: ["#4f46e5", "#7c3aed", "#6366f1", "#8b5cf6", "#3b82f6", "#06b6d4"],
            borderRadius: 8,
            maxBarThickness: 44,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { beginAtZero: true, ticks: { stepSize: 1 }, grid: { color: "#f1f5f9" } },
          x: { grid: { display: false } },
        },
        plugins: { legend: { display: false } },
      },
    });
  },
};
