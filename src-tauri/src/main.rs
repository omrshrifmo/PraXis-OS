// PraXis OS v4.1 Native Desktop Shell (Tauri v2) — Tray-Sleep Ultra-Low-RAM Edition
// Starts sidecars (praxis-command & praxis-aegis), registers tray menu, and destroys
// WebKitGTK WebView on close so idle tray RSS stays ~15-20 MB while recreating on demand.

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::process::Command;
use std::thread;
use std::time::Duration;
use tauri::menu::{MenuBuilder, MenuItemBuilder};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager, WebviewWindowBuilder};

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
    match Command::new("curl").args(["-sf", url]).output() {
        Ok(out) => out.status.success(),
        Err(_) => false,
    }
}

fn open_or_recreate_main_window(app: &AppHandle, eval_js: Option<&str>) {
    ensure_sidecars_running();
    if let Some(window) = app.get_webview_window("main") {
        let _ = window.show();
        let _ = window.set_focus();
        if let Some(js) = eval_js {
            let _ = window.eval(js);
        }
        return;
    }

    if let Some(cfg) = app.config().app.windows.first().cloned() {
        if let Ok(builder) = WebviewWindowBuilder::from_config(app, &cfg) {
            if let Ok(window) = builder.build() {
                let _ = window.show();
                let _ = window.set_focus();
                if let Some(js) = eval_js {
                    let _ = window.eval(js);
                }
            }
        }
    }
}

fn main() {
    ensure_sidecars_running();

    tauri::Builder::default()
        .setup(|app| {
            let open_item = MenuItemBuilder::with_id("open", "Open PraXis Cockpit").build(app)?;
            let pair_item = MenuItemBuilder::with_id("pair", "Pair Mobile Device").build(app)?;
            let sleep_item = MenuItemBuilder::with_id("sleep", "Tray Sleep (Free WebView RAM)").build(app)?;
            let quit_item = MenuItemBuilder::with_id("quit", "Quit PraXis OS").build(app)?;

            let tray_menu = MenuBuilder::new(app)
                .item(&open_item)
                .item(&pair_item)
                .item(&sleep_item)
                .separator()
                .item(&quit_item)
                .build()?;

            let _tray = TrayIconBuilder::new()
                .menu(&tray_menu)
                .tooltip("PraXis OS — Onyx Command Cockpit")
                .on_menu_event(|app, event| match event.id().as_ref() {
                    "open" => open_or_recreate_main_window(app, None),
                    "pair" => open_or_recreate_main_window(
                        app,
                        Some("window.dispatchEvent(new CustomEvent('praxis:pair'));"),
                    ),
                    "sleep" => {
                        if let Some(window) = app.get_webview_window("main") {
                            let _ = window.destroy();
                        }
                    }
                    "quit" => app.exit(0),
                    _ => {}
                })
                .on_tray_icon_event(|tray, event| {
                    if let TrayIconEvent::Click {
                        button: MouseButton::Left,
                        button_state: MouseButtonState::Up,
                        ..
                    } = event
                    {
                        let app = tray.app_handle();
                        if let Some(window) = app.get_webview_window("main") {
                            if window.is_visible().unwrap_or(false) {
                                let _ = window.destroy();
                            } else {
                                let _ = window.show();
                                let _ = window.set_focus();
                            }
                        } else {
                            open_or_recreate_main_window(app, None);
                        }
                    }
                })
                .build(app)?;

            Ok(())
        })
        .on_window_event(|window, event| {
            // Tray-Sleep Mode: destroy WebView on close so WebKit processes exit cleanly
            if let tauri::WindowEvent::CloseRequested { api, .. } = event {
                api.prevent_close();
                let _ = window.destroy();
            }
        })
        .build(tauri::generate_context!())
        .expect("error building PraXis OS Tauri cockpit")
        .run(|_app_handle, event| {
            // Keep Rust tray resident when all WebView windows are destroyed in Tray-Sleep mode
            if let tauri::RunEvent::ExitRequested { api, code, .. } = event {
                if code.is_none() {
                    api.prevent_exit();
                }
            }
        });
}
