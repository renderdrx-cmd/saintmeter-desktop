use std::path::PathBuf;
use std::process::Command;
use tauri::Manager;

#[tauri::command]
fn app_version(app: tauri::AppHandle) -> String {
    app.package_info().version.to_string()
}

#[tauri::command]
fn quit(app: tauri::AppHandle) {
    app.exit(0);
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

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![app_version, quit, uninstall])
        .run(tauri::generate_context!())
        .expect("error while running saintmeter");
}
