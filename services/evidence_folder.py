from pathlib import Path
from datetime import datetime


EVIDENCE_ROOT = Path("evidence").resolve()


def resolve_evidence_path(user_path):
    """Resolve user_path (expected to look like
    "evidence/events/EVT_.../file.ext", relative to the app's working
    directory - the format this module itself produces below, and the
    format stored in the DB) and return it only if the resolved absolute
    path is genuinely inside EVIDENCE_ROOT. Returns None for anything that
    escapes it (../ traversal, an absolute path elsewhere on the
    filesystem, a symlink escape, etc.) - shared by any route that serves
    or accepts evidence file paths, so this confinement check only has to
    be right in one place."""

    if not user_path:
        return None

    try:
        candidate = Path(user_path).resolve()
    except (OSError, ValueError):
        return None

    if candidate != EVIDENCE_ROOT and EVIDENCE_ROOT not in candidate.parents:
        return None

    return candidate


def create_evidence_folder():

    event_id = "EVT_" + datetime.now().strftime("%Y%m%d_%H%M%S")

    folder = Path("evidence/events") / event_id

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    return {
        "event_id": event_id,
        "folder": folder
    }