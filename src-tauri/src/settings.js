// saintmeter desktop only.
// tauri runs this before the page loads, so the web build never sees the gear.
(function () {
  "use strict";

  var T = window.__TAURI__;
  if (!(window.__TAURI_INTERNALS__ || (T && T.core))) return;

  // the page reads this to know there is no landing view in the app
  document.documentElement.setAttribute("data-desktop", "1");

  var KEY = "saintmeter.theme";

  var CSS = [
    "#app header{padding-right:34px}",
    "html.sm-light body{background:#ececec;color:#1f1f1f}",
    "#gear{position:fixed;top:11px;right:11px;z-index:20;width:26px;height:26px;padding:0;" +
      "display:none;align-items:center;justify-content:center;background:transparent;" +
      "border:1px solid transparent;border-radius:2px;color:#6f6f6f;cursor:pointer}",
    "#gear.show{display:flex}",
    "#gear:hover{color:#e9e9e9;border-color:#3a3a3a}",
    "#gear svg{width:15px;height:15px}",
    "#panel{position:fixed;top:43px;right:11px;z-index:21;width:234px;max-width:calc(100vw - 22px);" +
      "background:#191919;border:1px solid #2c2c2c;border-radius:2px;padding:14px;display:none;" +
      "flex-direction:column;gap:14px;font-size:11px;letter-spacing:.04em;color:#c4c4c4}",
    "#panel.open{display:flex}",
    ".prow{display:flex;flex-direction:column;gap:7px}",
    ".prow.hide{display:none}",
    ".plabel{font-size:9px;letter-spacing:.16em;color:#5f5f5f}",
    ".seg{display:flex;border:1px solid #3a3a3a;border-radius:2px}",
    ".seg button{flex:1;background:transparent;border:0;padding:6px 8px;font-family:inherit;" +
      "font-size:11px;letter-spacing:.06em;color:#8d8d8d;cursor:pointer}",
    ".seg button.on{color:#e9e9e9;background:#242424}",
    ".seg button:hover{color:#e9e9e9}",
    "#uninstall,#resetBtn{background:transparent;border:0;padding:0 0 2px;text-align:left;align-self:flex-start;" +
      "font-family:inherit;font-size:11px;letter-spacing:.04em;color:#c4c4c4;" +
      "border-bottom:1px solid #3a3a3a;cursor:pointer}",
    "#uninstall:hover,#resetBtn:hover{color:#e9e9e9;border-color:#6e6e6e}",
    "#resetBox{display:none;flex-direction:column;gap:10px;border-top:1px solid #242424;padding-top:12px}",
    "#resetBox.open{display:flex}",
    ".pnote{font-size:10px;color:#5f5f5f;line-height:1.5}",
    ".pstat{font-size:10px;color:#8d8d8d;line-height:1.5}",
    "#panel{max-height:calc(100vh - 54px);overflow-y:auto}",
    "@media (max-height:600px){.prow .pnote{display:none}#panel{gap:10px}.prow{gap:5px}}",
    "#confirm{display:none;flex-direction:column;gap:10px;border-top:1px solid #242424;padding-top:12px}",
    "#confirm.open{display:flex}",
    ".crow{display:flex;gap:16px}",
    ".crow button{background:transparent;border:0;padding:0 0 2px;font-family:inherit;font-size:11px;" +
      "letter-spacing:.04em;cursor:pointer;color:#c4c4c4;border-bottom:1px solid #3a3a3a}",
    ".crow button:hover{color:#e9e9e9;border-color:#6e6e6e}",
    ".crow button:disabled{color:#5f5f5f;cursor:default}",
    "#done{display:none;font-size:10px;color:#8d8d8d;line-height:1.5}",
    "#done.open{display:block}",
    "body.light{background:#ececec;color:#1f1f1f}",
    "body.light .landbrand{color:#1f1f1f}",
    "body.light .landtag{color:#6b6b6b}",
    "body.light .textbtn{color:#4a4a4a;border-color:#c4c4c4}",
    "body.light .textbtn:hover{color:#000;border-color:#8a8a8a}",
    "body.light .dl{border-color:#c4c4c4}",
    "body.light .dlmain{color:#4a4a4a}",
    "body.light .dlmain:hover{color:#000}",
    "body.light .dlmain.off{color:#9a9a9a}",
    "body.light .dlmain.off:hover{color:#9a9a9a}",
    "body.light .dlmore{border-color:#c4c4c4;color:#7a7a7a}",
    "body.light .dlmore:hover{color:#000}",
    "body.light .dlmenu{background:#ececec;border-color:#d4d4d4}",
    "body.light .dlmenu button{color:#5f5f5f}",
    "body.light .dlmenu button:hover{color:#000}",
    "body.light .brand{color:#5f5f5f}",
    "body.light #meterVer{color:#8a8a8a}",
    "body.light .file{color:#6b6b6b}",
    "body.light .tab{color:#6b6b6b}",
    "body.light .tab:hover{color:#333}",
    "body.light .tab.is-active{color:#111;border-color:#8a8a8a}",
    "body.light .verdict{color:#111}",
    "body.light .verdict.empty{color:#7a7a7a}",
    "body.light .verdict.empty:hover{color:#444}",
    "body.light #basicSub{color:#8a8a8a}",
    "body.light #empty{border-color:#d4d4d4;color:#8a8a8a}",
    "body.light #empty:hover,body.light #empty.over{border-color:#b4b4b4;color:#5f5f5f}",
    "body.light #empty .sub{color:#8a8a8a}",
    "body.light #play{border-color:#c4c4c4;color:#333}",
    "body.light #play:hover:not(:disabled){border-color:#9a9a9a;color:#000}",
    "body.light #time{color:#6b6b6b}",
    "body.light .stat .v{color:#111}",
    "body.light .stat .k{color:#7a7a7a}",
    "body.light #meta{border-color:#dcdcdc}",
    "body.light .tag{color:#7a7a7a}",
    "body.light select{background:#ececec;border-color:#c4c4c4;color:#4a4a4a}",
    "body.light select option{background:#ececec;color:#1f1f1f}",
    "body.light select:hover{border-color:#9a9a9a;color:#000}",
    "body.light .chev{color:#7a7a7a}",
    "body.light .link{color:#5f5f5f;border-color:#c4c4c4}",
    "body.light .link:hover{color:#000;border-color:#8a8a8a}",
    "body.light .stat.sm .v{color:#333}",
    "body.light .dd{color:#6b6b6b}",
    "body.light .svc .v{color:#333}",
    "body.light .svc .n{color:#7a7a7a}",
    "body.light #hint{background:#ececec;border-color:#d4d4d4;color:#5f5f5f}",
    "body.light #hint svg{color:#5f5f5f}",
    "body.light .hintoff{color:#6b6b6b;border-color:#c4c4c4}",
    "body.light .verdict.warn,body.light .stat .v.warn,body.light .stat.sm .v.warn," +
      "body.light .refStats .v.warn,body.light .dd.warn,body.light .svc .v.warn{color:#8a6a10}",
    // the chart strokes are drawn in the dark palette, so flip them for the light theme
    "body.light canvas{filter:invert(1)}",
    "body.light #gear{color:#7a7a7a}",
    "body.light #gear:hover{color:#111;border-color:#c4c4c4}",
    "body.light #panel{background:#ececec;border-color:#d4d4d4;color:#333}",
    "body.light .plabel{color:#8a8a8a}",
    "body.light .seg{border-color:#c4c4c4}",
    "body.light .seg button{color:#6b6b6b}",
    "body.light .seg button.on{color:#111;background:#dcdcdc}",
    "body.light .seg button:hover{color:#111}",
    "body.light #uninstall,body.light #resetBtn{color:#333;border-color:#c4c4c4}",
    "body.light #uninstall:hover,body.light #resetBtn:hover{color:#000;border-color:#8a8a8a}",
    "body.light #resetBox{border-color:#dcdcdc}",
    "body.light .pnote{color:#8a8a8a}",
    "body.light .pstat{color:#7a7a7a}",
    "body.light #confirm{border-color:#dcdcdc}",
    "body.light .crow button{color:#333;border-color:#c4c4c4}",
    "body.light .crow button:hover{color:#000;border-color:#8a8a8a}",
    "body.light #done{color:#5f5f5f}",
    "#updbar{position:fixed;left:0;right:0;bottom:0;z-index:30;display:none;align-items:center;" +
      "justify-content:center;gap:12px;height:26px;background:#141414;border-top:1px solid #242424;" +
      "font-size:10px;letter-spacing:.08em;color:#8d8d8d}",
    "#updbar.show{display:flex}",
    "#updbar button{background:transparent;border:0;padding:0 0 1px;font-family:inherit;font-size:10px;" +
      "letter-spacing:.08em;color:#c4c4c4;border-bottom:1px solid #3a3a3a;cursor:pointer}",
    "#updbar button:hover{color:#fff;border-color:#6e6e6e}",
    "#updlater{display:none}",
    "body.has-updbar #app{padding-bottom:48px}",
    "body.light #updbar{background:#e4e4e4;border-color:#d4d4d4;color:#6b6b6b}",
    "body.light #updbar button{color:#333;border-color:#c4c4c4}",
    "body.light #updbar button:hover{color:#000;border-color:#8a8a8a}"
  ].join("\n");

  var MARKUP =
    '<button id="gear" type="button" aria-label="settings" aria-expanded="false">' +
    '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<circle cx="8" cy="8" r="3.4" stroke-width="1.1"/>' +
    '<circle cx="8" cy="8" r="1.3" stroke-width="1.1"/>' +
    '<g stroke-width="1.9"><path d="M8 1.5v1.9M8 12.6v1.9M1.5 8h1.9M12.6 8h1.9"/>' +
    '<path d="M3.4 3.4l1.3 1.3M11.3 11.3l1.3 1.3M12.6 3.4l-1.3 1.3M4.7 11.3l-1.3 1.3"/></g>' +
    "</svg></button>" +
    '<div id="panel" role="dialog" aria-label="settings">' +
    '<div class="prow"><div class="plabel">theme</div><div class="seg">' +
    '<button type="button" id="thDark">dark</button>' +
    '<button type="button" id="thLight">light</button>' +
    '<button type="button" id="thSystem">system</button></div></div>' +
    '<div class="prow hide" id="trayRow"><div class="plabel">close to tray</div><div class="seg">' +
    '<button type="button" id="trayOff">off</button><button type="button" id="trayOn">on</button></div>' +
    '<div class="pnote">hides the window when you close it.</div></div>' +
    '<div class="prow hide" id="dockRow"><div class="plabel">stay in dock</div><div class="seg">' +
    '<button type="button" id="dockOff">off</button><button type="button" id="dockOn">on</button></div>' +
    '<div class="pnote">keeps the app running when you close the window.</div></div>' +
    '<div class="prow"><div class="plabel">silent switch hint</div><div class="seg">' +
    '<button type="button" id="shOff">off</button><button type="button" id="shOn">on</button></div></div>' +
    '<div class="prow"><div class="plabel">download updates automatically</div><div class="seg">' +
    '<button type="button" id="updDlOff">off</button><button type="button" id="updDlOn">on</button></div></div>' +
    '<div class="prow"><div class="plabel">install updates automatically</div><div class="seg">' +
    '<button type="button" id="updInOff">off</button><button type="button" id="updInOn">on</button></div></div>' +
    '<div class="prow"><div class="plabel">version</div><div class="pstat" id="updState">checking</div></div>' +
    '<div class="prow"><div class="plabel">app</div>' +
    '<button type="button" id="uninstall">uninstall saintmeter</button>' +
    '<div class="pnote">removes the app, its settings and its data.</div></div>' +
    '<div id="confirm"><div>remove saintmeter and all its data?</div><div class="crow">' +
    '<button type="button" id="yesRemove">yes, uninstall</button>' +
    '<button type="button" id="noRemove">cancel</button></div></div>' +
    '<div id="done">saintmeter is removed. closing.</div>' +
    '<div class="prow"><div class="plabel">reset</div>' +
    '<button type="button" id="resetBtn">reset settings</button>' +
    '<div class="pnote">back to dark, dock on, tray off and the hint on.</div></div>' +
    '<div id="resetBox"><div>put all settings back to their defaults?</div><div class="crow">' +
    '<button type="button" id="yesReset">yes, reset</button>' +
    '<button type="button" id="noReset">cancel</button></div></div>' +
    "</div>" +
    '<div id="updbar"><span id="updtext"></span>' +
    '<button type="button" id="updact">restart</button>' +
    '<button type="button" id="updlater">later</button></div>';

  function readTheme() {
    var v = "";
    try {
      v = localStorage.getItem(KEY) || "";
    } catch (e) {
      v = "";
    }
    if (v === "light" || v === "system") return v;
    return "dark";
  }

  function showMeter() {
    var landing = document.getElementById("landing");
    var app = document.getElementById("app");
    if (landing) landing.classList.add("hide");
    if (app) app.classList.remove("hide");
    window.dispatchEvent(new Event("resize"));
  }

  function start() {
    if (document.getElementById("gear")) return;

    var style = document.createElement("style");
    style.textContent = CSS;
    document.head.appendChild(style);

    var holder = document.createElement("div");
    holder.innerHTML = MARKUP;
    while (holder.firstChild) document.body.appendChild(holder.firstChild);

    showMeter();

    var gear = document.getElementById("gear");
    var panel = document.getElementById("panel");
    var thDark = document.getElementById("thDark");
    var thLight = document.getElementById("thLight");
    var thSystem = document.getElementById("thSystem");
    var trayRow = document.getElementById("trayRow");
    var dockRow = document.getElementById("dockRow");
    var trayOff = document.getElementById("trayOff");
    var trayOn = document.getElementById("trayOn");
    var dockOff = document.getElementById("dockOff");
    var dockOn = document.getElementById("dockOn");
    var unBtn = document.getElementById("uninstall");
    var confirmBox = document.getElementById("confirm");
    var yesBtn = document.getElementById("yesRemove");
    var noBtn = document.getElementById("noRemove");
    var doneEl = document.getElementById("done");
    var shOff = document.getElementById("shOff");
    var shOn = document.getElementById("shOn");
    var resetBtn = document.getElementById("resetBtn");
    var resetBox = document.getElementById("resetBox");
    var yesReset = document.getElementById("yesReset");
    var noReset = document.getElementById("noReset");
    var meterVer = document.getElementById("meterVer");
    var updDlOff = document.getElementById("updDlOff");
    var updDlOn = document.getElementById("updDlOn");
    var updInOff = document.getElementById("updInOff");
    var updInOn = document.getElementById("updInOn");
    var updState = document.getElementById("updState");
    var updBar = document.getElementById("updbar");
    var updText = document.getElementById("updtext");
    var updAct = document.getElementById("updact");
    var updLater = document.getElementById("updlater");

    var autoDownload = true;
    var autoInstall = false;
    var appVer = "";
    var upd = { state: "idle", version: "", update: null, ask: false };
    var updaterApi = T && T.updater ? T.updater : null;
    var processApi = T && T.process ? T.process : null;

    var mq = window.matchMedia ? window.matchMedia("(prefers-color-scheme: light)") : null;
    var currentTheme = readTheme();

    function applyTheme(name) {
      currentTheme = name;
      var resolved = name === "system" ? (mq && mq.matches ? "light" : "dark") : name;
      var light = resolved === "light";
      document.documentElement.className = light ? "sm-light" : "";
      document.body.classList.toggle("light", light);
      thDark.classList.toggle("on", name === "dark");
      thLight.classList.toggle("on", name === "light");
      thSystem.classList.toggle("on", name === "system");
      try {
        localStorage.setItem(KEY, name);
      } catch (e) {}
      window.dispatchEvent(new Event("resize"));
    }

    applyTheme(currentTheme);
    thDark.addEventListener("click", function () { applyTheme("dark"); });
    thLight.addEventListener("click", function () { applyTheme("light"); });
    thSystem.addEventListener("click", function () { applyTheme("system"); });

    // follow the system setting while it changes, not only at start
    if (mq) {
      var onSystemChange = function () {
        if (currentTheme === "system") applyTheme("system");
      };
      if (mq.addEventListener) mq.addEventListener("change", onSystemChange);
      else if (mq.addListener) mq.addListener(onSystemChange);
    }

    function setPref(key, on, btnOn, btnOff) {
      btnOn.classList.toggle("on", on);
      btnOff.classList.toggle("on", !on);
      T.core.invoke("set_pref", { key: key, value: on }).catch(function () {});
    }

    function wirePref(key, btnOn, btnOff, read) {
      btnOn.addEventListener("click", function () { setPref(key, true, btnOn, btnOff); });
      btnOff.addEventListener("click", function () { setPref(key, false, btnOn, btnOff); });
      read();
    }

    function closePanel() {
      panel.classList.remove("open");
      gear.setAttribute("aria-expanded", "false");
      confirmBox.classList.remove("open");
      resetBox.classList.remove("open");
    }

    var HINT_KEY = "saintmeter.silenthint";

    function hintOn() {
      try { return localStorage.getItem(HINT_KEY) !== "off"; } catch (e) { return true; }
    }

    function showHintPref(on) {
      shOn.classList.toggle("on", on);
      shOff.classList.toggle("on", !on);
    }

    function setHintPref(on) {
      try {
        if (on) localStorage.removeItem(HINT_KEY);
        else localStorage.setItem(HINT_KEY, "off");
      } catch (e) {}
      showHintPref(on);
    }

    showHintPref(hintOn());
    shOn.addEventListener("click", function () { setHintPref(true); });
    shOff.addEventListener("click", function () { setHintPref(false); });

    resetBtn.addEventListener("click", function () {
      resetBox.classList.add("open");
      doneEl.classList.remove("open");
    });

    noReset.addEventListener("click", function () { resetBox.classList.remove("open"); });

    yesReset.addEventListener("click", function () {
      yesReset.disabled = true;
      yesReset.textContent = "resetting";
      setHintPref(true);
      applyTheme("dark");
      autoDownload = true;
      autoInstall = false;
      showUpdPrefs();
      trayOn.classList.remove("on");
      trayOff.classList.add("on");
      dockOn.classList.add("on");
      dockOff.classList.remove("on");
      T.core.invoke("reset_prefs").then(function () {
        resetBox.classList.remove("open");
        yesReset.disabled = false;
        yesReset.textContent = "yes, reset";
      }).catch(function () {
        yesReset.disabled = false;
        yesReset.textContent = "yes, reset";
      });
    });

    // updates: check, download, install. every step can fail and the app stays open.
    function updLabel() {
      if (upd.state === "checking") return "checking";
      if (upd.state === "uptodate") return "up to date";
      if (upd.state === "available") return "update available";
      if (upd.state === "downloading") return "downloading v" + upd.version;
      if (upd.state === "ready") return "update ready";
      if (upd.state === "installing") return "installing v" + upd.version;
      if (upd.state === "failed") return "update failed";
      return "";
    }

    function renderBar() {
      var show = false, text = "", act = "", later = false;
      if (upd.state === "available") {
        show = true; text = "v" + upd.version + " available"; act = "download";
      } else if (upd.state === "downloading") {
        show = true; text = "downloading v" + upd.version;
      } else if (upd.state === "ready") {
        show = true;
        text = upd.ask ? "restart now? a track is loaded" : "v" + upd.version + " ready";
        act = "restart";
        later = upd.ask;
      } else if (upd.state === "installing") {
        show = true; text = "installing v" + upd.version;
      } else if (upd.state === "failed") {
        show = true; text = "update failed"; act = "retry";
      }
      updBar.classList.toggle("show", show);
      document.body.classList.toggle("has-updbar", show);
      updText.textContent = text;
      updAct.textContent = act;
      updAct.style.display = act ? "" : "none";
      updLater.style.display = later ? "inline" : "none";
    }

    function render() {
      renderBar();
      var line = updLabel();
      updState.textContent = (appVer ? "v" + appVer + " \u00b7 " : "") + line;
    }

    function showUpdPrefs() {
      updDlOn.classList.toggle("on", autoDownload);
      updDlOff.classList.toggle("on", !autoDownload);
      updInOn.classList.toggle("on", autoInstall);
      updInOff.classList.toggle("on", !autoInstall);
    }

    // a loaded track or a running playback blocks every automatic restart
    function busy() {
      var p = document.getElementById("play");
      return !!(p && !p.disabled);
    }

    function doCheck() {
      if (!updaterApi || !updaterApi.check) {
        upd.state = "uptodate";
        render();
        return;
      }
      upd.state = "checking";
      render();
      updaterApi.check().then(function (u) {
        if (!u) {
          upd.state = "uptodate";
          render();
          return;
        }
        upd.update = u;
        upd.version = u.version || "";
        if (autoDownload) doDownload();
        else {
          upd.state = "available";
          render();
        }
      }).catch(function () {
        upd.state = "failed";
        render();
      });
    }

    function doDownload() {
      if (!upd.update) {
        doCheck();
        return;
      }
      upd.state = "downloading";
      render();
      upd.update.download(function () {}).then(function () {
        upd.state = "ready";
        render();
        if (autoInstall) tryAutoInstall();
      }).catch(function () {
        upd.state = "failed";
        render();
      });
    }

    function doInstall() {
      if (!upd.update) return;
      upd.state = "installing";
      render();
      upd.update.install().then(function () {
        if (processApi && processApi.relaunch) processApi.relaunch();
      }).catch(function () {
        upd.state = "failed";
        render();
      });
    }

    function tryAutoInstall() {
      if (!autoInstall || upd.state !== "ready") return;
      if (busy()) {
        setTimeout(tryAutoInstall, 5000);
        return;
      }
      doInstall();
    }

    updAct.addEventListener("click", function () {
      if (upd.state === "available") {
        doDownload();
        return;
      }
      if (upd.state === "failed") {
        doCheck();
        return;
      }
      if (upd.state === "ready") {
        if (busy() && !upd.ask) {
          upd.ask = true;
          render();
          return;
        }
        doInstall();
      }
    });

    updLater.addEventListener("click", function () {
      upd.ask = false;
      render();
    });

    updDlOn.addEventListener("click", function () {
      autoDownload = true;
      showUpdPrefs();
      T.core.invoke("set_pref", { key: "auto_download", value: true }).catch(function () {});
      if (upd.state === "available") doDownload();
    });

    updDlOff.addEventListener("click", function () {
      autoDownload = false;
      showUpdPrefs();
      T.core.invoke("set_pref", { key: "auto_download", value: false }).catch(function () {});
    });

    updInOn.addEventListener("click", function () {
      autoInstall = true;
      showUpdPrefs();
      T.core.invoke("set_pref", { key: "auto_install", value: true }).catch(function () {});
      tryAutoInstall();
    });

    updInOff.addEventListener("click", function () {
      autoInstall = false;
      showUpdPrefs();
      T.core.invoke("set_pref", { key: "auto_install", value: false }).catch(function () {});
    });

    showUpdPrefs();
    render();

    gear.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = panel.classList.toggle("open");
      gear.setAttribute("aria-expanded", open ? "true" : "false");
      if (!open) closePanel();
    });

    panel.addEventListener("click", function (e) { e.stopPropagation(); });
    document.addEventListener("click", function () {
      if (panel.classList.contains("open")) closePanel();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closePanel();
    });

    unBtn.addEventListener("click", function () {
      confirmBox.classList.add("open");
      doneEl.classList.remove("open");
    });

    noBtn.addEventListener("click", function () { confirmBox.classList.remove("open"); });

    yesBtn.addEventListener("click", function () {
      yesBtn.disabled = true;
      yesBtn.textContent = "removing";
      T.core.invoke("uninstall").then(function () {
        confirmBox.classList.remove("open");
        unBtn.style.display = "none";
        doneEl.textContent = "saintmeter is removed. closing.";
        doneEl.classList.add("open");
        setTimeout(function () {
          T.core.invoke("quit").catch(function () {});
        }, 1600);
      }).catch(function () {
        yesBtn.disabled = false;
        yesBtn.textContent = "yes, uninstall";
        doneEl.textContent = "could not remove the app. remove it by hand.";
        doneEl.classList.add("open");
      });
    });

    T.core.invoke("app_version").then(function (v) {
      appVer = v;
      if (meterVer) meterVer.textContent = "v" + v;
      render();
    }).catch(function () {});

    T.core.invoke("get_prefs").then(function (p) {
      if (!p) return;
      trayOn.classList.toggle("on", p.close_to_tray === true);
      trayOff.classList.toggle("on", p.close_to_tray !== true);
      dockOn.classList.toggle("on", p.stay_in_dock === true);
      dockOff.classList.toggle("on", p.stay_in_dock !== true);
      autoDownload = p.auto_download !== false;
      autoInstall = p.auto_install === true;
      showUpdPrefs();
      setTimeout(doCheck, 2500);
    }).catch(function () {
      showUpdPrefs();
      setTimeout(doCheck, 2500);
    });

    wirePref("close_to_tray", trayOn, trayOff, function () {
      trayOff.classList.add("on");
    });
    wirePref("stay_in_dock", dockOn, dockOff, function () {
      dockOn.classList.add("on");
    });

    T.core.invoke("platform").then(function (os) {
      if (os === "windows") {
        trayRow.classList.remove("hide");
      } else if (os === "macos") {
        dockRow.classList.remove("hide");
      }
    }).catch(function () {});

    gear.classList.add("show");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
