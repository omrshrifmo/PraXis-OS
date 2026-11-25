// PraXis OS v5.1 Native Desktop Shell (Tauri v2) — Bundled Sidecar + Tray-Sleep + Auto-Updater
// Probes http://127.0.0.1:8420/api/health; spawns bundled `praxis-sidecar` if no daemon is running,
// destroys WebKitGTK WebView on close/sleep so idle tray RSS stays minimal, and shuts down sidecar on full quit.

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::net::{SocketAddr, TcpStream};
use std::process::Command;
use std::sync::Mutex;
use std::thread;
use std::time::Duration;
use tauri::menu::{MenuBuilder, MenuItemBuilder};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager, RunEvent, WebviewWindowBuilder, WindowEvent};
use tauri_plugin_shell::process::CommandChild;
use tauri_plugin_shell::ShellExt;

struct SidecarState(Mutex<Option<CommandChild>>);

fn backend_port_open() -> bool {
    let addr: SocketAddr = "127.0.0.1:8420".parse().unwrap();
    TcpStream::connect_timeout(&addr, Duration::from_millis(250)).is_ok()
}

fn ensure_sidecars_running(app: &AppHandle) {
    if backend_port_open() {
        return;
    }
    #[cfg(target_os = "linux")]
    {
        let _ = Command::new("systemctl")
            .args(["--user", "start", "praxis-command", "praxis-aegis"])
            .output();
        for _ in 0..4 {
            if backend_port_open() {
                return;
            }
            thread::sleep(Duration::from_millis(250));
        }
    }

    let state = app.state::<SidecarState>();
    let mut guard = state.0.lock().unwrap();
    if guard.is_none() {
        if let Ok(cmd) = app.shell().sidecar("praxis-sidecar") {
            if let Ok((_rx, child)) = cmd.spawn() {
                *guard = Some(child);
                for _ in 0..20 {
                    if backend_port_open() {
                        break;
                    }
                    thread::sleep(Duration::from_millis(200));
                }
            }
        }
    }
}

fn stop_sidecar_if_owned(app: &AppHandle) {
    if let Some(state) = app.try_state::<SidecarState>() {
        if let Ok(mut guard) = state.0.lock() {
            if let Some(child) = guard.take() {
                let _ = child.kill();
            }
        }
    }
}

fn open_or_recreate_main_window(app: &AppHandle, eval_js: Option<&str>) {
    ensure_sidecars_running(app);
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
    let app = tauri::Builder::default()
        .manage(SidecarState(Mutex::new(None)))
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .setup(|app| {
            ensure_sidecars_running(app.handle());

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
                    "quit" => {
                        stop_sidecar_if_owned(app);
                        app.exit(0);
                    }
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
                        open_or_recreate_main_window(app, None);
                    }
                })
                .build(app)?;
            Ok(())
        })
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                api.prevent_close();
                let _ = window.destroy();
            }
        })
        .build(tauri::generate_context!())
        .expect("error while building PraXis Desktop");

    app.run(|app_handle, event| {
        if let RunEvent::ExitRequested { api, code, .. } = event {
            if code.is_none() {
                api.prevent_exit();
            } else {
                stop_sidecar_if_owned(app_handle);
            }
        }
    });
}
