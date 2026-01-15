from __future__ import annotations

import re
import pandas as pd
from dateutil import parser


_COLUMN_ALIASES = {
    "date": ["date", "data", "dt", "dia"],
    "description": ["description", "descrição", "descricao", "histórico", "historico", "texto", "nome"],
    "amount": ["amount", "valor", "value", "preço", "preco", "price", "total"],
    "category": ["category", "categoria", "cat"],
}

_CURRENCY_RE = re.compile(r"[R$\s]")
_THOUSANDS_RE = re.compile(r"\.(?=\d{3}(\D|$))")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Renomeia colunas para: date, description, amount, category (se existirem com nomes equivalentes).
    Mantém colunas extras.
    """
    cols_lower = {c: str(c).strip().lower() for c in df.columns}
    rename_map = {}

    for target, aliases in _COLUMN_ALIASES.items():
        for orig, low in cols_lower.items():
            if low in aliases:
                rename_map[orig] = target
                break

    df = df.rename(columns=rename_map)

    if "date" not in df.columns:
        df["date"] = None
    if "description" not in df.columns:
        df["description"] = None
    if "amount" not in df.columns:
        df["amount"] = None
    if "category" not in df.columns:
        df["category"] = None

    return df


def _parse_date(value) -> str | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip()
    if not s:
        return None

    try:
        dt = parser.parse(s, dayfirst=True, fuzzy=True)
        return dt.date().isoformat()
    except Exception:
        return None


def _parse_amount(value) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip()
    if not s:
        return None

    # exemplos: "R$ 1.234,56", "1234.56", "-45,90", "(12,30)"
    negative = False
    # padrão financeiro com negativo entre parênteses apenas por segurança
    if s.startswith("(") and s.endswith(")"):
        negative = True
        s = s[1:-1].strip()
    if s.startswith("-"):
        negative = True
        s = s[1:].strip()

    s = _CURRENCY_RE.sub("", s)
    s = _THOUSANDS_RE.sub("", s)
    s = s.replace(",", ".")

    try:
        v = float(s)
        return -v if negative else v
    except Exception:
        return None


def normalize_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    - date -> YYYY-MM-DD (string)
    - amount -> float
    - description -> strip + colapsa espaços
    - cria coluna issues (string) inicialmente vazia
    - cria coluna spend (gasto positivo) para gráficos/relatórios
    """
    df = df.copy()

    df["date_raw"] = df["date"]
    df["amount_raw"] = df["amount"]
    df["category_raw"] = df.get("category")

    df["date"] = df["date"].apply(_parse_date)
    df["amount"] = df["amount"].apply(_parse_amount)

    df["description"] = df["description"].astype(str).fillna("").apply(lambda x: " ".join(x.strip().split()))
    df["category"] = df["category"].astype(str).fillna("").apply(lambda x: x.strip())

    df["issues"] = ""

    # se a maioria dos valores for negativa, assume que gastos estão como negativos e usa abs
    amt = df["amount"].dropna()
    if len(amt) > 0 and (amt < 0).mean() > 0.6:
        df["spend"] = df["amount"].abs()
    else:
        df["spend"] = df["amount"].where(df["amount"].notna(), None)

    return df
