from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class AutomationPaths:
    """Resolved directory structure for migration automation artifacts."""

    automation_root: Path
    organizer_runs: Path
    orchestrator_runs: Path
    subprojects_root: Path

    def new_run_dir(self, run_type: str) -> Path:
        """Create a timestamped run directory under the requested run bucket."""

        if run_type == "organizer":
            parent = self.organizer_runs
        elif run_type == "orchestrator":
            parent = self.orchestrator_runs
        else:
            raise ValueError(f"Unknown run_type: {run_type}")

        base = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        for attempt in range(5):
            suffix = f"_{attempt}" if attempt else ""
            run_dir = parent / f"{run_type}_run_{base}{suffix}"
            try:
                run_dir.mkdir(parents=True, exist_ok=False)
            except FileExistsError:
                continue
            return run_dir

        raise FileExistsError(
            f"Unable to allocate unique run directory under {parent}"
        )


def ensure_automation_paths(extracted_dir: Path) -> AutomationPaths:
    """Ensure the automation directory tree exists for the extracted org."""

    automation_root = extracted_dir / "migration" / "automation"
    organizer_runs = automation_root / "organizer_runs"
    orchestrator_runs = automation_root / "orchestrator_runs"
    subprojects_root = automation_root / "subprojects"

    organizer_runs.mkdir(parents=True, exist_ok=True)
    orchestrator_runs.mkdir(parents=True, exist_ok=True)
    subprojects_root.mkdir(parents=True, exist_ok=True)

    return AutomationPaths(
        automation_root=automation_root,
        organizer_runs=organizer_runs,
        orchestrator_runs=orchestrator_runs,
        subprojects_root=subprojects_root,
    )
