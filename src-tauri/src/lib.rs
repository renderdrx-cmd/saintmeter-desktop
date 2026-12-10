use std::path::PathBuf;
use std::process::Command;
use std::sync::Mutex;
use tauri::Manager;

#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct Prefs {
    close_to_tray: bool,
    stay_in_dock: bool,
    #[serde(default)]
    window_w: Option<f64>,
    #[serde(default)]
    window_h: Option<f64>,
    #[serde(default = "yes")]
    auto_download: bool,
    #[serde(default)]
    auto_install: bool,
}

fn yes() -> bool {
    true
}

impl Default for Prefs {
    fn default() -> Self {
        Prefs {
            close_to_tray: false,
            stay_in_dock: true,
            window_w: None,
            window_h: None,
            auto_download: true,
            auto_install: false,
        }
    }
}

struct AppState {
    prefs: Mutex<Prefs>,
}

#[tauri::command]
fn app_version(app: tauri::AppHandle) -> String {
    app.package_info().version.to_string()
}

#[tauri::command]
fn platform() -> String {
    std::env::consts::OS.to_string()
}

// for the report mail: only what a bugfix needs
fn os_version() -> String {
    #[cfg(target_os = "macos")]
    {
        let out = Command::new("sw_vers").arg("-productVersion").output();
        return out
            .ok()
            .and_then(|o| String::from_utf8(o.stdout).ok())
            .map(|s| s.trim().to_string())
            .unwrap_or_default();
    }
    #[cfg(target_os = "windows")]
    {
        use std::os::windows::process::CommandExt;
        let out = Command::new("cmd")
            .args(["/c", "ver"])
            .creation_flags(0x08000000)
            .output();
        let text = out
            .ok()
            .and_then(|o| String::from_utf8(o.stdout).ok())
            .unwrap_or_default();
        let text = text.trim();
        if let Some(i) = text.find("[Version ") {
            return text[i + 9..].trim_end_matches(']').trim().to_string();
        }
        return String::new();
    }
    #[cfg(not(any(target_os = "macos", target_os = "windows")))]
    {
        String::new()
    }
}

#[tauri::command]
fn app_env() -> serde_json::Value {
    let arch = match std::env::consts::ARCH {
        "x86_64" => "x64",
        "aarch64" => "arm64",
        other => other,
    };
    serde_json::json!({
        "os": std::env::consts::OS,
        "version": os_version(),
        "arch": arch,
    })
}

#[tauri::command]
fn quit(app: tauri::AppHandle) {
    app.exit(0);
}

// back to every default: theme is in the page, tray and dock are here
#[tauri::command]
fn reset_prefs(app: tauri::AppHandle, state: tauri::State<AppState>) {
    let prefs = Prefs::default();
    save_prefs(&app, &prefs);
    if let Ok(mut guard) = state.prefs.lock() {
        *guard = prefs;
    }

    #[cfg(target_os = "windows")]
    {
        if let Some(tray) = app.tray_by_id("main") {
            let _ = tray.set_visible(false);
        }
    }

    if let Some(w) = app.get_webview_window("main") {
        let _ = w.set_size(tauri::LogicalSize::new(1080.0, 720.0));
    }
}

fn prefs_path(app: &tauri::AppHandle) -> Option<PathBuf> {
    app.path()
        .app_config_dir()
        .ok()
        .map(|d| d.join("prefs.json"))
}

fn load_prefs(app: &tauri::AppHandle) -> Prefs {
    prefs_path(app)
        .and_then(|p| std::fs::read_to_string(p).ok())
        .and_then(|s| serde_json::from_str(&s).ok())
        .unwrap_or_default()
}

fn save_prefs(app: &tauri::AppHandle, prefs: &Prefs) {
    if let Some(path) = prefs_path(app) {
        if let Some(dir) = path.parent() {
            let _ = std::fs::create_dir_all(dir);
        }
        if let Ok(text) = serde_json::to_string_pretty(prefs) {
            let _ = std::fs::write(path, text);
        }
    }
}

