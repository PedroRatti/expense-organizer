from __future__ import annotations

import json
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import pandas as pd

@dataclass
class RunTimer:
    t0: float

    @staticmethod
    def start() -> "RunTimer":
        return RunTimer(time.perf_counter())

    def elapsed_ms(self) -> int:
        return int((time.perf_counter() - self.t0) * 1000)

def build_run_metadata(
    *,
    df: pd.DataFrame,
    args: Any,
    out_dir: Path,
    paths: dict[str, str],
    chart_path: Optional[str],
    dash_path: Optional[str],
    timer: RunTimer,
) -> dict:
    issues_count = int((df["issues"].astype(str).str.len() > 0).sum()) if "issues" in df.columns else 0
    categories_count = int(df["category"].nunique()) if "category" in df.columns else 0
    total_spend = float(df["spend"].dropna().sum()) if "spend" in df.columns else 0.0
    sources = sorted(set(df["source_file"].astype(str).tolist())) if "source_file" in df.columns else []

    meta = {
        "timestamp": datetime.now().isoformat(),
        "input": getattr(args, "input", None),
        "output_dir": str(out_dir),
        "config": getattr(args, "config", None),
        "flags": {
            "skip_chart": bool(getattr(args, "skip_chart", False)),
            "skip_dashboard": bool(getattr(args, "skip_dashboard", False)),
        },
        "stats": {
            "rows": int(len(df)),
            "issues_count": issues_count,
            "categories_count": categories_count,
            "total_spend": total_spend,
            "sources": sources,
        },
        "artifacts": {
            "clean_xlsx": paths.get("clean_xlsx"),
            "report_md": paths.get("report_md"),
            "errors_csv": paths.get("errors_csv"),
        },
        "duration_ms": timer.elapsed_ms(),
    }

    if chart_path:
        meta["artifacts"]["chart_png"] = str(chart_path)
    if dash_path:
        meta["artifacts"]["dashboard_html"] = str(dash_path)

    return meta

def write_run_metadata(meta: dict, out_dir: Path, filename: str = "run.json") -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    run_path = out_dir / filename
    run_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return run_path
