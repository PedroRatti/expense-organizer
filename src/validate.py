from __future__ import annotations

import pandas as pd


def validate_rows(df: pd.DataFrame) -> str:
    """
    Adiciona flags em df['issues'] e retorna um relatório Markdown.
    Regras:
    - date ausente/inválida
    - amount ausente/inválido
    - description vazia
    - duplicatas (date, amount, description)
    """

    def add_issue(mask, label: str):
        nonlocal df
        df.loc[mask, "issues"] = (df.loc[mask, "issues"].astype(str) + f"{label}; ").astype(str)

    add_issue(df["date"].isna() | (df["date"].astype(str).str.strip() == ""), "invalid_date")
    add_issue(df["amount"].isna(), "invalid_amount")
    add_issue(df["description"].astype(str).str.strip().eq(""), "empty_description")

    # duplicatas (apenas onde os campos base existem)
    dup_mask = df[["date", "amount", "description"]].notna().all(axis=1)
    dup_mask = dup_mask & df.duplicated(subset=["date", "amount", "description"], keep=False)
    add_issue(dup_mask, "duplicate_row")

    # métricas
    total_rows = len(df)
    issues_count = int((df["issues"].astype(str).str.len() > 0).sum())

    spend = df["spend"].dropna()
    total_spend = float(spend.sum()) if len(spend) else 0.0

    by_cat = (
        df.dropna(subset=["spend"])
          .groupby("category", as_index=False)["spend"].sum()
          .sort_values("spend", ascending=False)
    )

    top5 = by_cat.head(5)

    sources = sorted(set(df["source_file"].astype(str).tolist())) if "source_file" in df.columns else []

    # markdown
    lines = []
    lines.append("# Relatório de Processamento")
    lines.append("")
    lines.append("## Resumo")
    lines.append(f"- Linhas processadas: **{total_rows}**")
    lines.append(f"- Linhas com problemas: **{issues_count}**")
    lines.append(f"- Total de gastos (R$): **{total_spend:,.2f}**".replace(",", "X").replace(".", ",").replace("X", "."))
    lines.append(f"- Arquivos: {', '.join(sources) if sources else '(não informado)'}")
    lines.append("")

    lines.append("## Top 5 categorias")
    lines.append("")
    if len(top5):
        lines.append("| Categoria | Gasto (R$) |")
        lines.append("|---|---:|")
        for _, r in top5.iterrows():
            val = f"{float(r['spend']):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            lines.append(f"| {r['category']} | {val} |")
    else:
        lines.append("- (sem dados suficientes)")

    lines.append("")
    lines.append("## Regras de validação")
    lines.append("- `invalid_date`: data ausente ou não parseável")
    lines.append("- `invalid_amount`: valor ausente ou não parseável")
    lines.append("- `empty_description`: descrição vazia")
    lines.append("- `duplicate_row`: linha duplicada por (date, amount, description)")
    lines.append("")
    lines.append("## Observações")
    lines.append("- Este pipeline é determinístico (sem IA) e foca em padronização, qualidade e visualização.")
    lines.append("")

    return "\n".join(lines)
