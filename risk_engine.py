"""
src/risk_engine.py
─────────────────────────────────────────────────────────────────────────────
Risk skoru hesaplama motoru.

Formül
──────
  score = 0.4 × sensitivity
        + 0.3 × normalize_access_count(access_count) × 5
        + 0.2 × reg_criticality
        + 0.1 × (mismatch × 5)
  → clip [0.0, 5.0], yuvarlama 4 ondalık basamak

Dışa açık fonksiyonlar
──────────────────────
  normalize_access_count(series)  → 0-1 arası log1p normalisation
  compute_risk_score(row, max_ac) → tek satır için float skor
  risk_level(score)               → CRITICAL / HIGH / MEDIUM / LOW
  build_risk_table(assets, agg)   → tam skorlanmış DataFrame
"""

import math
from typing import Literal

import pandas as pd

# ── Tip takma adları ──────────────────────────────────────────────────────────

RiskLabel = Literal["CRITICAL", "HIGH", "MEDIUM", "LOW"]

# ── Ağırlıklar & eşikler ─────────────────────────────────────────────────────

WEIGHTS: dict[str, float] = {
    "sensitivity":    0.4,
    "access":         0.3,
    "reg_criticality":0.2,
    "mismatch":       0.1,
}

SCORE_MIN: float = 0.0
SCORE_MAX: float = 5.0

# Eşikler azalan sırada — ilk eşleşen etiket döner
THRESHOLDS: list[tuple[float, RiskLabel]] = [
    (4.0, "CRITICAL"),
    (3.0, "HIGH"),
    (2.0, "MEDIUM"),
    (0.0, "LOW"),
]

REQUIRED_ASSET_COLUMNS: frozenset[str] = frozenset(
    {"asset_id", "asset_name", "sensitivity", "reg_criticality", "system", "owner_team"}
)


# ── 1. Erişim normalizasyonu ──────────────────────────────────────────────────

def normalize_access_count(series: pd.Series) -> pd.Series:
    """
    access_count sütununu [0, 1] aralığına log1p normalisation ile dönüştürür.

    log1p(x) = ln(x + 1) kullanılır; bu sayede:
      • Sıfır erişim → 0.0
      • Maksimum erişim → 1.0
      • Aşırı büyük değerler bastırılır (lineer ölçeğe göre daha adil)

    Parameters
    ----------
    series : pd.Series
        Ham access_count değerleri (int veya float).

    Returns
    -------
    pd.Series
        [0.0, 1.0] aralığında normalised değerler, aynı index ile.

    Raises
    ------
    ValueError
        Series boşsa veya tüm değerler NaN ise.
    """
    if series.dropna().empty:
        raise ValueError(
            "[risk_engine] normalize_access_count: access_count serisi boş veya "
            "tamamen NaN — normalisation yapılamaz."
        )

    log_series: pd.Series = series.apply(math.log1p)
    max_val: float = float(log_series.max())

    if max_val == 0.0:
        # Tüm varlıklar 0 erişim → hepsi 0.0 döner, bölme hatası olmaz
        return pd.Series(0.0, index=series.index, name=series.name)

    return (log_series / max_val).rename(series.name)


# ── 2. Tek satır skor hesabı ──────────────────────────────────────────────────

def compute_risk_score(
    sensitivity: float,
    norm_access: float,
    reg_criticality: float,
    mismatch: int,
) -> float:
    """
    Dört bileşenden ağırlıklı risk skoru hesaplar.

    Parameters
    ----------
    sensitivity     : float — [0, 5]   veri hassasiyet değeri
    norm_access     : float — [0, 1]   normalize edilmiş erişim yoğunluğu
    reg_criticality : float — [0, 5]   düzenleyici kritiklik değeri
    mismatch        : int   — {0, 1}   yetki uyumsuzluğu binary flag

    Returns
    -------
    float
        [0.0, 5.0] aralığında risk skoru, 4 ondalık basamak.
    """
    raw: float = (
        WEIGHTS["sensitivity"]     * sensitivity
        + WEIGHTS["access"]        * norm_access * SCORE_MAX
        + WEIGHTS["reg_criticality"] * reg_criticality
        + WEIGHTS["mismatch"]      * (mismatch * SCORE_MAX)
    )
    return round(max(SCORE_MIN, min(SCORE_MAX, raw)), 4)


# ── 3. Risk etiketi ───────────────────────────────────────────────────────────

def risk_level(score: float) -> RiskLabel:
    """
    Skoru insan-okunabilir risk etiketine dönüştürür.

    Parameters
    ----------
    score : float
        compute_risk_score() çıktısı.

    Returns
    -------
    RiskLabel
        "CRITICAL" | "HIGH" | "MEDIUM" | "LOW"
    """
    for threshold, label in THRESHOLDS:
        if score >= threshold:
            return label
    return "LOW"  # mypy için güvenli fallback


