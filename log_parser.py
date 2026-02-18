"""
src/log_parser.py
─────────────────────────────────────────────────────────────────────────────
SQL erişim loglarını parse eder ve her varlık için iki metriği üretir:

  access_count  – toplam log satırı sayısı
  mismatch      – read_only rolün write yaptığı durum varsa 1, yoksa 0

Fonksiyon:
  aggregate_access(logs: pd.DataFrame) -> pd.DataFrame
"""

import pandas as pd

# ── Sabitler ─────────────────────────────────────────────────────────────────

REQUIRED_COLUMNS: frozenset[str] = frozenset(
    {"timestamp", "asset_id", "user_role", "action"}
)

READ_ONLY_ROLE  = "read_only"
WRITE_ACTION    = "write"


# ── Yardımcı ─────────────────────────────────────────────────────────────────

def _validate_log_schema(logs: pd.DataFrame) -> None:
    """
    Zorunlu sütunların varlığını kontrol eder.
    Eksik sütun varsa açıklayıcı ValueError fırlatır.
    """
    missing = REQUIRED_COLUMNS - set(logs.columns)
    if missing:
        raise ValueError(
            f"[log_parser] sample_sql_logs.csv içinde eksik sütun(lar): "
            f"{sorted(missing)}. "
            f"Beklenen sütunlar: {sorted(REQUIRED_COLUMNS)}"
        )
    if logs.empty:
        raise ValueError(
            "[log_parser] sample_sql_logs.csv boş — en az bir satır gerekli."
        )


# ── Ana Fonksiyon ─────────────────────────────────────────────────────────────

def aggregate_access(logs: pd.DataFrame) -> pd.DataFrame:
    """
    Her asset_id için erişim istatistiklerini hesaplar.

    Parameters
    ----------
    logs : pd.DataFrame
        Sütunlar: timestamp, asset_id, user_role, action
        (sample_sql_logs.csv içeriği)

    Returns
    -------
    pd.DataFrame
        Index: asset_id
        Sütunlar:
          access_count  (int)  – toplam erişim sayısı
          mismatch      (int)  – read_only rolün write yaptığı varlık → 1, diğer → 0

    Raises
    ------
    ValueError
        Zorunlu sütun eksikse veya DataFrame boşsa.
    """
    _validate_log_schema(logs)

    # ── 1. Erişim sayısı ─────────────────────────────────────────────────────
    access_count: pd.Series = (
        logs.groupby("asset_id", sort=False)
        .size()
        .rename("access_count")
    )

    # ── 2. Yetki uyumsuzluğu tespiti ─────────────────────────────────────────
    # read_only rolü write action yaptıysa o asset_id uyumsuz sayılır (binary flag)
    bad_mask: pd.Series = (
        (logs["user_role"].str.lower() == READ_ONLY_ROLE)
        & (logs["action"].str.lower() == WRITE_ACTION)
    )
    mismatch: pd.Series = (
        logs[bad_mask]
        .groupby("asset_id", sort=False)
        .size()
        .gt(0)              # herhangi bir uyumsuz satır varsa True
        .astype(int)
        .rename("mismatch")
    )

    # ── 3. Birleştir ──────────────────────────────────────────────────────────
    result: pd.DataFrame = (
        pd.concat([access_count, mismatch], axis=1)
        .fillna({"mismatch": 0})
        .astype({"access_count": int, "mismatch": int})
    )

    # Kaç uyumsuz satır tespit edildi — debug için
    n_bad_rows   = int(bad_mask.sum())
    n_bad_assets = int(mismatch.sum())
    print(
        f"  [log_parser] {len(logs):,} log satırı işlendi │ "
        f"uyumsuz satır: {n_bad_rows} │ "
        f"etkilenen varlık: {n_bad_assets}"
    )

    return result
