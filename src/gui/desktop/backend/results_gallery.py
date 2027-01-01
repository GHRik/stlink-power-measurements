"""Discover English summary plots and open their full-size versions."""

import base64
from datetime import datetime
from io import BytesIO
import os
from pathlib import Path
import re
import webbrowser

try:
    from PIL import Image
except ImportError:
    Image = None


class ResultsGallery:
    def __init__(self, root=None):
        self._root = Path(root or Path(__file__).resolve().parents[4] / "results").resolve()
        self._preview_cache = {}

    def list_results(self):
        folders = set()
        plot_names = {
            f"{stem}.{extension}"
            for stem in ("comparison_eng", "statistics_eng", "statistic_eng")
            for extension in ("png", "svg")
        }
        for current, directories, filenames in os.walk(self._root):
            if plot_names.intersection(filenames):
                folders.add(Path(current))
                # Session reports live beside their repeats. Do not scan raw data below them.
                directories.clear()
        sessions = [session for folder in folders if (session := self._describe_folder(folder))]
        sessions.sort(
            key=lambda session: (self._recorded_date(session), session["name"]), reverse=True
        )
        for session in sessions:
            session["date"] = self._display_date(session)
        return sessions

    def get_result(self, session_path):
        candidate = Path(session_path)
        folder = (candidate if candidate.is_absolute() else self._root / candidate).resolve()
        if not folder.is_relative_to(self._root) or not folder.is_dir():
            raise ValueError("Select a result session inside the results directory")
        session = self._describe_folder(folder)
        if session is None:
            raise FileNotFoundError(f"No summary plots found in {folder}")
        session["date"] = self._display_date(session)
        return session

    def _describe_folder(self, folder):
        plots = []
        for label, stems in (
            ("Current traces", ["comparison_eng"]),
            ("Summary statistics", ["statistics_eng", "statistic_eng"]),
        ):
            files = [
                folder / (stem + extension) for stem in stems for extension in (".png", ".svg")
            ]
            files = [path for path in files if path.is_file()]
            if not files:
                continue
            preview = next((path for path in files if path.suffix == ".png"), files[0])
            full = next((path for path in files if path.suffix == ".svg"), files[0])
            plots.append(
                dict(
                    label=label,
                    preview=preview.relative_to(self._root).as_posix(),
                    preview_url=self.result_preview_url(preview.relative_to(self._root).as_posix()),
                    path=full.relative_to(self._root).as_posix(),
                )
            )
        if not plots:
            return None
        return dict(
            name=folder.relative_to(self._root).as_posix(),
            plots=plots,
            modified=max(
                path.stat().st_mtime
                for path in folder.iterdir()
                if path.name
                in {
                    "comparison_eng.png",
                    "comparison_eng.svg",
                    "statistics_eng.png",
                    "statistics_eng.svg",
                    "statistic_eng.png",
                    "statistic_eng.svg",
                }
            ),
        )

    @staticmethod
    def _recorded_date(session):
        # Session names retain acquisition time even after reports are regenerated.
        for part in reversed(Path(session["name"]).parts):
            match = re.search(r"_(\d{8}_\d{6})(?:_(\d{6}))?$", part)
            if match:
                return match[1] + "_" + (match[2] or "000000")
        return datetime.fromtimestamp(session["modified"]).strftime("%Y%m%d_%H%M%S_%f")

    def _display_date(self, session):
        date = self._recorded_date(session)
        return f"{date[6:8]}.{date[4:6]}.{date[:4]}"

    def _plot(self, relative_path):
        path = (self._root / relative_path).resolve()
        if (
            not path.is_relative_to(self._root)
            or path.stem not in ("comparison_eng", "statistics_eng", "statistic_eng")
            or path.suffix not in (".png", ".svg")
        ):
            raise ValueError("Select a summary plot from results")
        if not path.is_file():
            raise FileNotFoundError(path)
        return path

    def result_preview(self, relative_path):
        path = self._plot(relative_path)
        stat = path.stat()
        cache_key = (path, stat.st_mtime_ns, stat.st_size)
        cached = self._preview_cache.get(cache_key)
        if cached is not None:
            return cached

        content = path.read_bytes()
        mime = "image/png" if path.suffix == ".png" else "image/svg+xml"
        if path.suffix == ".png" and Image is not None:
            try:
                with Image.open(BytesIO(content)) as image:
                    if image.width > 1000 or image.height > 700:
                        resampling = getattr(Image, "Resampling", Image)
                        image.thumbnail((1000, 700), resampling.LANCZOS)
                        preview = BytesIO()
                        image.save(preview, format="PNG", optimize=True)
                        content = preview.getvalue()
            except (ImportError, OSError, ValueError):
                # Keep the original bytes if Pillow cannot read the PNG.
                pass

        result = f"data:{mime};base64," + base64.b64encode(content).decode("ascii")
        self._preview_cache[cache_key] = result
        if len(self._preview_cache) > 48:
            self._preview_cache.pop(next(iter(self._preview_cache)))
        return result

    def result_preview_url(self, relative_path):
        """Return a local file URL so the webview can load an existing preview directly."""
        path = self._plot(relative_path)
        return f"{path.as_uri()}?v={path.stat().st_mtime_ns}"

    def open_result(self, relative_path):
        path = self._plot(relative_path)
        return webbrowser.open(path.as_uri())
