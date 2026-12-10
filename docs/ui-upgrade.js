(function () {
  "use strict";
  function ready(fn) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }

  ready(function () {
    // Status bar ka rang
    try {
      var m = document.querySelector('meta[name="theme-color"]');
      if (!m) { m = document.createElement("meta"); m.name = "theme-color"; document.head.appendChild(m); }
      m.content = "#0b1120";
    } catch (e) {}

    // Halka kampan (haptic)
    function vib(p) { try { if (typeof navigator.vibrate === "function") navigator.vibrate(p); } catch (e) {} }

    document.addEventListener("click", function (e) {
      var t = e.target.closest && e.target.closest(".tabs4m .tbtn");
      if (t) vib(10);

      var o = e.target.closest && e.target.closest(".obtn");
      if (o && !o.disabled && o.parentNode) {
        var idx = Array.prototype.indexOf.call(o.parentNode.children, o);
        setTimeout(function () {
          var box = document.querySelector("#quizCard .opts") || document.querySelector(".opts");
          var b = box && box.children[idx];
          if (!b) return;
          if (b.classList.contains("correct")) vib(25);
          else if (b.classList.contains("wrong")) vib([40, 30, 40]);
        }, 90);
      }
    }, true);

    // Har question ka patla timer bar
    var pw = document.getElementById("progressWrap");
    if (pw && pw.parentNode && !document.getElementById("tbar")) {
      var bar = document.createElement("div");
      bar.id = "tbar";
      bar.style.display = "none";
      var fill = document.createElement("i");
      bar.appendChild(fill);
      pw.parentNode.insertBefore(bar, pw.nextSibling);

      setInterval(function () {
        var qt = document.getElementById("qTimer");
        var sb = document.getElementById("statusBar");
        if (!qt || !sb || sb.style.display === "none") { bar.style.display = "none"; return; }
        var s = parseInt(qt.textContent, 10);
        if (isNaN(s)) { bar.style.display = "none"; return; }
        var total = 30;
        try {
          total = parseInt(localStorage.getItem("custom_qsec"), 10) ||
                  (typeof cfg !== "undefined" && cfg.question_seconds) || 30;
        } catch (e) {}
        var pct = Math.max(0, Math.min(100, (s / total) * 100));
        bar.style.display = "block";
        fill.style.width = pct + "%";
        fill.style.background = pct > 50 ? "#22d3ee" : (pct > 25 ? "#fde047" : "#ef4444");
      }, 250);
    }
  });
})();
