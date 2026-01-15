from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def plot_category_spend(df: pd.DataFrame, out_path: Path) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    data = (
        df.dropna(subset=["spend"])
          .groupby("category", as_index=False)["spend"].sum()
          .sort_values("spend", ascending=False)
          .head(12)
    )

    if data.empty:
        # cria figura vazia
        plt.figure()
        plt.title("Sem dados suficientes para gráfico")
        plt.savefig(out_path, bbox_inches="tight")
        plt.close()
        return str(out_path)

    plt.figure()
    plt.title("Gastos por categoria (Top 12)")
    plt.bar(data["category"].astype(str), data["spend"].astype(float))
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Gasto (R$)")
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()

    return str(out_path)
