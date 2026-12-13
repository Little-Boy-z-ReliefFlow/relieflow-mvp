"""Build the reproducible Devpost upload ZIP."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

FILES = [
    "app.py", "bridge.py", "requirements.txt", "README.md",
    "DEVPOST_SUBMISSION.md", "benchmark.py", "test_app.py",
    "make_report.py", "package.py", "templates/index.html",
    "static/app.js", "static/style.css", "static/brand.css",
    "static/little-boyz-logo.png", "static/review.css",
    "static/bridge.css", "output/pdf/Little_Boyz_ReliefFlow_Solution_Report.pdf",
    "output/images/overview.jpg", "output/images/electrical.jpg",
    "output/images/keyword.jpg",
]
OUT = Path("output/Little_Boyz_ReliefFlow_Submission.zip")
OUT.parent.mkdir(parents=True, exist_ok=True)
with ZipFile(OUT, "w", compression=ZIP_DEFLATED, compresslevel=9) as bundle:
    for name in FILES:
        file = Path(name)
        if not file.is_file():
            raise FileNotFoundError(name)
        bundle.write(file, arcname=name)
with ZipFile(OUT) as bundle:
    assert bundle.testzip() is None
    assert bundle.namelist() == FILES
print(f"{OUT.resolve()} ({OUT.stat().st_size:,} bytes, {len(FILES)} files)")
