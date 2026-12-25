"""Doctor diagnostic detectors package."""

from infrastructure.doctor.detectors.registry import (  # explicit re-exports for type checkers and linters
    DETECTORS as DETECTORS,
    DetectorFn as DetectorFn,
    detect_codex_startup_config as detect_codex_startup_config,
    detect_doctor_state_writable as detect_doctor_state_writable,
    detect_lockfile_drift as detect_lockfile_drift,
    detect_manuscript_config as detect_manuscript_config,
    detect_manuscript_preamble_and_bib as detect_manuscript_preamble_and_bib,
    detect_optional_services as detect_optional_services,
    detect_orphan_output_dirs as detect_orphan_output_dirs,
    detect_pre_commit_installed as detect_pre_commit_installed,
    detect_project_structure as detect_project_structure,
    detect_pycache_clutter as detect_pycache_clutter,
    detect_python_version as detect_python_version,
    detect_run_sh_executable as detect_run_sh_executable,
    detect_stale_coverage_files as detect_stale_coverage_files,
    detect_uv_available as detect_uv_available,
    run_detectors as run_detectors,
)
from infrastructure.doctor.detectors.registry import __all__ as __all__
