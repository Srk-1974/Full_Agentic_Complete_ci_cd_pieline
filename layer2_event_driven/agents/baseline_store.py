"""
Baseline State Store
====================
Maintains the last known-good deployment state (baseline).
On every successful deploy, the current image tag is saved as baseline.
On deploy failure, the rollback agent reads this to revert.
"""
import json
import os
from datetime import datetime

# In-memory baseline (persisted to a JSON file for crash recovery)
_BASELINE_FILE = os.path.join(os.path.dirname(__file__), "..", "_baseline.json")

_current_baseline = {
    "image_tag": None,
    "repo_name": None,
    "commit_sha": None,
    "deployed_at": None,
    "deploy_count": 0,
    "rollback_count": 0,
}


def _load_from_disk():
    """Load baseline from disk if it exists."""
    global _current_baseline
    try:
        if os.path.exists(_BASELINE_FILE):
            with open(_BASELINE_FILE, "r") as f:
                saved = json.load(f)
                _current_baseline.update(saved)
                print(f"[Baseline] [OK] Loaded baseline from disk: {saved.get('image_tag', 'None')}")
    except Exception as e:
        print(f"[Baseline] [ERROR] Could not load baseline file: {e}")


def _save_to_disk():
    """Persist baseline to disk."""
    try:
        with open(_BASELINE_FILE, "w") as f:
            json.dump(_current_baseline, f, indent=2)
    except Exception as e:
        print(f"[Baseline] Could not save baseline file: {e}")


def save_baseline(image_tag: str, repo_name: str, commit_sha: str):
    """Save a new known-good baseline after successful deployment."""
    global _current_baseline
    _current_baseline["image_tag"] = image_tag
    _current_baseline["repo_name"] = repo_name
    _current_baseline["commit_sha"] = commit_sha
    _current_baseline["deployed_at"] = datetime.utcnow().isoformat() + "Z"
    _current_baseline["deploy_count"] += 1
    _save_to_disk()
    print(f"[Baseline] [OK] New baseline saved: {image_tag}")


def get_baseline() -> dict:
    """Return the current baseline state."""
    return dict(_current_baseline)


def increment_rollback_count():
    """Track how many rollbacks have occurred."""
    global _current_baseline
    _current_baseline["rollback_count"] += 1
    _save_to_disk()


# Load on module import
_load_from_disk()
