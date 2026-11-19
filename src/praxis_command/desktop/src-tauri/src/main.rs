// PraXis OS v3.0.1 Native Desktop Shell (Tauri v2)
// Automatically checks, starts and monitors sidecars, registers system tray menu and handles lifecycle.

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::process::Command;
use std::thread;
use std::time::Duration;
use tauri::menu::{MenuBuilder, MenuItemBuilder};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::Manager;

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
        .setup(|app| {
            // Build system tray menu items
            let open_item = MenuItemBuilder::with_id("open", "Open PraXis")
                .build(app)?;
            let pair_item = MenuItemBuilder::with_id("pair", "Pair Phone")
                .build(app)?;
            let quit_item = MenuItemBuilder::with_id("quit", "Quit PraXis")
                .build(app)?;

            let tray_menu = MenuBuilder::new(app)
                .item(&open_item)
                .item(&pair_item)
                .separator()
                .item(&quit_item)
                .build()?;

            let _tray = TrayIconBuilder::new()
                .menu(&tray_menu)
                .tooltip("PraXis OS Civilization")
                .on_menu_event(|app, event| {
                    match event.id().as_ref() {
                        "open" => {
                            if let Some(window) = app.get_webview_window("main") {
                                let _ = window.show();
                                let _ = window.set_focus();
                            }
                        }
                        "pair" => {
                            if let Some(window) = app.get_webview_window("main") {
                                let _ = window.show();
                                let _ = window.set_focus();
                                let _ = window.eval("if (typeof openPairModal === 'function') openPairModal();");
                            }
                        }
                        "quit" => {
                            app.exit(0);
                        }
                        _ => {}
                    }
                })
                .on_tray_icon_event(|tray, event| {
                    if let TrayIconEvent::Click {
                        button: MouseButton::Left,
                        button_state: MouseButtonState::Up,
                        ..
                    } = event {
                        let app = tray.app_handle();
                        if let Some(window) = app.get_webview_window("main") {
                            if window.is_visible().unwrap_or(false) {
                                let _ = window.hide();
                            } else {
                                let _ = window.show();
                                let _ = window.set_focus();
                            }
                        }
                    }
                })
                .build(app)?;

            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::CloseRequested { api, .. } = event {
                // Minimize to tray on close
                let _ = window.hide();
                api.prevent_close();
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running PraXis Desktop application");
}
