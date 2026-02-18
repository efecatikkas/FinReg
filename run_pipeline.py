"""
src/run_pipeline.py
─────────────────────────────────────────────────────────────────────────────
Tek giriş noktası. Repo kökünden çalıştırılır:

    python -m src.run_pipeline
    # veya
    python src/run_pipeline.py

Girdi   (repo_root/data/)
───────────────────────────
  data/sample_assets.csv    — asset_id, asset_name, sensitivity,
                              reg_criticality, system, owner_team
  data/sample_sql_logs.csv  — timestamp, asset_id, user_role, action

Çıktı   (repo_root/outputs/)
─────────────────────────────
  outputs/risk_scores.csv   — tüm varlıklar, skora göre azalan
  outputs/top_risks.md      — Top-10 riskli varlık + açıklamalar
"""

import sys
from pathlib import Path

import pandas as pd

# ── Proje kökünü sys.path'e ekle (doğrudan script olarak çalıştırılınca) ──────
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.log_parser  import aggregate_access
from src.risk_engine import build_risk_table

# ── Yollar ────────────────────────────────────────────────────────────────────

DATA_DIR:    Path = _ROOT / "data"
OUTPUT_DIR:  Path = _ROOT / "outputs"

ASSETS_CSV:  Path = DATA_DIR / "sample_assets.csv"
LOGS_CSV:    Path = DATA_DIR / "sample_sql_logs.csv"

SCORES_CSV:  Path = OUTPUT_DIR / "risk_scores.csv"
TOP_MD:      Path = OUTPUT_DIR / "top_risks.md"

# ── Açıklama etiketleri ───────────────────────────────────────────────────────

_DOMINANT_LABELS: dict[str, str] = {
    "sensitivity":     "veri hassasiyeti (sensitivity)",
    "access_count":    "yüksek erişim hacmi (access_count)",
    "reg_criticality": "düzenleyici kritiklik (reg_criticality)",
    "mismatch":        "yetki uyumsuzluğu (read_only → write)",
}


# ── Yardımcılar ───────────────────────────────────────────────────────────────

def _load_csv(path: Path, label: str) -> pd.DataFrame:
    """
    CSV dosyasını okur. Dosya yoksa veya okunamıyorsa anlaşılır hata verir.
    """
    if not path.exists():
        print(f"\n  ✗ {label} bulunamadı: {path}")
        print(f"    İpucu: önce 'python make_sample_data.py' komutunu çalıştırın.")
        sys.exit(1)
    try:
        df = pd.read_csv(path)
    except Exception as exc:
        print(f"\n  ✗ {label} okunamadı: {path}\n    Hata: {exc}")
        sys.exit(1)
    return df


def _reason(row: pd.Series) -> str:
    """
    reason_hint varsa doğrudan kullanır; yoksa dominant faktörden otomatik üretir.
    Mismatch ve yüksek erişim her iki durumda da ek not olarak eklenir.
    """
    # Önce assets'ten gelen hazır gerekçeye bak
    hint = str(row.get("reason_hint", "")).strip()
    if hint and hint.lower() not in ("", "nan", "none"):
        extras: list[str] = []
        if row["mismatch"] == 1:
            extras.append("read_only ihlali tespit edildi")
        if row["access_count"] > 30:
            extras.append(f"erişim hacmi yüksek ({row['access_count']} istek)")
        suffix = "; " + ", ".join(extras) + "." if extras else "."
        return hint.rstrip(".") + suffix

    # Fallback: dominant faktörden otomatik üret
    df   = row["dominant_factor"]
    base = _DOMINANT_LABELS.get(df, df)
    val_map: dict[str, str] = {
        "sensitivity":     f"{row['sensitivity']:.2f}/5",
        "access_count":    f"{row['access_count']} istek",
        "reg_criticality": f"{row['reg_criticality']:.2f}/5",
        "mismatch":        "read_only rol write yaptı",
    }
    auto_extras: list[str] = []
    if row["mismatch"] == 1 and df != "mismatch":
        auto_extras.append("yetki uyumsuzluğu da mevcut")
    if row["access_count"] > 15 and df != "access_count":
        auto_extras.append(f"erişim hacmi yüksek ({row['access_count']} istek)")
    suffix = "; " + ", ".join(auto_extras) + "." if auto_extras else "."
    return f"Baskın etken: {base} ({val_map.get(df, '')!s}){suffix}"