#[tauri::command]
fn get_prefs(state: tauri::State<AppState>) -> Prefs {
    state
        .prefs
        .lock()
        .map(|p| p.clone())
        .unwrap_or_default()
}

#[tauri::command]
fn set_pref(app: tauri::AppHandle, state: tauri::State<AppState>, key: String, value: bool) {
    let mut prefs = state
        .prefs
        .lock()
        .map(|p| p.clone())
        .unwrap_or_default();

    match key.as_str() {
        "close_to_tray" => prefs.close_to_tray = value,
        "stay_in_dock" => prefs.stay_in_dock = value,
        "auto_download" => prefs.auto_download = value,
        "auto_install" => prefs.auto_install = value,
        _ => return,
    }

    save_prefs(&app, &prefs);
    if let Ok(mut guard) = state.prefs.lock() {
        *guard = prefs;
    }

    #[cfg(target_os = "windows")]
    {
        if key == "close_to_tray" {
            if let Some(tray) = app.tray_by_id("main") {
                let _ = tray.set_visible(value);
            }
        }
    }
}

fn data_dirs(app: &tauri::AppHandle) -> Vec<PathBuf> {
    let p = app.path();
    let mut out: Vec<PathBuf> = Vec::new();
    let candidates = [
        p.app_data_dir(),
        p.app_local_data_dir(),
        p.app_cache_dir(),
        p.app_config_dir(),
        p.app_log_dir(),
    ];
    for d in candidates {
        if let Ok(d) = d {
            if !out.contains(&d) {
                out.push(d);
            }
        }
    }
    out
}

// Start a small detached script that waits for this process to exit, then
// removes the app and every folder that holds its settings and data.
#[tauri::command]
fn uninstall(app: tauri::AppHandle) -> Result<(), String> {
    let exe = std::env::current_exe().map_err(|e| e.to_string())?;
    let dirs = data_dirs(&app);

    #[cfg(target_os = "macos")]
    {
        let mut script = String::from("sleep 2");
        // the .app bundle that holds this binary, for example /Applications/saintmeter.app
        if let Some(bundle) = exe
            .ancestors()
            .find(|p| p.extension().and_then(|e| e.to_str()) == Some("app"))
        {
            script.push_str(&format!("; rm -rf '{}'", bundle.display()));
        }
        for d in &dirs {
            script.push_str(&format!("; rm -rf '{}'", d.display()));
        }
        Command::new("/bin/sh")
            .arg("-c")
            .arg(script)
            .spawn()
            .map_err(|e| e.to_string())?;
    }

    #[cfg(target_os = "windows")]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;

        // the nsis installer writes uninstall.exe next to the app binary
        let uninstaller = exe
            .parent()
            .map(|p| p.join("uninstall.exe"))
            .filter(|p| p.exists());

        let mut script = String::from("timeout /t 2 /nobreak >nul");
        match uninstaller {
            Some(u) => script.push_str(&format!(" & \"{}\" /S", u.display())),
            None => script.push_str(&format!(" & del /f /q \"{}\"", exe.display())),
        }
        for d in &dirs {
            script.push_str(&format!(" & rmdir /s /q \"{}\"", d.display()));
        }
        Command::new("cmd")
            .arg("/C")
            .arg(&script)
            .creation_flags(CREATE_NO_WINDOW)
            .spawn()
            .map_err(|e| e.to_string())?;
    }

    #[cfg(not(any(target_os = "macos", target_os = "windows")))]
    {
        let _ = (&exe, &dirs);
        return Err("uninstall is supported on mac and windows only".into());
    }

    Ok(())
}

