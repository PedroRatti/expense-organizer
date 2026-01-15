from __future__ import annotations

from pathlib import Path
import pandas as pd
from jinja2 import Environment, FileSystemLoader


def render_dashboard(df: pd.DataFrame, report_md: str, chart_path: str, out_dir: Path) -> str:
    out_dir.mkdir(parents=True, exist_ok=True)

    env = Environment(loader=FileSystemLoader(str(Path("templates"))))
    tpl = env.get_template("dashboard.html.j2")

    spend = df["spend"].dropna()
    total_spend = float(spend.sum()) if len(spend) else 0.0

    by_cat = (
        df.dropna(subset=["spend"])
          .groupby("category", as_index=False)["spend"].sum()
          .sort_values("spend", ascending=False)
          .head(10)
    )

    top_categories = [
        {
            "category": str(r["category"]),
            "spend": f"{float(r['spend']):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
        }
        for _, r in by_cat.iterrows()
    ]

    sources = sorted(set(df["source_file"].astype(str).tolist())) if "source_file" in df.columns else []
    issues_count = int((df["issues"].astype(str).str.len() > 0).sum()) if "issues" in df.columns else 0

    html = tpl.render(
        title="Gastos",
        sources=sources,
        total_rows=len(df),
        total_spend=f"{total_spend:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
        categories_count=int(df["category"].nunique()) if "category" in df.columns else 0,
        issues_count=issues_count,
        chart_filename=Path(chart_path).name if chart_path else "",
        top_categories=top_categories,
    )

    out_file = out_dir / "dashboard.html"
    out_file.write_text(html, encoding="utf-8")
    return str(out_file)