# ── Adım 1: Yükle ─────────────────────────────────────────────────────────────

def step_load() -> tuple[pd.DataFrame, pd.DataFrame]:
    print("  → data/sample_assets.csv   okunuyor …")
    assets = _load_csv(ASSETS_CSV, "sample_assets.csv")
    print(f"     {len(assets)} varlık yüklendi.")

    print("  → data/sample_sql_logs.csv okunuyor …")
    logs   = _load_csv(LOGS_CSV,   "sample_sql_logs.csv")
    print(f"     {len(logs):,} log satırı yüklendi.")

    return assets, logs


# ── Adım 2: Logları işle ──────────────────────────────────────────────────────

def step_parse_logs(logs: pd.DataFrame) -> pd.DataFrame:
    print("  → Erişim metrikleri hesaplanıyor …")
    try:
        agg = aggregate_access(logs)
    except ValueError as exc:
        print(f"\n  ✗ Log parse hatası: {exc}")
        sys.exit(1)
    return agg


# ── Adım 3: Risk tablosu ──────────────────────────────────────────────────────

def step_build_scores(
    assets: pd.DataFrame,
    agg: pd.DataFrame,
) -> pd.DataFrame:
    print("  → Risk skorları hesaplanıyor …")
    try:
        table = build_risk_table(assets, agg)
    except ValueError as exc:
        print(f"\n  ✗ Risk engine hatası: {exc}")
        sys.exit(1)

    dist = table["risk_label"].value_counts()
    for lbl in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        n   = dist.get(lbl, 0)
        bar = "█" * n
        print(f"     {lbl:8s} {n:3d}  {bar}")
    return table


# ── Adım 4a: risk_scores.csv ──────────────────────────────────────────────────

