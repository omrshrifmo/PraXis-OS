"""PraXis OS v4.0.0 Phase 4 Release, Supply-Chain & Mobile Integrity Tests."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from praxis_os.db import PraxisDB  # noqa: E402
from praxis_sentinel.supply_chain import generate_cyclonedx_sbom, generate_slsa3_provenance  # noqa: E402


def test_cyclonedx_sbom_and_slsa3_provenance() -> None:
    """Gate 8 & Gate 9 produce real CycloneDX 1.5 SBOMs and SLSA-3 provenance digests."""
    sbom = generate_cyclonedx_sbom(ROOT, write_files=False)
    assert sbom["bomFormat"] == "CycloneDX"
    assert sbom["specVersion"] == "1.5"
    assert len(sbom["components"]) >= 20
    assert len(sbom["digest_sha256"]) == 64

    ecosystems = {
        p.split(":")[1].split("/")[0]
        for p in (c.get("purl", "") for c in sbom["components"])
        if ":" in p
    }
    assert {"pypi", "npm", "cargo"}.intersection(ecosystems)

    prov = generate_slsa3_provenance(ROOT, sbom_sha256=sbom["digest_sha256"], write_files=False)
    assert prov["slsa_level"] == 3
    assert prov["attestation_sha256"].startswith("sha256:")
    assert prov["subject"][0]["digest"]["sbomSha256"] == sbom["digest_sha256"]
    assert prov["predicate"]["runDetails"]["builder"]["id"] == "praxis-sentinel-slsa3-builder"


def test_v4_version_alignment_across_manifests() -> None:
    """All core manifests, binaries, and CI files consistently match single-source _version."""
    from praxis_os._version import __version__
    from praxis_os.db import PraxisDB
    from praxis_os.kernel_facade import get_cockpit_snapshot

    assert __version__ == "5.4.1"
    assert f'version = "{__version__}"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version: "{__version__}"' in (ROOT / "MISSION.yaml").read_text(encoding="utf-8")
    assert "from praxis_os._version import __version__" in (ROOT / "src/praxis_os/cli.py").read_text(encoding="utf-8")
    assert "from praxis_os._version import __version__" in (ROOT / "src/praxis_os/ship_pipeline.py").read_text(encoding="utf-8")
    assert "from praxis_os._version import __version__" in (ROOT / "src/praxis_os/mcp_server.py").read_text(encoding="utf-8")
    assert "from praxis_os._version import __version__" in (ROOT / "src/praxis_command/server.py").read_text(encoding="utf-8")
    assert f'version = "{__version__}"' in (ROOT / "src-tauri/Cargo.toml").read_text(encoding="utf-8")
    tauri_conf = json.loads((ROOT / "src-tauri/tauri.conf.json").read_text(encoding="utf-8"))
    assert tauri_conf["version"] == __version__
    pkg_json = json.loads((ROOT / "frontend/package.json").read_text(encoding="utf-8"))
    assert pkg_json["version"] == __version__
    gradle_text = (ROOT / "src/praxis_command/mobile/android/app/build.gradle").read_text(encoding="utf-8")
    assert f'versionName "{__version__}"' in gradle_text
    assert get_cockpit_snapshot(PraxisDB())["version"] == __version__

    desktop_ci = (ROOT / ".github/workflows/build-desktop.yml").read_text(encoding="utf-8")
    assert "projectPath: src-tauri" in desktop_ci
    assert "pnpm --dir frontend build" in desktop_ci


def test_mobile_companion_pwa_and_android_sync() -> None:
    """Mobile PWA HTML matches bundled Android asset and carries v4.0.0 Onyx Dark styling."""
    pwa_html = ROOT / "src/praxis_command/mobile/mobile.html"
    apk_html = ROOT / "src/praxis_command/mobile/android/app/src/main/assets/mobile.html"
    assert hashlib.sha256(pwa_html.read_bytes()).hexdigest() == hashlib.sha256(apk_html.read_bytes()).hexdigest()

    text = pwa_html.read_text(encoding="utf-8")
    assert "/ws/ag-ui" in text
    assert "margin-top" not in text
    assert "Inter" not in text

    manifest = json.loads((ROOT / "src/praxis_command/mobile/manifest.json").read_text(encoding="utf-8"))
    assert manifest["version"] == "4.0.0"
    assert manifest["background_color"] == "#060606"

    gradle = (ROOT / "src/praxis_command/mobile/android/app/build.gradle").read_text(encoding="utf-8")
    android_manifest = (ROOT / "src/praxis_command/mobile/android/app/src/main/AndroidManifest.xml").read_text(
        encoding="utf-8"
    )
    main_java = (
        ROOT / "src/praxis_command/mobile/android/app/src/main/java/com/praxis/command/MainActivity.java"
    ).read_text(encoding="utf-8")
    from praxis_os._version import __version__

    assert f'versionName "{__version__}"' in gradle
    assert 'android:versionName="4.0.0"' in android_manifest
    assert "PraXis-Command-Android/4.0.0" in main_java
    assert 'parseColor("#060606")' in main_java


def test_frontend_dist_payload_and_airgap_hygiene() -> None:
    """Built frontend entry chunk stays compact and contains no leaked keys or lh3 URLs."""
    assets_dir = ROOT / "frontend/dist/assets"
    assert (ROOT / "frontend/dist/index.html").exists()
    entry_chunks = sorted(assets_dir.glob("index-*.js"))
    assert len(entry_chunks) >= 1
    assert "lh3.googleusercontent.com" not in (ROOT / "frontend/dist/index.html").read_text(encoding="utf-8")
    for js in assets_dir.glob("*.js"):
        txt = js.read_text(encoding="utf-8", errors="ignore")
        assert "AIzaSy" not in txt
        assert "lh3.googleusercontent.com" not in txt
    for tsx in (ROOT / "frontend/src").rglob("*.tsx"):
        t_txt = tsx.read_text(encoding="utf-8", errors="ignore")
        assert "<img " not in t_txt
        assert "lh3.googleusercontent.com" not in t_txt


def test_undo_snapshot_wal_lifecycle(tmp_path: Path) -> None:
    """Gate 12 / Undo snapshot helpers persist and transition restore status in SQLite WAL."""
    db = PraxisDB(tmp_path / "undo_test.db")
    created = db.create_undo_snapshot(
        "snap-v4-test",
        "mission-v4-test",
        label="PRE_SHIP",
        git_ref="HEAD",
        db_checkpoint={"stage": "pre_ship"},
    )
    assert created["id"] == "snap-v4-test"
    snaps = db.list_undo_snapshots("mission-v4-test")
    assert len(snaps) == 1
    assert snaps[0]["id"] == "snap-v4-test"
    assert snaps[0]["restored"] is False
    assert db.mark_undo_restored("snap-v4-test") is True
    assert db.list_undo_snapshots("mission-v4-test")[0]["restored"] is True
