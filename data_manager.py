"""Persistent multi-pipeline archive."""
import json
from pathlib import Path
from copy import deepcopy
from core.config import DATA_FILE


def _storage_paths():
    """Use Android's writable app-private directory when packaged; source folder otherwise."""
    try:
        from kivy.app import App
        app = App.get_running_app()
        if app is not None:
            data_dir = Path(app.user_data_dir)
            return data_dir / "rov_reports.json", data_dir / "rov_progress.json"
    except Exception:
        pass
    return DATA_FILE.with_name("rov_reports.json"), DATA_FILE

def default_data():
    return {"total_survey": 0.0, "segment_survey": 0.0, "direct": 0,
            "indirect": 0, "direct_not_identified": 0,
            "indirect_not_identified": 0, "segment_length": 0.0,
            "total_anodes": 0, "last_report_time": None,
            "last_interval_speed": None, "last_interval_hours": 0.0,
            "last_interval_distance": 0.0}

def default_pipeline(name="Pipeline 1", length=1.0):
    return {"id": "pipeline-1", "name": name, "length": float(length)}

def load_archive():
    archive_file, legacy_file = _storage_paths()
    if archive_file.exists():
        try:
            with archive_file.open("r", encoding="utf-8") as f:
                saved = json.load(f)
            if isinstance(saved, dict):
                pipelines = saved.get("pipelines")
                reports = saved.get("reports", [])
                baseline = default_data(); baseline.update(saved.get("baseline", {}))
                if isinstance(pipelines, dict) and isinstance(reports, list):
                    return baseline, pipelines, reports
                # Upgrade the previous single-archive format.
                if isinstance(reports, list):
                    p = default_pipeline()
                    pipelines = {p["id"]: p}
                    for r in reports:
                        r.setdefault("pipeline_id", p["id"])
                        r.setdefault("pipeline_name", p["name"])
                    return baseline, pipelines, reports
        except (OSError, json.JSONDecodeError, TypeError):
            pass
    # Preserve totals from the older cumulative-only version as a baseline.
    legacy = default_data()
    if legacy_file.exists():
        try:
            with legacy_file.open("r", encoding="utf-8") as f:
                old = json.load(f)
            if isinstance(old, dict): legacy.update(old)
        except (OSError, json.JSONDecodeError, TypeError):
            pass
    p = default_pipeline()
    return legacy, {p["id"]: p}, []

def save_archive(baseline, pipelines, reports):
    archive_file, _ = _storage_paths()
    archive_file.parent.mkdir(parents=True, exist_ok=True)
    payload = {"baseline": baseline, "pipelines": pipelines, "reports": reports}
    tmp = archive_file.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=4, ensure_ascii=False)
    tmp.replace(archive_file)

def reset_archive():
    baseline = default_data(); pipelines = {}; reports = []
    save_archive(baseline, pipelines, reports)
    return baseline, pipelines, reports
