/* The work page: choose a kind, and open a job full screen. Vanilla JavaScript, no network, no storage.
 * The chosen kind lives only in the address (#kind=marine), so a link carries it and nothing is kept.
 * Without JavaScript the wall still stands, with every link to the shop's own photographs.
 *
 * The viewer is the browser's own modal dialog. Escape or Close leaves it; the arrow keys step, Home and End go to
 * the ends; a finger swipes. It steps through the jobs being shown, and closing puts the keyboard back on the last. */
(function () {
  "use strict";
  var wall = document.querySelector(".work-wall");
  if (!wall) return;
  var jobs = Array.prototype.slice.call(wall.querySelectorAll(".work-job"));
  var bar = document.querySelector(".work-kinds");
  var status = document.querySelector("[data-work-status]");
  var buttons = Array.prototype.slice.call(bar.querySelectorAll("button"));

  function choose(kind, say) {
    if (!buttons.some(function (b) { return b.dataset.kind === kind; })) kind = "";
    var n = 0;
    jobs.forEach(function (j) {
      j.hidden = kind !== "" && j.dataset.kinds.split(" ").indexOf(kind) < 0;
      if (!j.hidden) n++;
    });
    wall.classList.toggle("some", kind !== "");
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.kind === kind)); });
    if (say) status.textContent = n + " of " + jobs.length + " jobs shown.";
  }
  function fromAddress() {
    var m = /^#kind=([\w-]+)$/.exec(location.hash);
    choose(m ? m[1] : "", false);
  }
  bar.hidden = false;
  bar.addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (!b) return;
    choose(b.dataset.kind, true);
    history.replaceState(null, "", b.dataset.kind ? "#kind=" + b.dataset.kind : location.pathname + location.search);
  });
  window.addEventListener("hashchange", fromAddress);
  fromAddress();

  if (typeof HTMLDialogElement === "undefined") return;
  var ARROW = '<svg class="i" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="';
  var view = document.createElement("dialog");
  view.className = "work-view";
  view.setAttribute("aria-labelledby", "work-view-title");
  view.innerHTML = '<div class="work-frame"><div class="work-bar"><p class="work-count"></p>' +
    '<button type="button" class="work-close">Close</button></div>' +
    '<div class="work-stage"><button type="button" class="work-prev" aria-label="Previous">' + ARROW + 'm15 18-6-6 6-6"/></svg></button>' +
    '<div class="work-pic"></div>' +
    '<button type="button" class="work-next" aria-label="Next">' + ARROW + 'm9 18 6-6-6-6"/></svg></button></div>' +
    '<div class="work-words" aria-live="polite" aria-atomic="true"><h2 id="work-view-title"></h2><p></p><a></a></div></div>';
  document.body.appendChild(view);
  var q = function (s) { return view.querySelector(s); };
  var stage = q(".work-stage"), pic = q(".work-pic"), prev = q(".work-prev"), next = q(".work-next");
  var slides = [], at = 0;

  /* One slide for a drawing, or one for each photograph the shop has given for the job. */
  function gather() {
    slides = [];
    jobs.forEach(function (j) {
      if (j.hidden) return;
      var t = j.querySelector("template");
      if (!t) { slides.push({ job: j, node: j.querySelector(".rig"), drawn: true }); return; }
      t.content.querySelectorAll("figure").forEach(function (f) { slides.push({ job: j, node: f }); });
    });
  }
  function show(i) {
    at = (i + slides.length) % slides.length;
    var s = slides[at], go = s.job.querySelector(".work-go"), a = q(".work-words a");
    pic.replaceChildren(document.importNode(s.node, true));
    q(".work-count").textContent = (at + 1) + " of " + slides.length + (s.drawn ? " · a drawing" : "");
    q("#work-view-title").textContent = s.job.querySelector(".work-title").textContent;
    q(".work-words p").textContent = s.job.querySelector(".work-label").textContent;
    a.href = go.href;
    a.textContent = "See it on the shop's page";
  }
  function step(d) { if (slides.length > 1) show(at + d); }

  wall.addEventListener("click", function (e) {
    var b = e.target.closest(".work-open");
    if (!b) return;
    gather();
    var job = b.closest(".work-job");
    prev.hidden = next.hidden = slides.length < 2;
    show(slides.findIndex(function (s) { return s.job === job; }));
    view.showModal();
    q(".work-close").focus();
  });
  q(".work-close").addEventListener("click", function () { view.close(); });
  prev.addEventListener("click", function () { step(-1); });
  next.addEventListener("click", function () { step(1); });
  view.addEventListener("close", function () {
    var b = slides[at].job.querySelector(".work-open");
    b.focus({ preventScroll: true });
    b.scrollIntoView({ block: "nearest" });
  });
  view.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "ArrowLeft") step(-1);
    else if (e.key === "ArrowRight") step(1);
    else if (e.key === "Home") show(0);
    else if (e.key === "End") show(slides.length - 1);
    else return;
    e.preventDefault();
  });

  /* A swipe: one finger, mostly sideways, and not while the page is zoomed in. */
  var from = null;
  stage.addEventListener("touchstart", function (e) {
    var zoomed = window.visualViewport && window.visualViewport.scale > 1.01;
    from = e.touches.length === 1 && !zoomed ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
  }, { passive: true });
  stage.addEventListener("touchend", function (e) {
    if (!from) return;
    var dx = e.changedTouches[0].clientX - from.x, dy = e.changedTouches[0].clientY - from.y;
    from = null;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.5) step(dx < 0 ? 1 : -1);
  }, { passive: true });
})();
