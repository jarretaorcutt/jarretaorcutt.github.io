/* Home page motion. The stacking section labels are plain CSS (position:
   sticky); this script only adds polish: cards reveal as you scroll, the
   lowest docked label gets a shadow, and a back-to-top button appears once
   the header is gone. Without JavaScript the page shows everything. */
(function () {
  var doc = document.documentElement;
  var still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var io = "IntersectionObserver" in window;

  /* 1. Reveal on scroll (once; scrolling back up never hides anything). */
  if (io && !still) {
    var groups = ["main .pillars", "main .feat", "main section .grid > *",
      "main .talks > *", "main .list > li"];
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("shown"); seen.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    document.querySelectorAll(groups.join(",")).forEach(function (el) {
      if (el.getBoundingClientRect().top < innerHeight) return; /* already on screen: leave it be */
      var i = Array.prototype.indexOf.call(el.parentNode.children, el);
      el.style.setProperty("--d", Math.min(i, 5) * 70 + "ms");
      el.classList.add("rv");
      seen.observe(el);
    });
  }

  /* 2. Pillars: extra items open on computers, tap-to-open on phones. */
  var narrow = window.matchMedia ? matchMedia("(max-width: 820px)") : null;
  function fold() {
    var shut = narrow && narrow.matches;
    document.querySelectorAll(".pmore").forEach(function (d) { d.open = !shut; });
  }
  if (narrow) {
    fold();
    if (narrow.addEventListener) narrow.addEventListener("change", fold);
  }

  /* 3. Shadow under the lowest docked label, and the back-to-top button. */
  var bands = Array.prototype.slice.call(document.querySelectorAll(".dock"));
  var top = document.querySelector(".totop");
  var hero = document.querySelector(".hero");
  var ticking = false;
  function update() {
    var bh = bands.length ? bands[0].offsetHeight : 0, edge = null;
    bands.forEach(function (b, i) {
      b.classList.remove("edge");
      if (b.getBoundingClientRect().top <= i * bh + 1) edge = b;
    });
    if (edge) edge.classList.add("edge");
    if (top && hero) top.classList.toggle("on", hero.getBoundingClientRect().bottom < 0);
    ticking = false;
  }
  addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  addEventListener("resize", update);
  addEventListener("hashchange", function () { requestAnimationFrame(update); });
  update();

  if (top) top.addEventListener("click", function (ev) {
    ev.preventDefault();
    scrollTo({ top: 0, behavior: still ? "auto" : "smooth" });
  });
})();