def step_write_csv(table: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # norm_access ara değerini çıktıdan çıkar (kullanıcı için gereksiz)
    export_cols: list[str] = [
        "asset_id", "asset_name", "system", "owner_team",
        "sensitivity", "reg_criticality",
        "access_count", "mismatch",
        "score", "risk_label",
    ]
    table[export_cols].to_csv(SCORES_CSV, index=False)
    print(f"  → {SCORES_CSV.relative_to(_ROOT)}  ({len(table)} satır, {len(export_cols)} sütun)")


# ── Adım 4b: top_risks.md ─────────────────────────────────────────────────────

def step_write_markdown(table: pd.DataFrame, top_n: int = 10) -> None:
    top = table.head(top_n).copy()
    top["reason"] = top.apply(_reason, axis=1)

    avg_score = table["score"].mean()
    n_mismatch = int(table["mismatch"].sum())

    lines: list[str] = [
        "# FinReg Insight — Top-10 Riskli Veri Varlığı",
        "",
        "> ⚠️ Sentetik verilerle üretilmiştir. Gerçek müşteri verisi içermez.",
        "",
        "## Özet",
        "",
        f"| Metrik | Değer |",
        f"|--------|-------|",
        f"| Toplam varlık | {len(table)} |",
        f"| Ortalama skor | {avg_score:.4f} / 5.00 |",
        f"| Yetki uyumsuzluğu olan varlık | {n_mismatch} |",
    ]

    for lbl in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        n = int((table["risk_label"] == lbl).sum())
        lines.append(f"| {lbl} | {n} |")

    lines += [
        "",
        "## Özet Tablo",
        "",
        "| # | Asset | Sistem | Takım | Skor | Etiket | Mismatch |",
        "|---|-------|--------|-------|------|--------|----------|",
    ]
    for i, row in top.iterrows():
        mis = "🔴 Evet" if row["mismatch"] else "✅ Hayır"
        lines.append(
            f"| {i+1} | `{row['asset_name']}` | {row['system']} | {row['owner_team']}"
            f" | **{row['score']:.4f}** | {row['risk_label']} | {mis} |"
        )

    lines += ["", "## Detaylı Açıklamalar", ""]
    for i, row in top.iterrows():
        mis_str = "Evet" if row["mismatch"] else "Hayır"
        lines += [
            f"### {i+1}. `{row['asset_name']}` — Skor: {row['score']:.4f} · {row['risk_label']}",
            "",
            f"- **Asset ID:** `{row['asset_id']}`",
            f"- **Sistem:** {row['system']}  |  **Takım:** {row['owner_team']}",
            f"- **Hassasiyet:** {row['sensitivity']:.2f}/5  |  "
              f"**Reg. Kritiklik:** {row['reg_criticality']:.2f}/5",
            f"- **Erişim Sayısı:** {row['access_count']}  |  "
              f"**Yetki Uyumsuzluğu:** {mis_str}",
            f"- **Neden riskli?** {row['reason']}",
            "",
        ]

    lines += [
        "---",
        "## Skor Formülü",
        "",
        "```",
        "score = 0.4 × sensitivity",
        "      + 0.3 × (log1p(access_count) / log1p(max_access)) × 5",
        "      + 0.2 × reg_criticality",
        "      + 0.1 × (mismatch × 5)",
        "```",
        "",
        "| Etiket | Eşik |",
        "|--------|------|",
        "| 🔴 CRITICAL | ≥ 4.0 |",
        "| 🟠 HIGH | ≥ 3.0 |",
        "| 🟡 MEDIUM | ≥ 2.0 |",
        "| 🟢 LOW | < 2.0 |",
        "",
        "*FinReg Insight — otomatik üretim*",
    ]

    TOP_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"  → {TOP_MD.relative_to(_ROOT)}  (Top-{top_n} detaylı rapor)")


# ── Özet ──────────────────────────────────────────────────────────────────────

def _print_summary(table: pd.DataFrame) -> None:
    dist = table["risk_label"].value_counts()
    print()
    print("  ┌─────────────────────────────────┐")
    print("  │  ÖZET                           │")
    print("  ├─────────────────────────────────┤")
    print(f"  │  Toplam varlık   : {len(table):<13} │")
    print(f"  │  Ortalama skor   : {table['score'].mean():<13.4f} │")
    for lbl in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        print(f"  │  {lbl:<16}  : {dist.get(lbl, 0):<13} │")
    print("  └─────────────────────────────────┘")


# ── Ana akış ──────────────────────────────────────────────────────────────────

def main() -> None:
    print("""
╔══════════════════════════════════════════════════════╗
║  FinReg Insight  •  MVP Pipeline v2                  ║
║  src/run_pipeline.py                                 ║
╚══════════════════════════════════════════════════════╝
""")

    # Adım 1 — Yükleme
    print("━" * 54)
    print("ADIM 1/4  Girdi dosyaları yükleniyor …")
    print("━" * 54)
    assets, logs = step_load()

    # Adım 2 — Log parse
    print()
    print("━" * 54)
    print("ADIM 2/4  SQL logları işleniyor …")
    print("━" * 54)
    agg = step_parse_logs(logs)

    # Adım 3 — Skorlama
    print()
    print("━" * 54)
    print("ADIM 3/4  Risk skorları hesaplanıyor …")
    print("━" * 54)
    table = step_build_scores(assets, agg)

    # Adım 4 — Çıktı
    print()
    print("━" * 54)
    print("ADIM 4/4  Çıktılar yazılıyor …")
    print("━" * 54)
    step_write_csv(table)
    step_write_markdown(table)

    _print_summary(table)
    print("\n  ✅  Pipeline tamamlandı.\n")


if __name__ == "__main__":
    main()
