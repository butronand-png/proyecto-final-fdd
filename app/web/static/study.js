/* El histograma del estudio: lee el JSON de #study-data y lo dibuja con Chart.js (static/vendor, sin CDN).
   Sin JS la página se lee igual: la tabla de abajo tiene los mismos conteos y el lienzo sigue oculto. */
(function () {
  "use strict";

  var source = document.getElementById("study-data");
  var box = document.getElementById("study-chart-box");
  var canvas = document.getElementById("study-chart");
  if (!source || !box || !canvas || typeof window.Chart === "undefined") {
    return;
  }
  var data = JSON.parse(source.textContent);

  // Las fuentes, en el azul del cliente del reporte; los placebos, en un gris neutro (nunca el naranja del líder).
  // Los dos pasan 3:1 contra la tarjeta blanca y contra el fondo de la página (WCAG 1.4.11); la leyenda y la tabla
  // también dicen qué barra es cuál.
  var STYLE = {
    real: { color: "#257de0" },
    placebo: { color: "#868e99" }
  };
  var INK = "#17191e";
  var MUTED = "#5b6370";
  var LINE = "#dde1e7";
  var SURFACE = "#ffffff";

  function pct(x) {
    return Math.floor(x * 100 + 0.5 + 1e-9) + "%"; // el mismo redondeo que `pct` en Python
  }

  var datasets = data.series.map(function (s) {
    var style = STYLE[s.key] || STYLE.placebo;
    // Cada barra mide la proporción de su serie: hay más fuentes que placebos.
    return {
      label: s.legend,
      name: s.label,
      series: s,
      data: s.shares.map(function (x) { return x * 100; }),
      backgroundColor: style.color,
      borderRadius: 4,
      borderSkipped: "start", // la base de la barra queda recta y el extremo de los datos, redondeado
      maxBarThickness: 24,
      categoryPercentage: 0.8,
      barPercentage: 0.9 // aire entre las dos barras de cada intervalo
    };
  });

  Chart.defaults.font.family = window.getComputedStyle(document.body).fontFamily;
  Chart.defaults.color = MUTED;
  box.hidden = false; // antes de crear la gráfica: oculto, el lienzo mide 0

  new Chart(canvas, {
    type: "bar",
    data: { labels: data.bins.map(function (b) { return b.tick; }), datasets: datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      interaction: { mode: "index", intersect: false },
      scales: {
        x: {
          title: { display: true, text: "effect on the leader's recommendation rate (percentage points)" },
          ticks: { maxRotation: 0 }, // en un teléfono se saltan marcas en vez de inclinarlas
          grid: { display: false },
          border: { color: LINE }
        },
        y: {
          min: 0,
          ticks: { callback: function (value) { return value + "%"; } },
          title: { display: true, text: "share of effects" },
          grid: { color: LINE },
          border: { display: false }
        }
      },
      plugins: {
        legend: {
          position: "top",
          align: "start",
          labels: { color: INK, usePointStyle: true, pointStyle: "rect", boxWidth: 8, boxHeight: 8, padding: 16 }
        },
        tooltip: {
          usePointStyle: true,
          backgroundColor: SURFACE,
          titleColor: INK,
          bodyColor: INK,
          borderColor: LINE,
          borderWidth: 1,
          callbacks: {
            title: function (items) {
              return "Effect " + data.bins[items[0].dataIndex].range + " pts";
            },
            label: function (item) {
              var s = item.dataset.series;
              var i = item.dataIndex;
              return pct(s.shares[i]) + " (" + s.counts[i] + " of " + s.n + ")  " + item.dataset.name;
            }
          }
        }
      }
    }
  });
})();
