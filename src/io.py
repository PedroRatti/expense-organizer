from __future__ import annotations

from pathlib import Path
import pandas as pd


def load_inputs(input_path: str) -> pd.DataFrame:
    """
    Aceita um arquivo CSV/XLSX ou uma pasta contendo múltiplos CSV/XLSX.
    Retorna um DataFrame consolidado com coluna 'source_file'.
    """
    p = Path(input_path)
    files: list[Path] = []

    if p.is_dir():
        files.extend(sorted(p.glob("*.csv")))
        files.extend(sorted(p.glob("*.xlsx")))
        files.extend(sorted(p.glob("*.xls")))
    elif p.is_file():
        files.append(p)
    else:
        raise FileNotFoundError(f"Entrada não encontrada: {input_path}")

    if not files:
        raise FileNotFoundError(f"Nenhum arquivo CSV/XLSX encontrado em: {input_path}")

    dfs = []
    for f in files:
        if f.suffix.lower() == ".csv":
            df = pd.read_csv(f, dtype=str)
        else:
            df = pd.read_excel(f, dtype=str)

        df["source_file"] = f.name
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)


def save_outputs(df_clean: pd.DataFrame, report_md: str, out_dir: Path) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)

    clean_xlsx = out_dir / "clean.xlsx"
    report_file = out_dir / "report.md"
    errors_xlsx = out_dir / "errors.xlsx"

    # planilha limpa
    df_clean.to_excel(clean_xlsx, index=False)

    # relatório md
    report_file.write_text(report_md, encoding="utf-8")

    # exportar linhas com issues para CSV
    if "issues" in df_clean.columns:
        df_clean[df_clean["issues"].astype(str).str.len() > 0].to_excel(errors_xlsx, index=False)
    else:
        df_clean.head(0).to_excel(errors_xlsx, index=False)

    return {
        "clean_xlsx": str(clean_xlsx),
        "report_md": str(report_file),
        "errors_xlsx": str(errors_xlsx),
    }
