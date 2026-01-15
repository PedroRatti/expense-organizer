from __future__ import annotations

from pathlib import Path
import yaml
import pandas as pd

def _ensure_list(x):
    if x is None:
        return []
    if isinstance(x, list):
        return x
    return [x]

def _load_rules(config_path: str) -> tuple[dict[str, list[str]], str]:
    p = Path(config_path)
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    rules = data.get("rules", {}) or {}
    default = str(data.get("default", "Outros")).strip() or "Outros"

    norm_rules: dict[str, list[str]] = {}
    for cat, kws in rules.items():
        cat_str = str(cat).strip()
        keywords = []
        for k in _ensure_list(kws):
            ks = str(k).lower().strip()
            if ks:
                keywords.append(ks)
        norm_rules[cat_str] = keywords

    return norm_rules, default


def apply_categories(df: pd.DataFrame, config_path: str) -> pd.DataFrame:
    """
    Se 'category' estiver vazia, tenta inferir pela descrição usando keywords do YAML.
    Se já tiver, mantém (mas registra category_raw em clean.py).
    """
    df = df.copy()
    rules, default = _load_rules(config_path)

    def infer(desc: str) -> str:
        d = (desc or "").lower()
        for cat, kws in rules.items():
            for kw in kws:
                if kw and kw in d:
                    return cat
        return default

    # só preenche se vazio
    mask_empty = df["category"].isna() | (df["category"].astype(str).str.strip() == "") | (df["category"].astype(str) == "nan")
    df.loc[mask_empty, "category"] = df.loc[mask_empty, "description"].apply(infer)

    return df
