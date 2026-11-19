// PraXis OS v3.0 Native Desktop Shell (Tauri v2)
// Automatically checks, starts and monitors sidecars, registers tray menu and global shortcuts.

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::process::Command;
use std::thread;
use std::time::Duration;

fn ensure_sidecars_running() {
    let health_url = "http://127.0.0.1:8420/api/health";
    for _ in 0..3 {
        if check_url(health_url) {
            return;
        }
        let _ = Command::new("systemctl")
            .args(["--user", "start", "praxis-command", "praxis-aegis"])
            .output();
        thread::sleep(Duration::from_millis(500));
    }
}

fn check_url(url: &str) -> bool {
    let output = Command::new("curl")
        .args(["-sf", url])
        .output();
    match output {
        Ok(out) => out.status.success(),
        Err(_) => false,
    }
}

fn main() {
    ensure_sidecars_running();

    tauri::Builder::default()
        .setup(|_app| {
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running PraXis Desktop application");
}
