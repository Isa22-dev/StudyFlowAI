from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path


class ExportService:
    def __init__(self, db):
        self.db = db
        self.export_dir = Path("exports")
        self.export_dir.mkdir(exist_ok=True)

    def export_schedule_csv(self) -> Path:
        path = self.export_dir / f"cronograma_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        tasks = self.db.get_schedule_tasks()
        self._write(path, ["day", "time", "subject", "task", "task_type", "completed"], tasks)
        self._register("cronograma_csv", path)
        return path

    def export_performance_csv(self) -> Path:
        path = self.export_dir / f"desempenho_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        stats = self.db.get_subject_stats()
        self._write(path, ["subject", "studied_minutes", "correct_answers", "total_answers", "tasks_completed"], stats)
        self._register("desempenho_csv", path)
        return path

    def export_full_report(self) -> Path:
        return self.export_performance_csv()

    def _write(self, path: Path, fieldnames: list[str], rows: list[dict]) -> None:
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for row in rows:
                writer.writerow({key: row.get(key, "") for key in fieldnames})

    def _register(self, export_type: str, path: Path) -> None:
        with self.db._connect() as conn:
            conn.execute(
                "INSERT INTO exports (export_type, file_path, created_at) VALUES (?, ?, ?)",
                (export_type, str(path), datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