#[cfg(target_os = "windows")]
fn build_tray(app: &tauri::App) -> tauri::Result<()> {
    use tauri::menu::{Menu, MenuItem};
    use tauri::tray::TrayIconBuilder;

    let open = MenuItem::with_id(app, "open", "open saintmeter", true, None::<&str>)?;
    let quit = MenuItem::with_id(app, "quit", "quit saintmeter", true, None::<&str>)?;
    let menu = Menu::with_items(app, &[&open, &quit])?;

    let mut builder = TrayIconBuilder::with_id("main")
        .tooltip("saintmeter")
        .menu(&menu)
        .on_menu_event(|app, event| match event.id().as_ref() {
            "open" => {
                if let Some(w) = app.get_webview_window("main") {
                    let _ = w.show();
                    let _ = w.unminimize();
                    let _ = w.set_focus();
                }
            }
            "quit" => app.exit(0),
            _ => {}
        });

    if let Some(icon) = app.default_window_icon() {
        builder = builder.icon(icon.clone());
    }

    let tray = builder.build(app)?;
    let _ = tray.set_visible(false);
    Ok(())
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_updater::Builder::new().build())
        .plugin(tauri_plugin_process::init())
        .invoke_handler(tauri::generate_handler![
            app_version,
            platform,
            app_env,
            quit,
            get_prefs,
            set_pref,
            reset_prefs,
            uninstall
        ])
        .setup(|app| {
            // the window comes from tauri.conf.json (create: false), so the settings
            // script can run before the page loads and the web build stays clean
            let config = app.config().app.windows[0].clone();
            tauri::WebviewWindowBuilder::from_config(app.handle(), &config)?
                .initialization_script(include_str!("settings.js"))
                .build()?;

            let prefs = load_prefs(app.handle());

            // window memory: the last size, if it is sane
            if let (Some(w), Some(h)) = (prefs.window_w, prefs.window_h) {
                if w >= 720.0 && h >= 520.0 {
                    if let Some(win) = app.get_webview_window("main") {
                        let _ = win.set_size(tauri::LogicalSize::new(w, h));
                    }
                }
            }

            #[cfg(target_os = "windows")]
            {
                build_tray(app)?;
                if prefs.close_to_tray {
                    if let Some(tray) = app.tray_by_id("main") {
                        let _ = tray.set_visible(true);
                    }
                }
            }

            app.manage(AppState {
                prefs: Mutex::new(prefs),
            });
            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::CloseRequested { api, .. } = event {
                let handle = window.app_handle();
                let mut prefs = handle
                    .state::<AppState>()
                    .prefs
                    .lock()
                    .map(|p| p.clone())
                    .unwrap_or_default();

                if let (Ok(scale), Ok(size)) = (window.scale_factor(), window.inner_size()) {
                    let size = size.to_logical::<f64>(scale);
                    if size.width >= 720.0 && size.height >= 520.0 {
                        prefs.window_w = Some(size.width);
                        prefs.window_h = Some(size.height);
                        save_prefs(handle, &prefs);
                        if let Ok(mut guard) = handle.state::<AppState>().prefs.lock() {
                            *guard = prefs.clone();
                        }
                    }
                }

                #[cfg(target_os = "windows")]
                {
                    if prefs.close_to_tray {
                        api.prevent_close();
                        let _ = window.hide();
                    }
                }

                #[cfg(target_os = "macos")]
                {
                    if prefs.stay_in_dock {
                        api.prevent_close();
                        let _ = window.hide();
                    } else {
                        handle.exit(0);
                    }
                }

                #[cfg(not(any(target_os = "windows", target_os = "macos")))]
                {
                    let _ = (api, prefs);
                }
            }
        })
        .build(tauri::generate_context!())
        .expect("error while running saintmeter");

    app.run(|handle, event| {
        #[cfg(target_os = "macos")]
        {
            if let tauri::RunEvent::Reopen { .. } = event {
                if let Some(w) = handle.get_webview_window("main") {
                    let _ = w.show();
                    let _ = w.set_focus();
                }
            }
        }
        #[cfg(not(target_os = "macos"))]
        {
            let _ = (handle, event);
        }
    });
}