# ── 4. Tam risk tablosu ───────────────────────────────────────────────────────

def _dominant_factor(
    sensitivity: float,
    norm_access: float,
    reg_criticality: float,
    mismatch: int,
) -> str:
    """
    En yüksek ağırlıklı katkıyı yapan faktörü döndürür.
    Raporlardaki 'neden riskli?' cümlesi için kullanılır.
    """
    contributions: dict[str, float] = {
        "sensitivity":     WEIGHTS["sensitivity"]      * sensitivity,
        "access_count":    WEIGHTS["access"]           * norm_access * SCORE_MAX,
        "reg_criticality": WEIGHTS["reg_criticality"]  * reg_criticality,
        "mismatch":        WEIGHTS["mismatch"]         * mismatch * SCORE_MAX,
    }
    return max(contributions, key=contributions.__getitem__)


def _validate_asset_schema(assets: pd.DataFrame) -> None:
    missing = REQUIRED_ASSET_COLUMNS - set(assets.columns)
    if missing:
        raise ValueError(
            f"[risk_engine] sample_assets.csv içinde eksik sütun(lar): "
            f"{sorted(missing)}. "
            f"Beklenen sütunlar: {sorted(REQUIRED_ASSET_COLUMNS)}"
        )
    if assets.empty:
        raise ValueError(
            "[risk_engine] sample_assets.csv boş — en az bir satır gerekli."
        )


def build_risk_table(
    assets: pd.DataFrame,
    agg: pd.DataFrame,
) -> pd.DataFrame:
    """
    Varlık kataloğunu erişim istatistikleriyle birleştirir ve
    her varlık için risk skoru + etiket + açıklayıcı sütunlar üretir.

    Parameters
    ----------
    assets : pd.DataFrame
        sample_assets.csv içeriği.
        Zorunlu sütunlar: asset_id, asset_name, sensitivity,
                          reg_criticality, system, owner_team
    agg : pd.DataFrame
        log_parser.aggregate_access() çıktısı.
        Index: asset_id  |  Sütunlar: access_count, mismatch

    Returns
    -------
    pd.DataFrame
        Skora göre azalan sırada sıralanmış tablo. Sütunlar:
          asset_id, asset_name, system, owner_team,
          sensitivity, reg_criticality,
          access_count, mismatch,
          norm_access,        ← ara değer (açıklayıcılık için)
          score, risk_label,
          dominant_factor

    Raises
    ------
    ValueError
        Zorunlu sütun eksikse veya DataFrame boşsa.
    """
    _validate_asset_schema(assets)

    # ── Tip güvencesi ─────────────────────────────────────────────────────────
    table: pd.DataFrame = assets.copy()
    table["sensitivity"]     = pd.to_numeric(table["sensitivity"],     errors="coerce").clip(0, 5).fillna(0.0)
    table["reg_criticality"] = pd.to_numeric(table["reg_criticality"], errors="coerce").clip(0, 5).fillna(0.0)

    # ── Erişim verilerini birleştir ────────────────────────────────────────────
    # Logda hiç geçmeyen varlıklar 0 / 0 alır
    table = table.merge(
        agg.reset_index()[["asset_id", "access_count", "mismatch"]],
        on="asset_id",
        how="left",
    )
    table["access_count"] = table["access_count"].fillna(0).astype(int)
    table["mismatch"]     = table["mismatch"].fillna(0).astype(int)

    # ── Normalisation ─────────────────────────────────────────────────────────
    table["norm_access"] = normalize_access_count(table["access_count"])

    # ── Skor & etiket ─────────────────────────────────────────────────────────
    table["score"] = table.apply(
        lambda r: compute_risk_score(
            sensitivity=r["sensitivity"],
            norm_access=r["norm_access"],
            reg_criticality=r["reg_criticality"],
            mismatch=r["mismatch"],
        ),
        axis=1,
    )
    table["risk_label"] = table["score"].map(risk_level)

    # ── Dominant faktör (açıklayıcılık) ───────────────────────────────────────
    table["dominant_factor"] = table.apply(
        lambda r: _dominant_factor(
            sensitivity=r["sensitivity"],
            norm_access=r["norm_access"],
            reg_criticality=r["reg_criticality"],
            mismatch=r["mismatch"],
        ),
        axis=1,
    )

    # ── reason_hint — opsiyonel sütun, varsa taşı ────────────────────────────
    if "reason_hint" in table.columns:
        optional = ["reason_hint"]
    else:
        optional = []

    # ── Sütun sırası & sıralama ───────────────────────────────────────────────
    output_cols: list[str] = [
        "asset_id", "asset_name", "system", "owner_team",
        "sensitivity", "reg_criticality",
        "access_count", "mismatch", "norm_access",
        "score", "risk_label", "dominant_factor",
    ] + optional
    return (
        table[output_cols]
        .sort_values("score", ascending=False)
        .reset_index(drop=True)
    )
