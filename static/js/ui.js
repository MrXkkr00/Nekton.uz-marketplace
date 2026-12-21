// Storefront UI glue: add-to-cart toasts and cart counters. Works with htmx events.
(function () {
  function icon(ok) {
    return ok
      ? '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.7 2.7L16 10"/></svg>'
      : '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/></svg>';
  }

  var timer;
  function toast(text, ok, link) {
    var host = document.getElementById("toast-host");
    if (!host) return;
    var el = document.createElement("div");
    el.className = "toast" + (ok ? "" : " is-error");
    el.innerHTML = icon(ok) + "<span></span>";
    el.querySelector("span").textContent = text;
    if (link) {
      var a = document.createElement("a");
      a.className = "btn";
      a.href = "/cart/";
      a.textContent = link;
      el.appendChild(a);
    }
    host.replaceChildren(el);
    clearTimeout(timer);
    timer = setTimeout(function () { el.remove(); }, 3200);
  }
  window.nkToast = toast;

  document.addEventListener("htmx:afterRequest", function (e) {
    var form = e.detail.elt;
    if (!form || !form.matches || !form.matches("[data-add-to-cart]")) return;
    var d = document.body.dataset;
    if (e.detail.successful) toast(d.msgAdded, true, d.msgGo);
    else toast((e.detail.xhr && e.detail.xhr.responseText) || d.msgError, false);
  });

  // Keep every cart counter in step with the header badge (it reloads itself on cartChanged).
  document.addEventListener("htmx:afterSettle", function () {
    var badge = document.getElementById("cart-badge");
    if (!badge) return;
    var n = badge.textContent.trim();
    document.querySelectorAll(".js-cart-count").forEach(function (c) {
      c.textContent = n;
      c.classList.toggle("hidden", !n || n === "0");
    });
  });
})();

// Day / night switch. The choice is saved; until then the site follows the device setting.
(function () {
  var root = document.documentElement;
  var media = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : null;
  function apply(t) {
    root.setAttribute("data-theme", t);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = t === "dark" ? "#0D1712" : "#FFFFFF";
  }
  function saved() { try { return localStorage.getItem("nk-theme"); } catch (e) { return null; } }
  document.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("[data-theme-toggle]");
    if (!btn) return;
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    try { localStorage.setItem("nk-theme", next); } catch (err) {}
    apply(next);
  });
  if (media && media.addEventListener) {
    media.addEventListener("change", function (e) { if (!saved() && !root.classList.contains("tg")) apply(e.matches ? "dark" : "light"); });
  }
})();
