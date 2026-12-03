"""Expose submission assets to MkDocs without duplicating their sources."""
from pathlib import Path

from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parent
REPORTS = (
    "project-proposal/main.pdf",
    "project-report-prototype-stage/SE_MidSem_Report.pdf",
    "project-report-final/SAGE_EST_Report.pdf",
)


def on_files(files, config):
    paths = (
        *ROOT.joinpath("journals").rglob("*.md"),
        *(p for p in ROOT.joinpath("assets").rglob("*") if p.is_file()),
        *(ROOT / report for report in REPORTS),
        ROOT / "code/sage/outputs/tradeoff.png",
        ROOT / "code/sage/outputs/resources.png",
    )
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
        files.append(File(path.relative_to(ROOT).as_posix(), str(ROOT),
                          config.site_dir, config.use_directory_urls))
    return files

