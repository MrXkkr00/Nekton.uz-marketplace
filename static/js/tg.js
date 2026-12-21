// Telegram Mini App glue. Does nothing in a normal browser.
(function () {
  var tg = window.Telegram && window.Telegram.WebApp;
  if (!tg || !tg.initData) {
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(function () {});
    return;
  }
  document.documentElement.classList.add("tg");
  // Follow the Telegram app's own day/night theme.
  document.documentElement.setAttribute("data-theme", tg.colorScheme === "dark" ? "dark" : "light");
  tg.onEvent("themeChanged", function () {
    document.documentElement.setAttribute("data-theme", tg.colorScheme === "dark" ? "dark" : "light");
  });
  tg.ready();
  tg.expand();

  function csrf() {
    var m = document.cookie.match(/csrftoken=([^;]+)/);
    return m ? m[1] : "";
  }

  // Sign in automatically with the Telegram user (server verifies initData signature).
  if (document.body.dataset.loggedIn !== "1" && !sessionStorage.getItem("nk-tg-auth")) {
    sessionStorage.setItem("nk-tg-auth", "1");
    var body = new URLSearchParams({ init_data: tg.initData });
    fetch("/auth/webapp/", {
      method: "POST", credentials: "same-origin", body: body,
      headers: { "X-CSRFToken": csrf() },
    }).then(function (r) { if (r.ok) location.reload(); });
  }

  // Back button everywhere except the home page.
  if (location.pathname !== "/") {
    tg.BackButton.show();
    tg.BackButton.onClick(function () {
      if (history.length > 1) history.back(); else location.href = "/";
    });
  }

  // Checkout: Telegram's main button submits the form once.
  var form = document.getElementById("checkout-form");
  if (form) {
    var label = form.querySelector("[type=submit]");
    tg.MainButton.setText(label ? label.textContent.trim() : "OK");
    tg.MainButton.show();
    tg.MainButton.onClick(function () {
      if (!form.reportValidity()) return;
      tg.MainButton.showProgress();
      tg.MainButton.disable();
      form.requestSubmit ? form.requestSubmit() : form.submit();
    });
    form.addEventListener("submit", function () { tg.MainButton.disable(); });
  }
})();
