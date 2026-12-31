"""
================================================================================
AutoScope — Exploratory Data Analysis of the Indian Used-Car Market
================================================================================
Subtitle : Discovering Trends, Pricing Patterns, Vehicle Characteristics and
           Data Quality Through Exploratory Data Analysis.
Author   : Saravanan
Batch    : [Insert Batch]
Category : Python / Data Analytics / Exploratory Data Analysis (EDA-Only)
Dataset  : Vehicle Dataset from CarDekho ("Car details v3.csv")
           Original publisher: Nehal Birla (Kaggle, ODbL license)
           Public CSV mirror : https://raw.githubusercontent.com/Rishabh-Gup12/
                               Car-price-Prediction/main/Car%20details%20v3.csv

Deliverables produced:
  - Saravanan_Cars_EDA_Report.pdf (7-page academic EDA report)
  - Full console summary of every analysis stage

Temporary downloads and intermediate chart PNGs are stored outside the
submission directory (system temp folder) and cleaned up automatically.
No machine-learning model is built or trained in this project.
================================================================================
"""

# ==============================================================================
# SECTION 1: PROJECT INTRODUCTION AND CONFIGURATION
# ==============================================================================

from __future__ import annotations

import argparse
import atexit
import contextlib
import html
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple


CLI_NAME = "AUTOSCOPE"
CLI_TAGLINE = "Automobile Data Analytics Engine"
CLI_VERSION = "1.0"

PROJECT_TITLE = "AutoScope — Exploratory Data Analysis of the Indian Used-Car Market"
PROJECT_SHORT_TITLE = "AutoScope: Indian Used-Car Market EDA"
PROJECT_SUBTITLE = (
    "Discovering Trends, Pricing Patterns, Vehicle Characteristics and "
    "Data Quality Through Exploratory Data Analysis."
)
STUDENT_NAME = "Saravanan"
BATCH_LABEL = "[November 2026 Batch]"
PROJECT_CATEGORY = "Python / Data Analytics / Exploratory Data Analysis"

DATASET_NAME = "Vehicle Dataset from CarDekho (Car details v3.csv)"
DATASET_ORIGINAL_SOURCE = "CarDekho listings via Kaggle (compiled by Nehal Birla)"
DATASET_KAGGLE_REF = "https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho"
DATASET_LICENSE = "Database: Open Database License (ODbL)"
DATASET_URL = (
    "https://raw.githubusercontent.com/Rishabh-Gup12/"
    "Car-price-Prediction/main/Car%20details%20v3.csv"
)
DATASET_MIRROR_NOTE = "Public GitHub raw mirror (Rishabh-Gup12/Car-price-Prediction)"
PRICE_CURRENCY_NOTE = (
    "Indian Rupees (INR / ₹), raw integer values confirmed by Kaggle dataset "
    "documentation (1 Lakh = ₹1,00,000; 1 Crore = ₹1,00,00,000)."
)
ACCESS_DATE_UTC = datetime.now(timezone.utc).strftime("%d %B %Y")
REPORT_DATE_STR = datetime.now().strftime("%d %B %Y")

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent if SCRIPT_DIR.name == "analysis" else SCRIPT_DIR
REPORT_FILENAME = "Saravanan_Cars_EDA_Report.pdf"
DEFAULT_REPORT_PATH = (
    REPO_ROOT / "reports" / REPORT_FILENAME
    if SCRIPT_DIR.name == "analysis" or (REPO_ROOT / "reports").is_dir()
    else SCRIPT_DIR / REPORT_FILENAME
)
DEFAULT_WEB_SUMMARY_PATH = REPO_ROOT / "web" / "lib" / "generated" / "autoscope-summary.json"
DEFAULT_WEB_RECORDS_PATH = REPO_ROOT / "web" / "public" / "data" / "records.json"
DEFAULT_WEB_PDF_COPY_PATH = REPO_ROOT / "web" / "public" / REPORT_FILENAME
TEMP_CACHE_DIR = Path(tempfile.gettempdir()) / "autoscope_eda_cache"
CACHED_CSV_PATH = TEMP_CACHE_DIR / "car_details_v3.csv"

# Minimum sample size when ranking brands by typical selling price
MIN_BRAND_SAMPLE_FOR_RANKING = 15

# Multi-word brand corrections verified from the dataset's 'name' field
BRAND_NORMALIZATION_MAP = {
    "Land": "Land Rover",
    "Ashok": "Ashok Leyland",
    "Force": "Force Motors",
}

# Report & visual palette (Academic Navy / Steel Blue / Teal / Muted Amber)
PALETTE = {
    "navy": "#0F2744",
    "navy_mid": "#1B3B63",
    "blue": "#1D5B8C",
    "blue_light": "#4A89AA",
    "teal": "#1F7A8C",
    "teal_soft": "#63A4B3",
    "amber": "#D97706",
    "amber_dark": "#B45309",
    "crimson": "#B91C1C",
    "slate": "#1E293B",
    "gray_text": "#475569",
    "muted": "#64748B",
    "surface": "#F1F5F9",
    "surface_blue": "#EFF6FF",
    "surface_amber": "#FFFBEB",
    "border": "#CBD5E1",
    "white": "#FFFFFF",
}


# ==============================================================================
# SECTION 2: IMPORTS AND DEPENDENCY CHECKS
# ==============================================================================

REQUIRED_PACKAGES = {
    "pandas": "pandas",
    "numpy": "numpy",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "reportlab": "reportlab",
}


def ensure_dependencies(auto_install: bool = False) -> None:
    """Verify required third-party packages exist; optionally install them."""
    missing = [
        pip_name
        for import_name, pip_name in REQUIRED_PACKAGES.items()
        if importlib.util.find_spec(import_name) is None
    ]
    if not missing:
        return
    if auto_install:
        print(f"[INFO] Installing missing packages: {', '.join(missing)}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])
    else:
        raise ImportError(
            f"Missing required packages: {', '.join(missing)}. "
            f"Install with: pip install {' '.join(missing)}"
        )


ensure_dependencies(auto_install=False)

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import seaborn as sns

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image as RLImage,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def _enable_windows_ansi() -> bool:
    """Enable ANSI Virtual Terminal escape sequences on Windows consoles safely."""
    if os.name != "nt":
        return True
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        if handle in (0, -1):
            return False
        mode = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        return bool(kernel32.SetConsoleMode(handle, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING))
    except Exception:
        return False


def _detect_unicode_support() -> bool:
    """Check whether stdout encoding can safely render Unicode box/currency glyphs."""
    enc = (getattr(sys.stdout, "encoding", None) or "").lower()
    if "utf" not in enc:
        return False
    try:
        "╭─╮│╰╯₹ρ✓•→".encode(enc)
        return True
    except Exception:
        return False


def _detect_color_support(force_disable: bool = False) -> bool:
    """Respect NO_COLOR, FORCE_COLOR, TERM=dumb, TTY status, and Windows VT support."""
    if force_disable or os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("FORCE_COLOR", "").strip() not in ("", "0"):
        return True
    if os.environ.get("TERM", "").lower() == "dumb":
        return False
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False
    return _enable_windows_ansi()


class TerminalUI:
    """Lightweight stdlib ANSI styling + Unicode/ASCII fallback helper."""

    def __init__(self, force_no_color: bool = False) -> None:
        self.use_color = _detect_color_support(force_disable=force_no_color)
        self.use_unicode = _detect_unicode_support()
        # Subtle developer-tool palette (safe on dark terminals)
        self.RESET = "\033[0m" if self.use_color else ""
        self.BOLD = "\033[1m" if self.use_color else ""
        self.DIM = "\033[2m" if self.use_color else ""
        self.CYAN = "\033[96m" if self.use_color else ""
        self.BLUE = "\033[94m" if self.use_color else ""
        self.GREEN = "\033[92m" if self.use_color else ""
        self.YELLOW = "\033[93m" if self.use_color else ""
        self.RED = "\033[91m" if self.use_color else ""
        self.WHITE = "\033[97m" if self.use_color else ""
        # Box-drawing & status glyphs with clean ASCII fallback
        if self.use_unicode:
            self.tl, self.tr, self.bl, self.br = "╭", "╮", "╰", "╯"
            self.h, self.v = "─", "│"
            self.ml, self.mr = "├", "┤"
            self.sep_heavy = "━"
            self.bullet = "•"
            self.arrow = "›"
            self.ok = "✓"
            self.warn = "!"
            self.err = "✗"
            self.info = "i"
            self.bar_fill, self.bar_empty = "█", "░"
        else:
            self.tl, self.tr, self.bl, self.br = "+", "+", "+", "+"
            self.h, self.v = "-", "|"
            self.ml, self.mr = "+", "+"
            self.sep_heavy = "="
            self.bullet = "*"
            self.arrow = ">"
            self.ok = "OK"
            self.warn = "!"
            self.err = "X"
            self.info = "i"
            self.bar_fill, self.bar_empty = "#", "-"

    def style(self, text: object, *codes: str) -> str:
        s = self.safe_text(str(text))
        if not self.use_color or not codes:
            return s
        return f"{''.join(codes)}{s}{self.RESET}"

    def safe_text(self, text: str) -> str:
        """Convert non-ASCII symbols gracefully when stdout is not UTF-8."""
        if self.use_unicode:
            return text
        replacements = {
            "₹": "Rs.",
            "ρ": "rho",
            "×": "x",
            "–": "-",
            "—": "--",
            "→": "->",
            "≥": ">=",
            "≤": "<=",
            "•": "*",
            "·": "|",
            "…": "...",
            "✓": "[OK]",
            "✗": "[X]",
            "’": "'",
            "‘": "'",
        }
        for src, dst in replacements.items():
            text = text.replace(src, dst)
        return text.encode("ascii", errors="replace").decode("ascii")

    def configure(self, force_no_color: bool = False) -> None:
        self.__init__(force_no_color=force_no_color)

    def width(self, default: int = 78) -> int:
        try:
            cols = shutil.get_terminal_size(fallback=(default, 24)).columns
            return max(68, min(cols, 96))
        except Exception:
            return default


UI = TerminalUI()


def print_banner(title: Optional[str] = None) -> None:
    """
    Print either:
      - The branded AutoScope CLI banner (when title is None), or
      - A sleek section divider header (when title is provided by EDA stages).
    """
    w = 78
    if title is None:
        inner = w - 2
        top = UI.style(f"{UI.tl}{UI.h * inner}{UI.tr}", UI.DIM, UI.CYAN)
        bot = UI.style(f"{UI.bl}{UI.h * inner}{UI.br}", UI.DIM, UI.CYAN)
        mid = UI.style(f"{UI.ml}{UI.h * inner}{UI.mr}", UI.DIM, UI.CYAN)

        def box_line(raw: str, styled: str) -> str:
            pad = max(0, inner - len(raw))
            return f"{UI.style(UI.v, UI.DIM, UI.CYAN)}{styled}{' ' * pad}{UI.style(UI.v, UI.DIM, UI.CYAN)}"

        t_raw = f"  {CLI_NAME}"
        sub_raw = f"  {CLI_TAGLINE}"
        ver_raw = f"  Version {CLI_VERSION}  {UI.bullet}  EDA-Only  {UI.bullet}  No ML Model"
        meta_raw = f"  Dataset: CarDekho (INR)  {UI.bullet}  Author: {STUDENT_NAME}"

        print()
        print(top)
        print(box_line(t_raw, f"  {UI.style(CLI_NAME, UI.BOLD, UI.CYAN)}"))
        print(box_line(sub_raw, f"  {UI.style(CLI_TAGLINE, UI.BOLD, UI.WHITE)}"))
        print(box_line(ver_raw, f"  {UI.style(ver_raw.strip(), UI.DIM)}"))
        print(mid)
        print(box_line(meta_raw, f"  {UI.style(meta_raw.strip(), UI.DIM)}"))
        print(bot)
        return

    safe_t = UI.safe_text(title)
    bar = UI.style(UI.h * w, UI.DIM, UI.CYAN)
    print(f"\n{bar}\n{UI.style(safe_t, UI.BOLD, UI.WHITE)}\n{bar}")


def format_inr_lakhs(amount_inr: float, decimals: int = 2) -> str:
    """Format an INR amount into Lakhs (₹X.XX L) or Crores (₹X.XX Cr)."""
    if pd.isna(amount_inr):
        return "N/A"
    lakhs = float(amount_inr) / 100_000.0
    if abs(lakhs) >= 100.0:
        return f"₹{lakhs / 100.0:.2f} Cr"
    return f"₹{lakhs:.{decimals}f} L"


def format_inr_short(amount_inr: float) -> str:
    """Compact Indian-unit string without decimals where clean."""
    if pd.isna(amount_inr):
        return "N/A"
    val = float(amount_inr)
    if val >= 10_000_000:
        return f"₹{val / 10_000_000:.2f} Cr"
    if val >= 100_000:
        return f"₹{val / 100_000:.2f} L"
    return f"₹{val:,.0f}"


def esc(text: object) -> str:
    """Escape XML-reserved characters for safe ReportLab Paragraph markup."""
    return html.escape(str(text), quote=False)


# Container for passing verified metrics cleanly across pipeline stages
@dataclass
class AnalysisResults:
    csv_source_used: str = ""
    raw_shape: Tuple[int, int] = (0, 0)
    clean_shape: Tuple[int, int] = (0, 0)
    reference_year: int = 2020
    num_cols_raw: List[str] = field(default_factory=list)
    cat_cols_raw: List[str] = field(default_factory=list)
    num_cols_clean: List[str] = field(default_factory=list)
    cat_cols_clean: List[str] = field(default_factory=list)
    missing_audit: pd.DataFrame = field(default_factory=pd.DataFrame)
    cleaning_log: List[Tuple[str, str, str]] = field(default_factory=list)
    duplicate_count_raw: int = 0
    duplicate_pct_raw: float = 0.0
    dup_excl_price_raw: int = 0
    rows_with_any_missing_raw: int = 0
    rows_with_any_missing_dedup: int = 0
    rows_with_any_missing_clean_core: int = 0
    whitespace_issues: Dict[str, int] = field(default_factory=dict)
    mileage_units_raw: Dict[str, int] = field(default_factory=dict)
    invalid_mileage_zero_dedup: int = 0
    invalid_power_zero_dedup: int = 0
    invalid_power_blank_dedup: int = 0
    numeric_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    mileage_kmkg_stats: Dict[str, float] = field(default_factory=dict)
    categorical_stats: Dict[str, pd.DataFrame] = field(default_factory=dict)
    top_brands: pd.DataFrame = field(default_factory=pd.DataFrame)
    brand_price_ranked: pd.DataFrame = field(default_factory=pd.DataFrame)
    brand_price_excluded: pd.DataFrame = field(default_factory=pd.DataFrame)
    fuel_price_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    trans_price_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    owner_price_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    seller_price_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    age_cohort_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    brand_trans_crosstab: pd.DataFrame = field(default_factory=pd.DataFrame)
    pearson_corr: pd.DataFrame = field(default_factory=pd.DataFrame)
    spearman_corr: pd.DataFrame = field(default_factory=pd.DataFrame)
    outlier_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    flagged_anomalies: pd.DataFrame = field(default_factory=pd.DataFrame)
    chart_paths: Dict[str, Path] = field(default_factory=dict)
    chart_meta: List[Tuple[str, str, str]] = field(default_factory=list)
    chart_observations: Dict[str, str] = field(default_factory=dict)
    insights: List[Tuple[str, str, str]] = field(default_factory=list)
    sample_records: pd.DataFrame = field(default_factory=pd.DataFrame)
    extra_metrics: Dict[str, object] = field(default_factory=dict)


# ==============================================================================
# SECTION 3: DATASET ACQUISITION
# ==============================================================================

def acquire_dataset(local_csv: Optional[str] = None, force_refresh: bool = False) -> Tuple[Path, str]:
    """
    Obtain the dataset CSV from either:
      1. A user-supplied local CSV fallback (--csv),
      2. The cached download in the system temp directory, or
      3. The documented public GitHub raw URL.
    """
    print_banner("SECTION 3: DATASET ACQUISITION")

    if local_csv:
        local_path = Path(local_csv).expanduser().resolve()
        if not local_path.is_file():
            raise FileNotFoundError(f"Provided local CSV not found: {local_path}")
        print(f"Using local fallback CSV: {local_path}")
        return local_path, f"Local CSV fallback ({local_path.name})"

    TEMP_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    if CACHED_CSV_PATH.is_file() and CACHED_CSV_PATH.stat().st_size > 10_000 and not force_refresh:
        size_kb = CACHED_CSV_PATH.stat().st_size / 1024.0
        print(f"Using cached dataset in temp dir: {CACHED_CSV_PATH} ({size_kb:,.1f} KB)")
        return CACHED_CSV_PATH, f"Public URL (cached in temp dir; {size_kb:,.1f} KB)"

    print(f"Downloading dataset from:\n  {DATASET_URL}")
    req = urllib.request.Request(
        DATASET_URL,
        headers={"User-Agent": "AutoScope-EDA-Academic-Project/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw_bytes = resp.read()
        if len(raw_bytes) < 10_000:
            raise ValueError(f"Downloaded file unexpectedly small ({len(raw_bytes)} bytes).")
        CACHED_CSV_PATH.write_bytes(raw_bytes)
        size_kb = len(raw_bytes) / 1024.0
        print(f"Download succeeded ({size_kb:,.1f} KB) -> cached at {CACHED_CSV_PATH}")
        return CACHED_CSV_PATH, f"Downloaded directly from public URL ({size_kb:,.1f} KB)"
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        if CACHED_CSV_PATH.is_file() and CACHED_CSV_PATH.stat().st_size > 10_000:
            print(f"[WARN] Network download failed ({exc}); using existing temp cache.")
            return CACHED_CSV_PATH, "Existing temp cache (download fallback)"
        raise RuntimeError(
            f"Unable to download dataset from {DATASET_URL}. "
            f"Reason: {exc}. Re-run with --csv <path_to_local_csv>."
        ) from exc


def load_raw_dataset(csv_path: Path) -> pd.DataFrame:
    """Load the CSV file with UTF-8 encoding and fallback handling."""
    try:
        df = pd.read_csv(csv_path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(csv_path, encoding="latin-1")
    if df.empty:
        raise ValueError("Loaded dataset contains zero rows.")
    return df


# ==============================================================================
# SECTION 4: INITIAL DATASET INSPECTION
# ==============================================================================

def inspect_raw_dataset(df_raw: pd.DataFrame, results: AnalysisResults) -> None:
    """Inspect dimensions, columns, data types, sample rows, and variable kinds."""
    print_banner("SECTION 4: INITIAL DATASET INSPECTION")

    results.raw_shape = df_raw.shape
    results.num_cols_raw = list(df_raw.select_dtypes(include=["number"]).columns)
    results.cat_cols_raw = [c for c in df_raw.columns if c not in results.num_cols_raw]
    results.sample_records = df_raw.head(5).copy()

    print(f"Raw dataset dimensions : {df_raw.shape[0]:,} rows x {df_raw.shape[1]} columns")
    print(f"Numerical columns (raw): {results.num_cols_raw}")
    print(f"Object/String cols (raw): {results.cat_cols_raw}")
    print("\nColumn data types:")
    for col in df_raw.columns:
        print(f"  - {col:<16} dtype={str(df_raw[col].dtype):<10} nunique={df_raw[col].nunique(dropna=True):>5}")

    print("\nFirst 5 sample records:")
    with pd.option_context("display.max_columns", 15, "display.width", 140):
        print(df_raw.head(5).to_string())


# ==============================================================================
# SECTION 5: DATA QUALITY ASSESSMENT
# ==============================================================================

def assess_data_quality(df_raw: pd.DataFrame, results: AnalysisResults) -> None:
    """Run comprehensive quality checks prior to cleaning."""
    print_banner("SECTION 5: DATA QUALITY ASSESSMENT")

    n_raw = len(df_raw)
    results.duplicate_count_raw = int(df_raw.duplicated().sum())
    results.duplicate_pct_raw = (results.duplicate_count_raw / n_raw) * 100.0
    non_price_cols = [c for c in df_raw.columns if c != "selling_price"]
    results.dup_excl_price_raw = int(df_raw.duplicated(subset=non_price_cols).sum())
    results.rows_with_any_missing_raw = int(df_raw.isna().any(axis=1).sum())

    df_dedup = df_raw.drop_duplicates()
    results.rows_with_any_missing_dedup = int(df_dedup.isna().any(axis=1).sum())

    # Detect whitespace padding on string columns
    ws_issues: Dict[str, int] = {}
    for col in results.cat_cols_raw:
        non_null = df_raw[col].dropna().astype(str)
        n_ws = int((non_null != non_null.str.strip()).sum())
        if n_ws > 0:
            ws_issues[col] = n_ws
    results.whitespace_issues = ws_issues

    # Mileage units check
    m_units = (
        df_raw["mileage"].dropna().astype(str).str.extract(r"([A-Za-z/]+)\s*$")[0].fillna("UNKNOWN")
    )
    results.mileage_units_raw = m_units.value_counts().to_dict()

    # Check invalid zeros / empty-unit placeholders after deduplication
    m_num_dedup = pd.to_numeric(
        df_dedup["mileage"].astype(str).str.extract(r"^\s*([0-9]*\.?[0-9]+)")[0],
        errors="coerce",
    )
    p_str_dedup = df_dedup["max_power"].dropna().astype(str).str.strip()
    p_num_dedup = pd.to_numeric(
        df_dedup["max_power"].astype(str).str.extract(r"^\s*([0-9]*\.?[0-9]+)")[0],
        errors="coerce",
    )
    results.invalid_mileage_zero_dedup = int((m_num_dedup == 0).sum())
    results.invalid_power_zero_dedup = int((p_num_dedup == 0).sum())
    results.invalid_power_blank_dedup = int((p_str_dedup.isin(["bhp", "", "?", "-", "N/A", "NA"])).sum())

    # Build column-by-column audit table
    audit_rows = []
    for col in df_raw.columns:
        raw_miss = int(df_raw[col].isna().sum())
        dedup_miss = int(df_dedup[col].isna().sum())
        raw_pct = (raw_miss / n_raw) * 100.0
        dedup_pct = (dedup_miss / len(df_dedup)) * 100.0

        invalid_note = "None detected"
        action = "Retained as-is"
        if col == "name":
            invalid_note = "Multi-word brands (Land/Ashok/Force)"
            action = "Extract & normalize brand"
        elif col == "km_driven":
            invalid_note = (
                f"Min={df_dedup[col].min():,} km; "
                f"Max={df_dedup[col].max():,} km"
            )
            action = "Flag extremes; retain"
        elif col == "mileage":
            invalid_note = (
                f"{results.invalid_mileage_zero_dedup} zero vals; "
                f"mixed units (kmpl & km/kg)"
            )
            action = "Parse numeric + unit; 0→NaN"
        elif col == "engine":
            invalid_note = "Unit text ('CC') embedded"
            action = "Extract float (CC)"
        elif col == "max_power":
            invalid_note = (
                f"{results.invalid_power_zero_dedup} zero vals; "
                f"{results.invalid_power_blank_dedup} blank 'bhp'"
            )
            action = "Extract float; invalid→NaN"
        elif col == "torque":
            n_ws = ws_issues.get("torque", 0)
            invalid_note = f"Mixed Nm/kgm text; {n_ws} ws rows"
            action = "Strip ws; retain text"
        elif col == "seats":
            invalid_note = "Float dtype; 2-seat pickups & 14-seat van"
            action = "Convert Int64; retain valid"
        elif col in ws_issues:
            invalid_note = f"{ws_issues[col]} leading/trailing ws"
            action = "Strip whitespace"

        audit_rows.append(
            {
                "Column": col,
                "Raw Missing": raw_miss,
                "Raw %": raw_pct,
                "Post-Dedup Missing": dedup_miss,
                "Post-Dedup %": dedup_pct,
                "Issues Found": invalid_note,
                "Action": action,
            }
        )
    results.missing_audit = pd.DataFrame(audit_rows)

    print(f"Exact duplicate rows (raw)               : {results.duplicate_count_raw:,} ({results.duplicate_pct_raw:.2f}%)")
    print(f"Duplicates ignoring selling_price        : {results.dup_excl_price_raw:,}")
    print(f"Rows with >=1 missing value (raw)        : {results.rows_with_any_missing_raw:,}")
    print(f"Rows with >=1 missing value (post-dedup) : {results.rows_with_any_missing_dedup:,}")
    print(f"Whitespace-padded columns                : {ws_issues}")
    print(f"Mileage units in raw data                : {results.mileage_units_raw}")
    print(f"Post-dedup mileage == 0.0                : {results.invalid_mileage_zero_dedup}")
    print(f"Post-dedup max_power == 0                : {results.invalid_power_zero_dedup}")
    print(f"Post-dedup max_power placeholder ('bhp') : {results.invalid_power_blank_dedup}")
    print("\nMissing-value & issue audit:")
    print(results.missing_audit.to_string(index=False))

    # Check categorical label consistency
    print("\nCategorical unique counts:")
    for col in ["fuel", "seller_type", "transmission", "owner"]:
        vals = sorted(df_raw[col].dropna().unique().tolist())
        print(f"  {col:<14} ({len(vals)}): {vals}")


# ==============================================================================
# SECTION 6: DATA CLEANING
# ==============================================================================

def clean_dataset(df_raw: pd.DataFrame, results: AnalysisResults) -> pd.DataFrame:
    """
    Create a cleaned copy of df_raw while preserving df_raw untouched.
    Adds derived analytical columns:
      - brand (normalized manufacturer name)
      - vehicle_age (reference_year - year; snapshot anchored to max year)
      - selling_price_lakhs (selling_price / 100,000)
      - mileage_value & mileage_unit (parsed cleanly; kmpl vs km/kg preserved)
      - mileage_kmpl (liquid-fuel kmpl only; NaN for CNG/LPG km/kg)
      - engine_cc (numeric engine displacement in CC)
      - max_power_bhp (numeric horsepower; invalid 0 & 'bhp' -> NaN)
    """
    print_banner("SECTION 6: DATA CLEANING")

    df = df_raw.copy()
    log: List[Tuple[str, str, str]] = []

    # Step 6.1: Standardize whitespace across string columns (before dedup so near-dups surface)
    ws_fixed_total = 0
    for col in results.cat_cols_raw:
        mask_nn = df[col].notna()
        cleaned_s = df.loc[mask_nn, col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
        ws_fixed_total += int((df.loc[mask_nn, col].astype(str) != cleaned_s).sum())
        df.loc[mask_nn, col] = cleaned_s
        # Treat pure placeholder tokens as missing
        placeholder_mask = df[col].isin(["", "?", "-", "N/A", "NA", "null", "None"])
        if placeholder_mask.any():
            df.loc[placeholder_mask, col] = np.nan

    log.append(
        (
            "Strip whitespace & collapse internal spaces",
            f"{ws_fixed_total} cells standardized",
            "Removes trailing spaces (e.g., 17 torque rows) and standardizes text.",
        )
    )

    # Step 6.2: Remove exact duplicate records
    n_before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    n_removed = n_before - len(df)
    log.append(
        (
            "Drop exact duplicate rows",
            f"{n_removed:,} rows removed ({(n_removed / n_before) * 100:.2f}%)",
            "Prevents repeated scraped listings from distorting counts, medians, and correlations.",
        )
    )

    # Step 6.3: Extract & normalize vehicle brand
    raw_first_token = df["name"].astype(str).str.split().str[0]
    n_brand_mapped = int(raw_first_token.isin(BRAND_NORMALIZATION_MAP.keys()).sum())
    df["brand"] = raw_first_token.replace(BRAND_NORMALIZATION_MAP)
    log.append(
        (
            "Extract & normalize 'brand' from 'name'",
            f"{len(df):,} rows; {n_brand_mapped} multi-word fixes",
            "Corrects truncated tokens ('Land'→'Land Rover', 'Ashok'→'Ashok Leyland', 'Force'→'Force Motors').",
        )
    )

    # Step 6.4: Parse 'mileage' preserving unit distinction (kmpl vs km/kg)
    mileage_str = df["mileage"].astype("string")
    df["mileage_value"] = pd.to_numeric(
        mileage_str.str.extract(r"^([0-9]*\.?[0-9]+)", expand=False), errors="coerce"
    )
    df["mileage_unit"] = mileage_str.str.extract(r"([A-Za-z/]+)$", expand=False)
    zero_mileage_mask = df["mileage_value"] == 0
    n_zero_mileage = int(zero_mileage_mask.sum())
    df.loc[zero_mileage_mask, "mileage_value"] = np.nan
    # Keep liquid-fuel kmpl strictly separate so km/kg (CNG/LPG) is never conflated
    is_kmpl = df["mileage_unit"].eq("kmpl").fillna(False).to_numpy(dtype=bool)
    df["mileage_kmpl"] = np.where(is_kmpl, df["mileage_value"].to_numpy(dtype=float), np.nan)
    n_kmkg = int(df["mileage_unit"].eq("km/kg").fillna(False).sum())
    log.append(
        (
            "Parse 'mileage' + separate units",
            f"{n_zero_mileage} zeros→NaN; {n_kmkg} km/kg flagged",
            "Zero fuel efficiency is invalid. Separating km/kg avoids equating gas mass efficiency with kmpl.",
        )
    )

    # Step 6.5: Parse 'engine' (CC) -> numeric float
    engine_str = df["engine"].astype("string")
    df["engine_cc"] = pd.to_numeric(
        engine_str.str.extract(r"^([0-9]*\.?[0-9]+)", expand=False), errors="coerce"
    )
    log.append(
        (
            "Parse 'engine' string to numeric engine_cc",
            f"{int(df['engine_cc'].notna().sum()):,} valid values",
            "Strips 'CC' suffix to enable quantitative analysis and correlation.",
        )
    )

    # Step 6.6: Parse 'max_power' (bhp) -> numeric float, converting 0 & 'bhp' to NaN
    power_str = df["max_power"].astype("string")
    power_num = pd.to_numeric(
        power_str.str.extract(r"^([0-9]*\.?[0-9]+)", expand=False), errors="coerce"
    )
    n_blank_bhp = int((power_str.str.strip() == "bhp").sum())
    n_zero_pwr = int((power_num == 0).sum())
    power_num = power_num.mask(power_num <= 0, np.nan)
    df["max_power_bhp"] = power_num
    log.append(
        (
            "Parse 'max_power' to max_power_bhp",
            f"{n_zero_pwr} zeros + {n_blank_bhp} blank 'bhp'→NaN",
            "Zero or unit-only horsepower values are invalid and converted to NaN.",
        )
    )

    # Step 6.7: Convert 'seats' to nullable integer Int64
    df["seats"] = pd.to_numeric(df["seats"], errors="coerce").astype("Int64")

    # Step 6.8: Retain missing-spec rows (no artificial imputation) & engineer analytical fields
    results.reference_year = int(df["year"].max())
    df["vehicle_age"] = results.reference_year - df["year"]
    df["selling_price_lakhs"] = df["selling_price"] / 100_000.0

    # Derive simple flag column for extreme odometer entries (retained, not deleted)
    df["km_anomaly_flag"] = (df["km_driven"] < 100) | (df["km_driven"] > 500_000)
    n_km_flagged = int(df["km_anomaly_flag"].sum())

    # Record missing-row count after invalid zeros converted to NaN
    core_spec_cols = ["mileage_value", "engine_cc", "max_power_bhp", "seats", "torque"]
    results.rows_with_any_missing_clean_core = int(df[core_spec_cols].isna().any(axis=1).sum())

    log.append(
        (
            "Retain missing-spec rows (no imputation)",
            f"{results.rows_with_any_missing_clean_core:,} rows kept with NaN specs",
            "Avoids fabricating mechanical specs or shrinking variance; pairwise-complete n reported.",
        )
    )
    log.append(
        (
            "Engineer 'vehicle_age' & 'selling_price_lakhs'",
            f"{len(df):,} rows (anchor year={results.reference_year})",
            "Snapshot-anchored age avoids distorting 2020-era INR prices; Lakhs aid readability.",
        )
    )
    log.append(
        (
            "Retain & flag statistical/odometer extremes",
            f"{n_km_flagged} km anomalies + valid vans/luxury cars",
            "Preserves authentic extremes (e.g., ₹1 Cr Volvo, 14-seat Winger); flags probable entry errors.",
        )
    )

    results.cleaning_log = log
    results.clean_shape = df.shape
    results.num_cols_clean = [
        "selling_price",
        "selling_price_lakhs",
        "year",
        "vehicle_age",
        "km_driven",
        "mileage_kmpl",
        "engine_cc",
        "max_power_bhp",
        "seats",
    ]
    results.cat_cols_clean = [
        "brand",
        "fuel",
        "seller_type",
        "transmission",
        "owner",
        "mileage_unit",
    ]

    print(f"Dimensions BEFORE cleaning : {results.raw_shape[0]:,} rows x {results.raw_shape[1]} columns")
    print(f"Dimensions AFTER cleaning  : {results.clean_shape[0]:,} rows x {results.clean_shape[1]} columns")
    print(f"Unique car brands          : {df['brand'].nunique()}")
    print(f"Reference year (max year)  : {results.reference_year}")
    print("\nCleaning decisions log:")
    for step, impact, rationale in log:
        print(f"  * {step}: {impact} — {rationale}")

    return df


# ==============================================================================
# SECTION 7: DESCRIPTIVE STATISTICS
# ==============================================================================

def compute_descriptive_statistics(df: pd.DataFrame, results: AnalysisResults) -> None:
    """Calculate comprehensive numerical and categorical descriptive statistics."""
    print_banner("SECTION 7: DESCRIPTIVE STATISTICS")

    num_specs = [
        ("selling_price_lakhs", "Selling Price (INR Lakhs)"),
        ("year", "Manufacturing Year"),
        ("vehicle_age", f"Vehicle Age (yrs vs {results.reference_year})"),
        ("km_driven", "Kilometres Driven"),
        ("mileage_kmpl", "Mileage (kmpl, P/D only)"),
        ("engine_cc", "Engine Capacity (CC)"),
        ("max_power_bhp", "Max Power (bhp)"),
        ("seats", "Seating Capacity"),
    ]

    stat_rows = []
    for col, label in num_specs:
        s = df[col].dropna().astype(float)
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        stat_rows.append(
            {
                "Feature": label,
                "Column": col,
                "Count": int(s.count()),
                "Mean": float(s.mean()),
                "Median": float(s.median()),
                "Std": float(s.std(ddof=1)),
                "Min": float(s.min()),
                "Q1": q1,
                "Q3": q3,
                "IQR": iqr,
                "Max": float(s.max()),
                "Skewness": float(s.skew()),
            }
        )
    results.numeric_stats = pd.DataFrame(stat_rows)

    # Separate summary for CNG/LPG km/kg mileage (never conflated with kmpl)
    kmkg = df.loc[df["mileage_unit"] == "km/kg", "mileage_value"].dropna().astype(float)
    results.mileage_kmkg_stats = {
        "count": int(kmkg.count()),
        "mean": float(kmkg.mean()),
        "median": float(kmkg.median()),
        "min": float(kmkg.min()),
        "max": float(kmkg.max()),
        "cng_count": int((df.loc[df["mileage_unit"] == "km/kg", "fuel"] == "CNG").sum()),
        "lpg_count": int((df.loc[df["mileage_unit"] == "km/kg", "fuel"] == "LPG").sum()),
    }

    print("Numerical descriptive statistics (cleaned dataset, pairwise non-null n):")
    print(results.numeric_stats.drop(columns=["Column"]).to_string(index=False))
    print(
        f"\nCNG/LPG Mileage (km/kg, kept separate): n={results.mileage_kmkg_stats['count']} "
        f"(CNG={results.mileage_kmkg_stats['cng_count']}, LPG={results.mileage_kmkg_stats['lpg_count']}), "
        f"mean={results.mileage_kmkg_stats['mean']:.2f}, median={results.mileage_kmkg_stats['median']:.2f}, "
        f"range={results.mileage_kmkg_stats['min']:.2f}-{results.mileage_kmkg_stats['max']:.2f} km/kg."
    )

    # Categorical distributions
    cat_stats: Dict[str, pd.DataFrame] = {}
    for col in ["brand", "fuel", "transmission", "seller_type", "owner"]:
        vc = df[col].value_counts(dropna=False)
        cdf = pd.DataFrame(
            {
                "Category": vc.index.astype(str),
                "Count": vc.values.astype(int),
                "Share %": (vc.values / len(df)) * 100.0,
            }
        )
        cat_stats[col] = cdf
        if col != "brand":
            print(f"\nCategorical distribution — {col} (unique={df[col].nunique()}):")
            print(cdf.to_string(index=False))
    results.categorical_stats = cat_stats


# ==============================================================================
# SECTION 8: UNIVARIATE ANALYSIS
# ==============================================================================

def perform_univariate_analysis(df: pd.DataFrame, results: AnalysisResults) -> None:
    """Analyze single-variable distributions, market concentration, and skew."""
    print_banner("SECTION 8: UNIVARIATE ANALYSIS")

    brand_vc = df["brand"].value_counts()
    results.top_brands = pd.DataFrame(
        {
            "Brand": brand_vc.index,
            "Count": brand_vc.values.astype(int),
            "Share %": (brand_vc.values / len(df)) * 100.0,
        }
    )

    top4_share = float(results.top_brands.head(4)["Share %"].sum())
    top1_brand = results.top_brands.iloc[0]["Brand"]
    top1_count = int(results.top_brands.iloc[0]["Count"])
    top1_share = float(results.top_brands.iloc[0]["Share %"])
    over_30l = int((df["selling_price_lakhs"] > 30.0).sum())
    under_5l = int((df["selling_price_lakhs"] <= 5.0).sum())
    under_10l = int((df["selling_price_lakhs"] <= 10.0).sum())
    five_seater_pct = float(((df["seats"] == 5).sum() / df["seats"].notna().sum()) * 100.0)
    median_year = int(df["year"].median())
    year_2015_plus_pct = float(((df["year"] >= 2015).sum() / len(df)) * 100.0)

    results.extra_metrics.update(
        {
            "n_brands": int(df["brand"].nunique()),
            "top1_brand": top1_brand,
            "top1_count": top1_count,
            "top1_share": top1_share,
            "top4_share": top4_share,
            "over_30l_count": over_30l,
            "over_30l_pct": (over_30l / len(df)) * 100.0,
            "under_5l_pct": (under_5l / len(df)) * 100.0,
            "under_10l_pct": (under_10l / len(df)) * 100.0,
            "five_seater_pct": five_seater_pct,
            "median_year": median_year,
            "year_2015_plus_pct": year_2015_plus_pct,
            "price_mean_inr": float(df["selling_price"].mean()),
            "price_median_inr": float(df["selling_price"].median()),
            "price_p95_inr": float(df["selling_price"].quantile(0.95)),
            "price_p99_inr": float(df["selling_price"].quantile(0.99)),
            "price_min_inr": float(df["selling_price"].min()),
            "price_max_inr": float(df["selling_price"].max()),
        }
    )

    print(f"Top 10 brands (of {df['brand'].nunique()} total):")
    print(results.top_brands.head(10).to_string(index=False))
    print(f"\nTop 4 brands combined share : {top4_share:.1f}%")
    print(f"Listings <= ₹5L             : {under_5l:,} ({under_5l / len(df) * 100:.1f}%)")
    print(f"Listings <= ₹10L            : {under_10l:,} ({under_10l / len(df) * 100:.1f}%)")
    print(f"Luxury listings > ₹30L      : {over_30l:,} ({over_30l / len(df) * 100:.2f}%)")
    print(f"5-seater share (non-null)   : {five_seater_pct:.1f}%")
    print(f"2015 or newer listings      : {year_2015_plus_pct:.1f}% (median year: {median_year})")


# ==============================================================================
# SECTION 9: BIVARIATE ANALYSIS
# ==============================================================================

def perform_bivariate_analysis(df: pd.DataFrame, results: AnalysisResults) -> None:
    """Compare selling price and usage across key categorical and numeric groups."""
    print_banner("SECTION 9: BIVARIATE ANALYSIS")

    def group_price_table(col: str) -> pd.DataFrame:
        g = (
            df.groupby(col)["selling_price_lakhs"]
            .agg(
                Count="count",
                Mean="mean",
                Median="median",
                Std="std",
                Q1=lambda s: s.quantile(0.25),
                Q3=lambda s: s.quantile(0.75),
                Min="min",
                Max="max",
            )
            .sort_values("Median", ascending=False)
            .reset_index()
        )
        return g

    results.fuel_price_stats = group_price_table("fuel")
    results.trans_price_stats = group_price_table("transmission")
    results.owner_price_stats = group_price_table("owner")
    results.seller_price_stats = group_price_table("seller_type")

    # Brand-level price ranking (filter to n >= MIN_BRAND_SAMPLE_FOR_RANKING)
    brand_agg = (
        df.groupby("brand")["selling_price_lakhs"]
        .agg(
            Count="count",
            Mean="mean",
            Median="median",
            Q1=lambda s: s.quantile(0.25),
            Q3=lambda s: s.quantile(0.75),
        )
        .reset_index()
    )
    results.brand_price_ranked = (
        brand_agg[brand_agg["Count"] >= MIN_BRAND_SAMPLE_FOR_RANKING]
        .sort_values("Median", ascending=False)
        .reset_index(drop=True)
    )
    results.brand_price_excluded = (
        brand_agg[brand_agg["Count"] < MIN_BRAND_SAMPLE_FOR_RANKING]
        .sort_values("Median", ascending=False)
        .reset_index(drop=True)
    )

    # Age cohorts
    bins = [-0.5, 3, 6, 9, 14, 100]
    labels = ["0–3 yrs", "4–6 yrs", "7–9 yrs", "10–14 yrs", "15+ yrs"]
    age_cohort = pd.cut(df["vehicle_age"], bins=bins, labels=labels)
    results.age_cohort_stats = (
        df.groupby(age_cohort, observed=False)["selling_price_lakhs"]
        .agg(Count="count", Mean="mean", Median="median")
        .reset_index()
        .rename(columns={"vehicle_age": "Age Cohort"})
    )

    # Median km_driven by fuel
    km_by_fuel = df.groupby("fuel")["km_driven"].median().to_dict()
    results.extra_metrics["median_km_by_fuel"] = km_by_fuel

    print("Selling price (INR Lakhs) by Fuel Type:")
    print(results.fuel_price_stats.to_string(index=False))
    print("\nSelling price (INR Lakhs) by Transmission:")
    print(results.trans_price_stats.to_string(index=False))
    print("\nSelling price (INR Lakhs) by Owner Category:")
    print(results.owner_price_stats.to_string(index=False))
    print("\nSelling price (INR Lakhs) by Seller Type:")
    print(results.seller_price_stats.to_string(index=False))
    print("\nSelling price (INR Lakhs) by Vehicle Age Cohort:")
    print(results.age_cohort_stats.to_string(index=False))
    print(f"\nTop 10 Brands by Median Selling Price (n >= {MIN_BRAND_SAMPLE_FOR_RANKING}):")
    print(results.brand_price_ranked.head(10).to_string(index=False))
    print(f"\nExcluded small-sample brands (n < {MIN_BRAND_SAMPLE_FOR_RANKING}) top 5:")
    print(results.brand_price_excluded.head(5).to_string(index=False))


# ==============================================================================
# SECTION 10: MULTIVARIATE ANALYSIS
# ==============================================================================

def perform_multivariate_analysis(df: pd.DataFrame, results: AnalysisResults) -> None:
    """Compute Pearson & Spearman correlation matrices and multi-factor cross-tabs."""
    print_banner("SECTION 10: MULTIVARIATE ANALYSIS")

    corr_cols = [
        "selling_price_lakhs",
        "vehicle_age",
        "km_driven",
        "mileage_kmpl",
        "engine_cc",
        "max_power_bhp",
        "seats",
    ]
    labels = [
        "Selling Price",
        "Vehicle Age",
        "Km Driven",
        "Mileage (kmpl)*",
        "Engine (CC)",
        "Max Power (bhp)",
        "Seats",
    ]

    num_df = df[corr_cols].astype(float)
    pearson = num_df.corr(method="pearson")
    spearman = num_df.corr(method="spearman")
    pearson.index = labels
    pearson.columns = labels
    spearman.index = labels
    spearman.columns = labels

    results.pearson_corr = pearson
    results.spearman_corr = spearman

    # Multi-factor crosstab: Top 8 brands x Transmission share (%) & median price
    top8 = results.top_brands.head(8)["Brand"].tolist()
    sub = df[df["brand"].isin(top8)]
    auto_rate = (
        sub.groupby("brand")["transmission"]
        .apply(lambda s: (s == "Automatic").mean() * 100.0)
        .rename("Automatic %")
    )
    med_age = sub.groupby("brand")["vehicle_age"].median().rename("Median Age")
    med_price = sub.groupby("brand")["selling_price_lakhs"].median().rename("Median Price (L)")
    results.brand_trans_crosstab = (
        pd.concat([auto_rate, med_age, med_price], axis=1)
        .sort_values("Median Price (L)", ascending=False)
        .reset_index()
    )

    # Transmission x Age check (confounding audit!)
    trans_age = df.groupby("transmission")["vehicle_age"].median().to_dict()
    trans_power = df.groupby("transmission")["max_power_bhp"].median().to_dict()
    results.extra_metrics["trans_median_age"] = trans_age
    results.extra_metrics["trans_median_power"] = trans_power

    # Seller type x Automatic share
    seller_auto = (
        df.groupby("seller_type")["transmission"]
        .apply(lambda s: (s == "Automatic").mean() * 100.0)
        .to_dict()
    )
    results.extra_metrics["seller_auto_pct"] = seller_auto

    print("Pearson correlation matrix (*kmpl = Petrol/Diesel only):")
    print(pearson.round(3).to_string())
    print("\nSpearman rank correlation matrix (*kmpl = Petrol/Diesel only):")
    print(spearman.round(3).to_string())
    print("\nTop 8 brands — Automatic share, Median Age, Median Price:")
    print(results.brand_trans_crosstab.round(2).to_string(index=False))
    print(f"\nConfounding check — median age by transmission  : {trans_age}")
    print(f"Confounding check — median power by transmission: {trans_power}")
    print(f"Confounding check — Automatic % by seller type  : { {k: round(v, 1) for k, v in seller_auto.items()} }")


# ==============================================================================
# SECTION 11: OUTLIER DETECTION
# ==============================================================================

def detect_outliers(df: pd.DataFrame, results: AnalysisResults) -> None:
    """Identify statistical outliers via the 1.5×IQR rule and flag domain anomalies."""
    print_banner("SECTION 11: OUTLIER DETECTION")

    iqr_cols = [
        ("selling_price_lakhs", "Selling Price (₹L)"),
        ("vehicle_age", "Vehicle Age (yrs)"),
        ("km_driven", "Km Driven"),
        ("mileage_kmpl", "Mileage (kmpl)*"),
        ("engine_cc", "Engine (CC)"),
        ("max_power_bhp", "Max Power (bhp)"),
        ("seats", "Seats"),
    ]

    rows = []
    for col, label in iqr_cols:
        s = df[col].dropna().astype(float)
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        n_low = int((s < lower).sum())
        n_high = int((s > upper).sum())
        n_tot = n_low + n_high
        rows.append(
            {
                "Feature": label,
                "Q1": q1,
                "Q3": q3,
                "IQR": iqr,
                "Lower Fence": lower,
                "Upper Fence": upper,
                "Low Outliers": n_low,
                "High Outliers": n_high,
                "Total %": (n_tot / len(s)) * 100.0,
            }
        )
    results.outlier_summary = pd.DataFrame(rows)

    # Curate specific notable records (genuine extremes + probable data-entry errors)
    curated = []

    top_price_row = df.loc[df["selling_price"].idxmax()]
    curated.append((
        "Highest price",
        top_price_row["name"],
        int(top_price_row["year"]),
        f"{format_inr_short(top_price_row['selling_price'])} | {top_price_row['km_driven']:,} km",
        "Genuine luxury hybrid SUV (retain)",
    ))

    min_price_row = df.loc[df["selling_price"].idxmin()]
    curated.append((
        "Lowest price",
        min_price_row["name"],
        int(min_price_row["year"]),
        f"{format_inr_short(min_price_row['selling_price'])} | {min_price_row['owner']}",
        "Plausible aged entry car (retain)",
    ))

    max_km_row = df.loc[df["km_driven"].idxmax()]
    curated.append((
        "Highest odometer",
        max_km_row["name"],
        int(max_km_row["year"]),
        f"{max_km_row['km_driven']:,} km | {format_inr_short(max_km_row['selling_price'])}",
        "Probable entry typo (flagged; retain)",
    ))

    min_km_row = df.loc[df["km_driven"].idxmin()]
    curated.append((
        "Lowest odometer",
        min_km_row["name"],
        int(min_km_row["year"]),
        f"{min_km_row['km_driven']:,} km | {min_km_row['owner']}",
        "Suspicious 1 km on 4th+ owner (flagged)",
    ))

    oldest_row = df.loc[df["year"].idxmin()]
    curated.append((
        "Oldest vehicle",
        oldest_row["name"],
        int(oldest_row["year"]),
        f"Age {int(oldest_row['vehicle_age'])} yrs | {format_inr_short(oldest_row['selling_price'])}",
        "Classic vintage jeep (retain)",
    ))

    max_seats_row = df.loc[df["seats"].astype(float).idxmax()]
    curated.append((
        "Most seats",
        max_seats_row["name"],
        int(max_seats_row["year"]),
        f"{int(max_seats_row['seats'])} seats | {format_inr_short(max_seats_row['selling_price'])}",
        "Genuine passenger van (retain)",
    ))

    results.flagged_anomalies = pd.DataFrame(
        curated, columns=["Category", "Vehicle Name", "Year", "Observed Value", "Assessment"]
    )

    print("1.5×IQR Outlier Summary:")
    print(results.outlier_summary.to_string(index=False))
    print("\nNotable extreme records audited:")
    print(results.flagged_anomalies.to_string(index=False))


# ==============================================================================
# SECTION 12: VISUALISATION (7 CHARTS, 6 DISTINCT CHART TYPES)
# ==============================================================================

def _configure_matplotlib_style() -> None:
    """Apply consistent, publication-grade Matplotlib styling."""
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Calibri", "Segoe UI", "DejaVu Sans", "Arial"],
            "axes.edgecolor": PALETTE["border"],
            "axes.linewidth": 0.8,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.titlecolor": PALETTE["navy"],
            "axes.labelsize": 9.5,
            "axes.labelcolor": PALETTE["slate"],
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "xtick.color": PALETTE["slate"],
            "ytick.color": PALETTE["slate"],
            "grid.color": "#E2E8F0",
            "grid.linewidth": 0.6,
            "figure.facecolor": PALETTE["white"],
            "axes.facecolor": PALETTE["white"],
            "legend.frameon": True,
            "legend.facecolor": PALETTE["white"],
            "legend.edgecolor": PALETTE["border"],
            "legend.fontsize": 8.0,
            "savefig.facecolor": PALETTE["white"],
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.12,
        }
    )


def _gaussian_kde_numpy(data: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Pure-NumPy Gaussian KDE using Silverman's rule of thumb (no SciPy needed)."""
    arr = np.asarray(data, dtype=float)
    arr = arr[np.isfinite(arr)]
    n = arr.size
    if n < 2:
        return np.zeros_like(grid, dtype=float)
    std = np.std(arr, ddof=1)
    iqr = np.percentile(arr, 75) - np.percentile(arr, 25)
    scale = min(std, iqr / 1.349) if iqr > 0 else std
    if scale <= 0:
        return np.zeros_like(grid, dtype=float)
    bw = 0.9 * scale * (n ** (-0.2))
    # Compute in chunks to keep memory minimal
    density = np.zeros_like(grid, dtype=float)
    inv_norm = 1.0 / (n * bw * np.sqrt(2.0 * np.pi))
    for start in range(0, n, 1000):
        chunk = arr[start : start + 1000]
        diff = (grid[:, None] - chunk[None, :]) / bw
        density += np.exp(-0.5 * diff * diff).sum(axis=1)
    return density * inv_norm


def _despine(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def generate_charts(df: pd.DataFrame, out_dir: Path, results: AnalysisResults) -> None:
    """
    Generate 7 high-resolution charts spanning 6 distinct chart types:
      Chart 1 — Horizontal Bar Chart        (Brand Distribution)
      Chart 2 — Dual-Panel Histogram + KDE  (Selling Price Distribution)
      Chart 3 — Box Plot + Violin Plot      (Price by Fuel Type & Transmission)
      Chart 4 — Scatter Plot + Trend Line   (Vehicle Age vs Price by Transmission)
      Chart 5 — Log-Scale Scatter Plot      (Km Driven vs Price by Fuel Type)
      Chart 6 — Correlation Heatmap         (Numerical Feature Correlations)
      Chart 7 — Ranked Bar + IQR Whiskers   (Top 10 Brands by Median Price, n>=15)
    """
    print_banner("SECTION 12: VISUALISATION")
    _configure_matplotlib_style()
    out_dir.mkdir(parents=True, exist_ok=True)
    n_total = len(df)

    # ------------------------------------------------------------------
    # CHART 1 — Horizontal Bar Chart: Top 15 Car Brands
    # ------------------------------------------------------------------
    top15 = results.top_brands.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10.2, 3.25), dpi=300)
    bar_colors = []
    for i, rank_from_top in enumerate(range(len(top15) - 1, -1, -1)):
        if rank_from_top == 0:
            bar_colors.append(PALETTE["navy"])
        elif rank_from_top < 4:
            bar_colors.append(PALETTE["blue"])
        else:
            bar_colors.append(PALETTE["blue_light"])

    bars = ax.barh(top15["Brand"], top15["Count"], color=bar_colors, height=0.72, edgecolor="none")
    max_cnt = float(top15["Count"].max())
    for bar, (_, row) in zip(bars, top15.iterrows()):
        ax.text(
            bar.get_width() + max_cnt * 0.012,
            bar.get_y() + bar.get_height() / 2.0,
            f"{int(row['Count']):,}  ({row['Share %']:.1f}%)",
            va="center",
            ha="left",
            fontsize=7.9,
            color=PALETTE["slate"],
            fontweight="bold",
        )
    ax.set_xlim(0, max_cnt * 1.19)
    ax.set_xlabel("Number of Unique Used-Car Listings")
    ax.set_ylabel("Manufacturer / Brand")
    ax.set_title(
        f"Chart 1 — Top 15 Car Brands by Listing Volume (n = {n_total:,}; 32 Total Brands)",
        loc="left",
        pad=8,
    )
    ax.xaxis.grid(True, linestyle="--", alpha=0.6)
    ax.yaxis.grid(False)
    ax.set_axisbelow(True)
    legend_handles = [
        Patch(facecolor=PALETTE["navy"], label="#1 Dominant brand"),
        Patch(facecolor=PALETTE["blue"], label="Ranks #2–#4"),
        Patch(facecolor=PALETTE["blue_light"], label="Ranks #5–#15"),
    ]
    ax.legend(handles=legend_handles, loc="lower right", frameon=True)
    _despine(ax)

    c1_path = out_dir / "chart1_brand_distribution.png"
    fig.savefig(c1_path, dpi=300)
    plt.close(fig)
    results.chart_paths["chart1"] = c1_path

    b1 = results.top_brands.iloc[0]
    b2 = results.top_brands.iloc[1]
    b3 = results.top_brands.iloc[2]
    b4 = results.top_brands.iloc[3]
    top15_share = float(results.top_brands.head(15)["Share %"].sum())
    results.chart_observations["chart1"] = (
        f"Market supply is heavily concentrated: {b1['Brand']} leads with {int(b1['Count']):,} listings "
        f"({b1['Share %']:.1f}%), followed by {b2['Brand']} ({b2['Share %']:.1f}%), {b3['Brand']} "
        f"({b3['Share %']:.1f}%), and {b4['Brand']} ({b4['Share %']:.1f}%). Together the top four brands "
        f"account for {results.extra_metrics['top4_share']:.1f}% of listings, and the top 15 represent "
        f"{top15_share:.1f}% across all {df['brand'].nunique()} brands."
    )

    # ------------------------------------------------------------------
    # CHART 2 — Dual-Panel Histogram + KDE: Selling Price Distribution
    # ------------------------------------------------------------------
    prices_l = df["selling_price_lakhs"].dropna().to_numpy(dtype=float)
    mean_l = float(np.mean(prices_l))
    med_l = float(np.median(prices_l))
    skew_l = float(df["selling_price_lakhs"].skew())
    p_focus = prices_l[prices_l <= 30.0]
    n_gt_30 = int((prices_l > 30.0).sum())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.18), dpi=300)
    fig.subplots_adjust(wspace=0.25)

    # Left: Linear focus ₹0–₹30 L
    bins_lin = np.linspace(0, 30, 31)
    ax1.hist(
        p_focus,
        bins=bins_lin,
        density=True,
        color=PALETTE["blue_light"],
        alpha=0.72,
        edgecolor=PALETTE["white"],
        linewidth=0.5,
        label=f"Listings ≤ ₹30 L ({len(p_focus):,})",
    )
    grid_lin = np.linspace(0.2, 30.0, 250)
    kde_lin = _gaussian_kde_numpy(p_focus, grid_lin)
    ax1.plot(grid_lin, kde_lin, color=PALETTE["navy"], linewidth=1.8, label="Gaussian KDE")
    ax1.axvline(med_l, color=PALETTE["teal"], linestyle="--", linewidth=1.6, label=f"Median: ₹{med_l:.2f} L")
    ax1.axvline(mean_l, color=PALETTE["amber"], linestyle="-.", linewidth=1.6, label=f"Mean: ₹{mean_l:.2f} L")
    ax1.set_xlim(0, 30)
    ax1.set_xlabel("Selling Price (INR Lakhs)")
    ax1.set_ylabel("Probability Density")
    ax1.set_title("Linear Scale Focus (₹0–₹30 L)", loc="left", fontsize=9.8, fontweight="bold")
    ax1.text(
        0.97,
        0.52,
        f"{n_gt_30} luxury listings\n> ₹30 L omitted here\n(see log view →)",
        transform=ax1.transAxes,
        ha="right",
        va="center",
        fontsize=7.3,
        color=PALETTE["muted"],
        bbox=dict(boxstyle="round,pad=0.35", facecolor=PALETTE["surface"], edgecolor=PALETTE["border"], lw=0.6),
    )
    ax1.legend(loc="upper right", fontsize=7.2)
    _despine(ax1)

    # Right: Log10 view of 100% of records
    log_p = np.log10(prices_l)
    ax2.hist(
        log_p,
        bins=32,
        density=True,
        color=PALETTE["teal_soft"],
        alpha=0.72,
        edgecolor=PALETTE["white"],
        linewidth=0.5,
        label=f"All Listings (n = {len(prices_l):,})",
    )
    grid_log = np.linspace(log_p.min(), log_p.max(), 250)
    kde_log = _gaussian_kde_numpy(log_p, grid_log)
    ax2.plot(grid_log, kde_log, color=PALETTE["navy"], linewidth=1.8, label="Gaussian KDE")
    ax2.axvline(np.log10(med_l), color=PALETTE["teal"], linestyle="--", linewidth=1.5)
    ax2.axvline(np.log10(mean_l), color=PALETTE["amber"], linestyle="-.", linewidth=1.5)
    tick_vals_l = [0.5, 1, 2, 5, 10, 25, 50, 100]
    ax2.set_xticks([np.log10(v) for v in tick_vals_l])
    ax2.set_xticklabels([f"₹{v:g}L" if v < 100 else "₹1Cr" for v in tick_vals_l])
    ax2.set_xlabel("Selling Price (Log Scale, INR)")
    ax2.set_ylabel("Probability Density")
    ax2.set_title("Full Distribution (Log Scale, 100% of Data)", loc="left", fontsize=9.8, fontweight="bold")
    ax2.legend(loc="upper left", fontsize=7.2)
    _despine(ax2)

    fig.suptitle(
        "Chart 2 — Distribution of Selling Price: Strong Right-Skew with Luxury Tail",
        x=0.06,
        y=1.02,
        ha="left",
        fontsize=11.3,
        fontweight="bold",
        color=PALETTE["navy"],
    )
    c2_path = out_dir / "chart2_selling_price_distribution.png"
    fig.savefig(c2_path, dpi=300)
    plt.close(fig)
    results.chart_paths["chart2"] = c2_path

    p_row = results.numeric_stats.loc[results.numeric_stats["Column"] == "selling_price_lakhs"].iloc[0]
    results.chart_observations["chart2"] = (
        f"Selling prices are strongly right-skewed (skewness = {skew_l:.2f}): the mean "
        f"(₹{mean_l:.2f} L) exceeds the median (₹{med_l:.2f} L) by ₹{mean_l - med_l:.2f} L "
        f"({(mean_l / med_l - 1) * 100:.1f}%). Half of all cars sit between ₹{p_row['Q1']:.2f} L "
        f"and ₹{p_row['Q3']:.2f} L (IQR = ₹{p_row['IQR']:.2f} L), while {n_gt_30} listings "
        f"({results.extra_metrics['over_30l_pct']:.2f}%) exceed ₹30 L, peaking at ₹{p_row['Max']:.2f} L."
    )

    # ------------------------------------------------------------------
    # CHART 3 — Box Plot (Fuel Type) & Violin Plot (Transmission)
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.22), dpi=300, gridspec_kw={"width_ratios": [1.22, 1.0]})
    fig.subplots_adjust(wspace=0.26)

    fuel_order = results.fuel_price_stats["fuel"].tolist()
    fuel_palette = {
        "Diesel": PALETTE["navy"],
        "Petrol": PALETTE["blue_light"],
        "CNG": PALETTE["teal"],
        "LPG": PALETTE["amber"],
    }
    sns.boxplot(
        data=df,
        x="fuel",
        y="selling_price_lakhs",
        hue="fuel",
        order=fuel_order,
        palette=fuel_palette,
        legend=False,
        width=0.58,
        fliersize=2.0,
        flierprops=dict(marker="o", alpha=0.35, markerfacecolor=PALETTE["muted"], markeredgecolor="none"),
        linewidth=1.0,
        ax=ax1,
    )
    ax1.set_yscale("log")
    price_ticks = [0.3, 0.5, 1, 2, 5, 10, 25, 50, 100]
    ax1.set_yticks(price_ticks)
    ax1.set_yticklabels([f"₹{t:g}L" if t < 100 else "₹1Cr" for t in price_ticks])
    ax1.set_ylim(0.22, 165)
    for i, f_name in enumerate(fuel_order):
        r = results.fuel_price_stats.loc[results.fuel_price_stats["fuel"] == f_name].iloc[0]
        ax1.text(
            i,
            135,
            f"Med: ₹{r['Median']:.2f}L\nn={int(r['Count']):,}",
            ha="center",
            va="top",
            fontsize=6.9,
            color=PALETTE["slate"],
            bbox=dict(boxstyle="round,pad=0.2", facecolor=PALETTE["surface"], edgecolor=PALETTE["border"], lw=0.5),
        )
    ax1.set_xlabel("Fuel Type")
    ax1.set_ylabel("Selling Price (Log Scale, INR)")
    ax1.set_title("Box Plot: Price by Fuel Type", loc="left", fontsize=9.8, fontweight="bold")
    _despine(ax1)

    trans_order = ["Manual", "Automatic"]
    trans_palette = {"Manual": PALETTE["blue"], "Automatic": PALETTE["amber"]}
    sns.violinplot(
        data=df,
        x="transmission",
        y="selling_price_lakhs",
        hue="transmission",
        order=trans_order,
        palette=trans_palette,
        legend=False,
        inner="quartile",
        density_norm="width",
        linewidth=1.0,
        cut=0,
        ax=ax2,
    )
    ax2.set_yscale("log")
    ax2.set_yticks(price_ticks)
    ax2.set_yticklabels([f"₹{t:g}L" if t < 100 else "₹1Cr" for t in price_ticks])
    ax2.set_ylim(0.22, 165)
    for i, t_name in enumerate(trans_order):
        r = results.trans_price_stats.loc[results.trans_price_stats["transmission"] == t_name].iloc[0]
        ax2.text(
            i,
            135,
            f"Med: ₹{r['Median']:.2f}L | Mean: ₹{r['Mean']:.2f}L\nn={int(r['Count']):,}",
            ha="center",
            va="top",
            fontsize=6.9,
            color=PALETTE["slate"],
            bbox=dict(boxstyle="round,pad=0.2", facecolor=PALETTE["surface"], edgecolor=PALETTE["border"], lw=0.5),
        )
    ax2.set_xlabel("Transmission Type")
    ax2.set_ylabel("Selling Price (Log Scale, INR)")
    ax2.set_title("Violin Plot: Price by Transmission", loc="left", fontsize=9.8, fontweight="bold")
    _despine(ax2)

    fig.suptitle(
        "Chart 3 — Selling Price Comparison Across Fuel Types (Box Plot) and Transmission (Violin Plot)",
        x=0.06,
        y=1.02,
        ha="left",
        fontsize=11.0,
        fontweight="bold",
        color=PALETTE["navy"],
    )
    c3_path = out_dir / "chart3_price_by_fuel_transmission.png"
    fig.savefig(c3_path, dpi=300)
    plt.close(fig)
    results.chart_paths["chart3"] = c3_path

    fd = results.fuel_price_stats.set_index("fuel")
    td = results.trans_price_stats.set_index("transmission")
    auto_med_ratio = td.loc["Automatic", "Median"] / td.loc["Manual", "Median"]
    diesel_petrol_ratio = fd.loc["Diesel", "Median"] / fd.loc["Petrol", "Median"]
    results.chart_observations["chart3"] = (
        f"Diesel listings command the highest median price (₹{fd.loc['Diesel','Median']:.2f} L, "
        f"n={int(fd.loc['Diesel','Count']):,}), {diesel_petrol_ratio:.2f}× Petrol "
        f"(₹{fd.loc['Petrol','Median']:.2f} L); CNG (n={int(fd.loc['CNG','Count'])}) and LPG "
        f"(n={int(fd.loc['LPG','Count'])}) represent niche, lower-priced segments. Automatic cars "
        f"(n={int(td.loc['Automatic','Count']):,}, median ₹{td.loc['Automatic','Median']:.2f} L) trade at "
        f"{auto_med_ratio:.2f}× the Manual median (₹{td.loc['Manual','Median']:.2f} L) and show a "
        f"distinctly wider upper-luxury lobe."
    )

    # ------------------------------------------------------------------
    # CHART 4 — Scatter Plot + Trend: Vehicle Age vs Selling Price (by Transmission)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10.2, 3.22), dpi=300)
    for t_name, col_hex, alpha_val, size_val in [
        ("Manual", PALETTE["blue"], 0.24, 11),
        ("Automatic", PALETTE["amber"], 0.42, 16),
    ]:
        sub = df[df["transmission"] == t_name]
        ax.scatter(
            sub["vehicle_age"],
            sub["selling_price_lakhs"],
            c=col_hex,
            alpha=alpha_val,
            s=size_val,
            edgecolors="none",
            rasterized=True,
        )
        # Binned median trend curve (bins with >= 10 records)
        trend = (
            sub.groupby("vehicle_age")["selling_price_lakhs"]
            .agg(["count", "median"])
            .query("count >= 10")
        )
        ax.plot(
            trend.index,
            trend["median"],
            color=PALETTE["navy"] if t_name == "Manual" else PALETTE["amber_dark"],
            linewidth=2.2,
            marker="o",
            markersize=3.8,
            label=f"{t_name} median trend (n={len(sub):,})",
        )

    ax.set_yscale("log")
    ax.set_yticks([0.3, 0.5, 1, 2, 5, 10, 25, 50, 100])
    ax.set_yticklabels(["₹0.3L", "₹0.5L", "₹1L", "₹2L", "₹5L", "₹10L", "₹25L", "₹50L", "₹1Cr"])
    ax.set_xlim(-0.8, df["vehicle_age"].max() + 1.5)
    ax.set_ylim(0.24, 130)

    # Annotate oldest vintage outlier
    old_r = df.loc[df["vehicle_age"].idxmax()]
    ax.annotate(
        f"1983 Mahindra Willys\n(Age {int(old_r['vehicle_age'])} yrs, ₹{old_r['selling_price_lakhs']:.2f}L)",
        xy=(old_r["vehicle_age"], old_r["selling_price_lakhs"]),
        xytext=(old_r["vehicle_age"] - 10.5, old_r["selling_price_lakhs"] * 2.2),
        fontsize=7.3,
        color=PALETTE["slate"],
        arrowprops=dict(arrowstyle="->", color=PALETTE["muted"], lw=0.8),
        bbox=dict(boxstyle="round,pad=0.25", facecolor=PALETTE["surface"], edgecolor=PALETTE["border"], lw=0.6),
    )

    r_age_p = float(results.pearson_corr.loc["Selling Price", "Vehicle Age"])
    r_age_s = float(results.spearman_corr.loc["Selling Price", "Vehicle Age"])
    ax.set_xlabel(f"Vehicle Age (Years Relative to {results.reference_year} Snapshot)")
    ax.set_ylabel("Selling Price (Log Scale, INR)")
    ax.set_title(
        f"Chart 4 — Vehicle Age vs. Selling Price by Transmission Type (Pearson r = {r_age_p:.2f}, Spearman ρ = {r_age_s:.2f})",
        loc="left",
        pad=8,
    )
    ax.legend(loc="upper right", fontsize=7.8)
    _despine(ax)

    c4_path = out_dir / "chart4_age_vs_price.png"
    fig.savefig(c4_path, dpi=300)
    plt.close(fig)
    results.chart_paths["chart4"] = c4_path

    ac = results.age_cohort_stats.set_index("Age Cohort")
    drop_pct = (1.0 - ac.loc["10–14 yrs", "Median"] / ac.loc["0–3 yrs", "Median"]) * 100.0
    m_tr = df[df["transmission"] == "Manual"].groupby("vehicle_age")["selling_price_lakhs"].agg(["count", "median"]).query("count >= 10")["median"]
    a_tr = df[df["transmission"] == "Automatic"].groupby("vehicle_age")["selling_price_lakhs"].agg(["count", "median"]).query("count >= 10")["median"]
    common_ages = m_tr.index.intersection(a_tr.index)
    all_above = bool((a_tr.loc[common_ages] > m_tr.loc[common_ages]).all())
    trans_age_note = (
        f"with Automatic medians exceeding Manual at all {len(common_ages)} shared age bins (n ≥ 10)"
        if all_above
        else f"with Automatic medians exceeding Manual in {(a_tr.loc[common_ages] > m_tr.loc[common_ages]).sum()}/{len(common_ages)} shared age bins (n ≥ 10)"
    )
    results.chart_observations["chart4"] = (
        f"Selling price declines steeply with vehicle age (Pearson r = {r_age_p:.2f}; monotonic "
        f"Spearman ρ = {r_age_s:.2f}). Median prices drop from ₹{ac.loc['0–3 yrs','Median']:.2f} L "
        f"(0–3 yrs, n={int(ac.loc['0–3 yrs','Count']):,}) to ₹{ac.loc['4–6 yrs','Median']:.2f} L "
        f"(4–6 yrs) and ₹{ac.loc['10–14 yrs','Median']:.2f} L (10–14 yrs) — a {drop_pct:.1f}% "
        f"reduction — {trans_age_note}."
    )

    # ------------------------------------------------------------------
    # CHART 5 — Scatter Plot (Log-X): Kilometres Driven vs Selling Price
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10.2, 3.22), dpi=300)
    fuel_groups = [
        ("Diesel", PALETTE["navy"], 0.25, 11),
        ("Petrol", PALETTE["teal_soft"], 0.28, 11),
        ("CNG", PALETTE["amber"], 0.65, 18),
        ("LPG", PALETTE["crimson"], 0.65, 18),
    ]
    for f_name, col_hex, alpha_val, size_val in fuel_groups:
        sub = df[df["fuel"] == f_name]
        ax.scatter(
            sub["km_driven"],
            sub["selling_price_lakhs"],
            c=col_hex,
            alpha=alpha_val,
            s=size_val,
            edgecolors="none",
            label=f"{f_name} (n={len(sub):,})",
            rasterized=True,
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    km_ticks = [1, 10, 100, 1_000, 5_000, 10_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 2_500_000]
    km_labels = ["1", "10", "100", "1k", "5k", "10k", "25k", "50k", "100k", "250k", "500k", "1M", "2.5M"]
    ax.set_xticks(km_ticks)
    ax.set_xticklabels(km_labels, fontsize=7.8)
    ax.set_yticks([0.3, 0.5, 1, 2, 5, 10, 25, 50, 100])
    ax.set_yticklabels(["₹0.3L", "₹0.5L", "₹1L", "₹2L", "₹5L", "₹10L", "₹25L", "₹50L", "₹1Cr"])
    ax.set_xlim(0.7, 3_600_000)
    ax.set_ylim(0.24, 130)

    # Highlight odometer anomalies
    anoms = df[df["km_anomaly_flag"]]
    ax.scatter(
        anoms["km_driven"],
        anoms["selling_price_lakhs"],
        facecolors="none",
        edgecolors=PALETTE["crimson"],
        linewidths=1.3,
        s=58,
        zorder=5,
        label=f"Flagged km anomalies ({len(anoms)})",
    )
    min_km_r = df.loc[df["km_driven"].idxmin()]
    ax.annotate(
        f"1 km (4th+ owner)\n{min_km_r['name'][:18]}",
        xy=(min_km_r["km_driven"], min_km_r["selling_price_lakhs"]),
        xytext=(5, min_km_r["selling_price_lakhs"] * 4.5),
        fontsize=7.0,
        color=PALETTE["crimson"],
        arrowprops=dict(arrowstyle="->", color=PALETTE["crimson"], lw=0.8),
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor=PALETTE["crimson"], lw=0.5),
    )
    max_km_r = df.loc[df["km_driven"].idxmax()]
    ax.annotate(
        f"2.36M km (2007 i20)\n₹{max_km_r['selling_price_lakhs']:.1f}L — likely typo",
        xy=(max_km_r["km_driven"], max_km_r["selling_price_lakhs"]),
        xytext=(210_000, 32.0),
        fontsize=7.0,
        color=PALETTE["crimson"],
        arrowprops=dict(arrowstyle="->", color=PALETTE["crimson"], lw=0.8),
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor=PALETTE["crimson"], lw=0.5),
    )

    r_km_p = float(results.pearson_corr.loc["Selling Price", "Km Driven"])
    r_km_s = float(results.spearman_corr.loc["Selling Price", "Km Driven"])
    ax.set_xlabel("Kilometres Driven (Log Scale — Retains All Records Including Extremes)")
    ax.set_ylabel("Selling Price (Log Scale, INR)")
    ax.set_title(
        f"Chart 5 — Kilometres Driven vs. Selling Price by Fuel Type (Pearson r = {r_km_p:.2f}, Spearman ρ = {r_km_s:.2f})",
        loc="left",
        pad=8,
    )
    ax.legend(loc="lower left", ncol=3, fontsize=7.2)
    _despine(ax)

    c5_path = out_dir / "chart5_km_vs_price.png"
    fig.savefig(c5_path, dpi=300)
    plt.close(fig)
    results.chart_paths["chart5"] = c5_path

    km_f = results.extra_metrics["median_km_by_fuel"]
    results.chart_observations["chart5"] = (
        f"Higher usage coincides with lower prices only modestly (Pearson r = {r_km_p:.2f}; "
        f"Spearman ρ = {r_km_s:.2f}), partly because diesel vehicles accumulate higher mileage "
        f"(median {km_f['Diesel']:,.0f} km vs. {km_f['Petrol']:,.0f} km for petrol) yet carry higher "
        f"prices. Log scaling keeps all {n_total:,} cars visible, exposing four circled odometer anomalies "
        f"(1 km to 2.36M km)."
    )

    # ------------------------------------------------------------------
    # CHART 6 — Annotated Correlation Heatmap (Lower Triangle)
    # ------------------------------------------------------------------
    corr_mat = results.pearson_corr
    mask = np.triu(np.ones_like(corr_mat, dtype=bool), k=1)

    fig, ax = plt.subplots(figsize=(5.15, 3.68), dpi=300)
    sns.heatmap(
        corr_mat,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0.0,
        vmin=-1.0,
        vmax=1.0,
        linewidths=0.8,
        linecolor=PALETTE["white"],
        square=False,
        annot_kws={"size": 8.0, "weight": "bold"},
        cbar_kws={"shrink": 0.82, "label": "Pearson r"},
        ax=ax,
    )
    ax.set_title("Chart 6 — Numerical Feature Correlation\n(Pearson r, Lower Triangle)", loc="left", fontsize=10.2, pad=8)
    ax.tick_params(axis="x", rotation=32, labelsize=7.9)
    ax.tick_params(axis="y", rotation=0, labelsize=7.9)
    for lbl in ax.get_xticklabels():
        lbl.set_ha("right")

    c6_path = out_dir / "chart6_correlation_heatmap.png"
    fig.savefig(c6_path, dpi=300)
    plt.close(fig)
    results.chart_paths["chart6"] = c6_path

    r_pwr = float(corr_mat.loc["Selling Price", "Max Power (bhp)"])
    r_eng = float(corr_mat.loc["Selling Price", "Engine (CC)"])
    r_eng_pwr = float(corr_mat.loc["Engine (CC)", "Max Power (bhp)"])
    r_eng_seats = float(corr_mat.loc["Engine (CC)", "Seats"])
    r_mil_price = float(corr_mat.loc["Selling Price", "Mileage (kmpl)*"])
    n_kmpl_valid = int(df["mileage_kmpl"].notna().sum())
    results.chart_observations["chart6"] = (
        f"Max power shows the strongest positive linear link with price (r = {r_pwr:.2f}), "
        f"ahead of engine capacity (r = {r_eng:.2f}), while age is the strongest negative "
        f"correlate (r = {r_age_p:.2f}). Engine size co-moves strongly with power (r = {r_eng_pwr:.2f}) "
        f"and seats (r = {r_eng_seats:.2f}); mileage (r = {r_mil_price:.2f}) tilts negative. "
        f"(*kmpl = Petrol/Diesel only, n={n_kmpl_valid:,}.)"
    )

    # ------------------------------------------------------------------
    # CHART 7 — Ranked Horizontal Bar + IQR Whiskers: Top 10 Brands by Median Price
    # ------------------------------------------------------------------
    top10_p = results.brand_price_ranked.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(5.15, 3.68), dpi=300)
    y_pos = np.arange(len(top10_p))
    bar_cols = [
        PALETTE["navy"] if i >= len(top10_p) - 3 else PALETTE["teal"]
        for i in range(len(top10_p))
    ]
    ax.barh(y_pos, top10_p["Median"], color=bar_cols, height=0.66, alpha=0.92, zorder=2)

    # IQR whiskers (Q1 to Q3)
    for i, (_, row) in enumerate(top10_p.iterrows()):
        ax.plot(
            [row["Q1"], row["Q3"]],
            [i, i],
            color=PALETTE["amber_dark"],
            linewidth=1.9,
            solid_capstyle="round",
            zorder=3,
        )
        ax.plot([row["Q1"], row["Q3"]], [i, i], "o", color=PALETTE["amber_dark"], markersize=3.0, zorder=3)
        label_x = max(row["Q3"], row["Median"]) + 1.4
        ax.text(
            label_x,
            i,
            f"₹{row['Median']:.1f}L (n={int(row['Count'])})",
            va="center",
            ha="left",
            fontsize=7.2,
            color=PALETTE["slate"],
            fontweight="bold",
        )

    ax.axvline(med_l, color=PALETTE["crimson"], linestyle="--", linewidth=1.2, zorder=1, label=f"Market med: ₹{med_l:.2f}L")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(top10_p["brand"], fontsize=8.1)
    max_q3 = float(top10_p["Q3"].max())
    ax.set_xlim(0, max_q3 * 1.38)
    ax.set_xlabel("Median Selling Price with IQR Whiskers (INR Lakhs)")
    ax.set_title(
        f"Chart 7 — Top 10 Priciest Brands\n(Median Price & IQR, n ≥ {MIN_BRAND_SAMPLE_FOR_RANKING})",
        loc="left",
        fontsize=10.2,
        pad=8,
    )
    ax.xaxis.grid(True, linestyle="--", alpha=0.6)
    ax.yaxis.grid(False)
    ax.set_axisbelow(True)
    legend_c7 = [
        Line2D([0], [0], color=PALETTE["amber_dark"], lw=1.9, marker="o", markersize=3.2, label="IQR (Q1–Q3)"),
        Line2D([0], [0], color=PALETTE["crimson"], lw=1.2, ls="--", label=f"All-cars med (₹{med_l:.2f}L)"),
    ]
    ax.legend(handles=legend_c7, loc="lower right", fontsize=6.9)
    _despine(ax)

    c7_path = out_dir / "chart7_top_brands_median_price.png"
    fig.savefig(c7_path, dpi=300)
    plt.close(fig)
    results.chart_paths["chart7"] = c7_path

    tb = results.brand_price_ranked
    results.chart_observations["chart7"] = (
        f"Among {len(tb)} brands with n ≥ {MIN_BRAND_SAMPLE_FOR_RANKING} listings, {tb.iloc[0]['brand']} "
        f"ranks highest (median ₹{tb.iloc[0]['Median']:.2f} L, n={int(tb.iloc[0]['Count'])}), ahead of "
        f"{tb.iloc[1]['brand']} (₹{tb.iloc[1]['Median']:.2f} L, n={int(tb.iloc[1]['Count'])}) and "
        f"{tb.iloc[2]['brand']} (₹{tb.iloc[2]['Median']:.2f} L, n={int(tb.iloc[2]['Count'])}) — over "
        f"{tb.iloc[0]['Median'] / med_l:.1f}× the overall market median. Small-sample marques "
        f"(e.g., Land Rover, n=6) are excluded to prevent distortion."
    )

    results.chart_meta = [
        ("chart1", "Top 15 Car Brands by Listing Volume", "Horizontal Bar Chart"),
        ("chart2", "Selling Price Distribution (Linear Focus + Log Scale)", "Dual-Panel Histogram + KDE"),
        ("chart3", "Selling Price by Fuel Type & Transmission", "Box Plot + Violin Plot"),
        ("chart4", "Vehicle Age vs. Selling Price by Transmission", "Scatter Plot + Median Trend"),
        ("chart5", "Kilometres Driven vs. Selling Price by Fuel Type", "Log-Scale Scatter Plot"),
        ("chart6", "Numerical Feature Correlation Matrix (Pearson r)", "Lower-Triangle Heatmap"),
        ("chart7", f"Top 10 Priciest Brands (Median & IQR, n >= {MIN_BRAND_SAMPLE_FOR_RANKING})", "Ranked Bar + IQR Whiskers"),
    ]

    print(f"Generated {len(results.chart_paths)} charts across 6 chart types in temp dir: {out_dir}")
    for key, p in results.chart_paths.items():
        print(f"  - {key}: {p.name} ({p.stat().st_size / 1024:,.1f} KB)")


# ==============================================================================
# SECTION 13: AUTOMATED INSIGHT GENERATION
# ==============================================================================

def generate_insights(df: pd.DataFrame, results: AnalysisResults) -> None:
    """Synthesize 8 evidence-based insights directly from computed metrics."""
    print_banner("SECTION 13: AUTOMATED INSIGHT GENERATION")

    em = results.extra_metrics
    b = results.top_brands
    fd = results.fuel_price_stats.set_index("fuel")
    td = results.trans_price_stats.set_index("transmission")
    od = results.owner_price_stats.set_index("owner")
    ac = results.age_cohort_stats.set_index("Age Cohort")
    tb = results.brand_price_ranked
    pr = results.numeric_stats.loc[results.numeric_stats["Column"] == "selling_price_lakhs"].iloc[0]
    cm = results.pearson_corr
    sm = results.spearman_corr

    diesel_share = (int(fd.loc["Diesel", "Count"]) / len(df)) * 100.0
    petrol_share = (int(fd.loc["Petrol", "Count"]) / len(df)) * 100.0
    auto_share = (int(td.loc["Automatic", "Count"]) / len(df)) * 100.0
    trans_age = em["trans_median_age"]
    trans_pwr = em["trans_median_power"]
    km_f = em["median_km_by_fuel"]

    owner_1 = od.loc["First Owner"]
    owner_2 = od.loc["Second Owner"]
    owner_3 = od.loc["Third Owner"]
    owner_4 = od.loc["Fourth & Above Owner"]
    test_drive = od.loc["Test Drive Car"]

    insights: List[Tuple[str, str, str]] = [
        (
            "1. Mass-Market Brand Concentration",
            PALETTE["navy"],
            f"{b.iloc[0]['Brand']} dominates the unique listing pool with {int(b.iloc[0]['Count']):,} "
            f"cars ({b.iloc[0]['Share %']:.1f}% share) — more than 1.7× runner-up {b.iloc[1]['Brand']} "
            f"({b.iloc[1]['Share %']:.1f}%). Together, the top four brands ({b.iloc[0]['Brand']}, "
            f"{b.iloc[1]['Brand']}, {b.iloc[2]['Brand']}, {b.iloc[3]['Brand']}) supply "
            f"{em['top4_share']:.1f}% of the 32-brand marketplace.",
        ),
        (
            "2. Right-Skewed Budget-Centred Pricing",
            PALETTE["blue"],
            f"Typical selling prices sit well below the average: median is ₹{pr['Median']:.2f} L "
            f"(IQR ₹{pr['Q1']:.2f}–₹{pr['Q3']:.2f} L) versus a mean of ₹{pr['Mean']:.2f} L "
            f"(skewness {pr['Skewness']:.2f}). Exactly {em['under_10l_pct']:.1f}% of cars list at "
            f"₹10 L or less, while {em['over_30l_count']} luxury vehicles (>₹30 L) pull the mean up.",
        ),
        (
            "3. Diesel Leads Volume and Resale Value",
            PALETTE["teal"],
            f"Diesel accounts for {diesel_share:.1f}% of unique listings (Petrol: {petrol_share:.1f}%; "
            f"CNG/LPG: {100 - diesel_share - petrol_share:.1f}%) and exhibits a median price of "
            f"₹{fd.loc['Diesel','Median']:.2f} L — {fd.loc['Diesel','Median']/fd.loc['Petrol','Median']:.2f}× "
            f"Petrol (₹{fd.loc['Petrol','Median']:.2f} L). Diesel listings also carry higher median "
            f"odometer readings ({km_f['Diesel']:,.0f} km vs. {km_f['Petrol']:,.0f} km).",
        ),
        (
            "4. Substantial Automatic Price Gap (Confounded)",
            PALETTE["amber_dark"],
            f"Automatic vehicles form just {auto_share:.1f}% of listings (n={int(td.loc['Automatic','Count']):,}) "
            f"yet command a median of ₹{td.loc['Automatic','Median']:.2f} L ({td.loc['Automatic','Median']/td.loc['Manual','Median']:.2f}× "
            f"Manual ₹{td.loc['Manual','Median']:.2f} L). This gap coincides with newer age "
            f"(median {trans_age['Automatic']:.0f} vs. {trans_age['Manual']:.0f} yrs) and higher power "
            f"({trans_pwr['Automatic']:.0f} vs. {trans_pwr['Manual']:.0f} bhp) — correlation, not causation.",
        ),
        (
            "5. Steep Age-Linked Depreciation Pattern",
            PALETTE["navy"],
            f"Vehicle age is the strongest negative correlate with price (Pearson r = "
            f"{cm.loc['Selling Price','Vehicle Age']:.2f}; Spearman ρ = {sm.loc['Selling Price','Vehicle Age']:.2f}). "
            f"Median price drops {(1 - ac.loc['10–14 yrs','Median']/ac.loc['0–3 yrs','Median'])*100:.1f}% "
            f"from 0–3 yr cars (₹{ac.loc['0–3 yrs','Median']:.2f} L) to 10–14 yr cars "
            f"(₹{ac.loc['10–14 yrs','Median']:.2f} L), reflecting depreciation across cohorts.",
        ),
        (
            "6. Performance Specs Outrank Odometer Reading",
            PALETTE["blue"],
            f"Max power (r = {cm.loc['Selling Price','Max Power (bhp)']:.2f}) and engine capacity "
            f"(r = {cm.loc['Selling Price','Engine (CC)']:.2f}) correlate much more strongly with price "
            f"than raw kilometres driven (r = {cm.loc['Selling Price','Km Driven']:.2f}; Spearman ρ = "
            f"{sm.loc['Selling Price','Km Driven']:.2f}). Engine size and power also move closely together "
            f"(r = {cm.loc['Engine (CC)','Max Power (bhp)']:.2f}).",
        ),
        (
            "7. Ownership Tier & Established Luxury Spread",
            PALETTE["teal"],
            f"Median price steps down consistently across ownership history: First Owner "
            f"(₹{owner_1['Median']:.2f} L), Second (₹{owner_2['Median']:.2f} L), Third "
            f"(₹{owner_3['Median']:.2f} L), and Fourth+ (₹{owner_4['Median']:.2f} L). "
            f"Test Drive Cars average ₹{test_drive['Mean']:.2f} L but include only n={int(test_drive['Count'])}. "
            f"Among brands with n≥{MIN_BRAND_SAMPLE_FOR_RANKING}, {tb.iloc[0]['brand']} leads "
            f"(₹{tb.iloc[0]['Median']:.2f} L).",
        ),
        (
            "8. Significant Duplication & Data-Entry Outliers",
            PALETTE["crimson"],
            f"Quality auditing caught {results.duplicate_count_raw:,} exact duplicates "
            f"({results.duplicate_pct_raw:.1f}% of raw rows), {results.invalid_mileage_zero_dedup} zero-mileage "
            f"records, {results.invalid_power_zero_dedup + results.invalid_power_blank_dedup} invalid power entries, "
            f"and extreme odometer records (1 km on a 4th+ owner van; 2.36M km on a 2007 i20). "
            f"Leaving them unaudited would materially bias market summaries.",
        ),
    ]

    results.insights = insights
    for title, _, body in insights:
        print(f"  {title}\n    {body}")


# ==============================================================================
# SECTION 14: PDF REPORT GENERATION (7 PAGES, REPORTLAB)
# ==============================================================================

def _register_pdf_fonts() -> Dict[str, str]:
    """Register Unicode TTF fonts supporting ₹, ρ, –, — cleanly."""
    win_fonts = Path(r"C:\Windows\Fonts")
    candidates = [
        (
            "AutoSans",
            win_fonts / "calibri.ttf",
            win_fonts / "calibrib.ttf",
            win_fonts / "calibrii.ttf",
            win_fonts / "calibriz.ttf",
        ),
        (
            "AutoSans",
            Path(matplotlib.__file__).resolve().parent / "mpl-data" / "fonts" / "ttf" / "DejaVuSans.ttf",
            Path(matplotlib.__file__).resolve().parent / "mpl-data" / "fonts" / "ttf" / "DejaVuSans-Bold.ttf",
            Path(matplotlib.__file__).resolve().parent / "mpl-data" / "fonts" / "ttf" / "DejaVuSans-Oblique.ttf",
            Path(matplotlib.__file__).resolve().parent / "mpl-data" / "fonts" / "ttf" / "DejaVuSans-BoldOblique.ttf",
        ),
    ]

    for fam, reg, bold, ital, bi in candidates:
        if reg.is_file() and bold.is_file() and ital.is_file() and bi.is_file():
            pdfmetrics.registerFont(TTFont(fam, str(reg)))
            pdfmetrics.registerFont(TTFont(f"{fam}-Bold", str(bold)))
            pdfmetrics.registerFont(TTFont(f"{fam}-Italic", str(ital)))
            pdfmetrics.registerFont(TTFont(f"{fam}-BoldItalic", str(bi)))
            pdfmetrics.registerFontFamily(
                fam,
                normal=fam,
                bold=f"{fam}-Bold",
                italic=f"{fam}-Italic",
                boldItalic=f"{fam}-BoldItalic",
            )
            return {
                "regular": fam,
                "bold": f"{fam}-Bold",
                "italic": f"{fam}-Italic",
                "bold_italic": f"{fam}-BoldItalic",
            }
    return {
        "regular": "Helvetica",
        "bold": "Helvetica-Bold",
        "italic": "Helvetica-Oblique",
        "bold_italic": "Helvetica-BoldOblique",
    }


def _build_styles(fonts: Dict[str, str]) -> Dict[str, ParagraphStyle]:
    """Define cohesive typography hierarchy for the 7-page academic report."""
    f_reg, f_bold, f_ital = fonts["regular"], fonts["bold"], fonts["italic"]
    navy = colors.HexColor(PALETTE["navy"])
    blue = colors.HexColor(PALETTE["blue"])
    slate = colors.HexColor(PALETTE["slate"])
    muted = colors.HexColor(PALETTE["muted"])
    white = colors.white

    return {
        "page_kicker": ParagraphStyle(
            "page_kicker", fontName=f_bold, fontSize=7.2, leading=9.0,
            textColor=colors.HexColor(PALETTE["teal"]), spaceAfter=1,
        ),
        "page_title": ParagraphStyle(
            "page_title", fontName=f_bold, fontSize=15.0, leading=18.0,
            textColor=navy, spaceAfter=4,
        ),
        "h2": ParagraphStyle(
            "h2", fontName=f_bold, fontSize=9.3, leading=11.5,
            textColor=navy, spaceBefore=5, spaceAfter=2.5,
        ),
        "body": ParagraphStyle(
            "body", fontName=f_reg, fontSize=7.9, leading=10.6,
            textColor=slate, spaceAfter=3, alignment=TA_JUSTIFY,
        ),
        "body_left": ParagraphStyle(
            "body_left", fontName=f_reg, fontSize=7.6, leading=10.1,
            textColor=slate, spaceAfter=2.0, alignment=TA_LEFT,
        ),
        "body_small": ParagraphStyle(
            "body_small", fontName=f_reg, fontSize=7.0, leading=9.1,
            textColor=slate, alignment=TA_LEFT,
        ),
        "caption": ParagraphStyle(
            "caption", fontName=f_ital, fontSize=6.7, leading=8.5,
            textColor=muted, spaceBefore=1.5, spaceAfter=2,
        ),
        "obs": ParagraphStyle(
            "obs", fontName=f_reg, fontSize=6.95, leading=9.2,
            textColor=slate, alignment=TA_LEFT,
        ),
        "tbl_hdr": ParagraphStyle(
            "tbl_hdr", fontName=f_bold, fontSize=6.8, leading=8.2,
            textColor=white, alignment=TA_LEFT,
        ),
        "tbl_hdr_r": ParagraphStyle(
            "tbl_hdr_r", fontName=f_bold, fontSize=6.8, leading=8.2,
            textColor=white, alignment=TA_RIGHT,
        ),
        "tbl_hdr_c": ParagraphStyle(
            "tbl_hdr_c", fontName=f_bold, fontSize=6.8, leading=8.2,
            textColor=white, alignment=TA_CENTER,
        ),
        "tbl_cell": ParagraphStyle(
            "tbl_cell", fontName=f_reg, fontSize=6.6, leading=8.0,
            textColor=slate, alignment=TA_LEFT,
        ),
        "tbl_cell_b": ParagraphStyle(
            "tbl_cell_b", fontName=f_bold, fontSize=6.6, leading=8.0,
            textColor=navy, alignment=TA_LEFT,
        ),
        "tbl_cell_r": ParagraphStyle(
            "tbl_cell_r", fontName=f_reg, fontSize=6.6, leading=8.0,
            textColor=slate, alignment=TA_RIGHT,
        ),
        "tbl_cell_c": ParagraphStyle(
            "tbl_cell_c", fontName=f_reg, fontSize=6.6, leading=8.0,
            textColor=slate, alignment=TA_CENTER,
        ),
        "kpi_val": ParagraphStyle(
            "kpi_val", fontName=f_bold, fontSize=12.0, leading=14.0,
            textColor=navy, alignment=TA_CENTER,
        ),
        "kpi_lbl": ParagraphStyle(
            "kpi_lbl", fontName=f_bold, fontSize=6.2, leading=7.8,
            textColor=muted, alignment=TA_CENTER,
        ),
        "kpi_sub": ParagraphStyle(
            "kpi_sub", fontName=f_reg, fontSize=6.0, leading=7.4,
            textColor=blue, alignment=TA_CENTER,
        ),
        "insight_title": ParagraphStyle(
            "insight_title", fontName=f_bold, fontSize=7.4, leading=9.2,
            textColor=navy, spaceAfter=1.2,
        ),
        "insight_body": ParagraphStyle(
            "insight_body", fontName=f_reg, fontSize=6.7, leading=8.8,
            textColor=slate, alignment=TA_LEFT,
        ),
        "cover_pill": ParagraphStyle(
            "cover_pill", fontName=f_bold, fontSize=7.6, leading=9.5,
            textColor=colors.HexColor("#7DD3FC"), alignment=TA_LEFT,
        ),
        "cover_title": ParagraphStyle(
            "cover_title", fontName=f_bold, fontSize=24.0, leading=28.5,
            textColor=white, alignment=TA_LEFT,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub", fontName=f_reg, fontSize=10.5, leading=14.0,
            textColor=colors.HexColor("#DBEAFE"), alignment=TA_LEFT,
        ),
    }


def _section_header(kicker: str, title: str, styles: Dict[str, ParagraphStyle], width: float) -> Table:
    """Crisp section header band with left accent bar and thin bottom rule."""
    inner = [
        [Paragraph(esc(kicker.upper()), styles["page_kicker"])],
        [Paragraph(esc(title), styles["page_title"])],
    ]
    tbl = Table(inner, colWidths=[width])
    tbl.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 3),
                ("LINEBELOW", (0, 1), (-1, 1), 1.6, colors.HexColor(PALETTE["navy"])),
            ]
        )
    )
    return tbl


def _styled_table(
    data: List[List[object]],
    col_widths: List[float],
    header_bg: Optional[str] = None,
    zebra_bg: Optional[str] = None,
    vpad: float = 2.6,
    hpad: float = 4.0,
) -> Table:
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    hbg = colors.HexColor(header_bg or PALETTE["navy"])
    zbg = colors.HexColor(zebra_bg or PALETTE["surface"])
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), hbg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), vpad + 1.0),
        ("BOTTOMPADDING", (0, 0), (-1, 0), vpad + 1.0),
        ("TOPPADDING", (0, 1), (-1, -1), vpad),
        ("BOTTOMPADDING", (0, 1), (-1, -1), vpad),
        ("LEFTPADDING", (0, 0), (-1, -1), hpad),
        ("RIGHTPADDING", (0, 0), (-1, -1), hpad),
        ("LINEBELOW", (0, 0), (-1, 0), 1.0, hbg),
        ("LINEBELOW", (0, 1), (-1, -2), 0.35, colors.HexColor(PALETTE["border"])),
        ("LINEBELOW", (0, -1), (-1, -1), 0.85, hbg),
    ]
    for r in range(1, len(data)):
        if r % 2 == 0:
            cmds.append(("BACKGROUND", (0, r), (-1, r), zbg))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def _obs_box(text: str, width: float, styles: Dict[str, ParagraphStyle], accent: str = PALETTE["teal"]) -> Table:
    """Subtle tinted observation strip placed directly beneath each chart."""
    p = Paragraph(f"<b>Observation:</b> {esc(text)}", styles["obs"])
    tbl = Table([[p]], colWidths=[width])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface"])),
                ("LINEBEFORE", (0, 0), (0, -1), 2.8, colors.HexColor(accent)),
                ("LEFTPADDING", (0, 0), (-1, -1), 6.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6.0),
                ("TOPPADDING", (0, 0), (-1, -1), 3.6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    return tbl


def _kpi_strip(items: List[Tuple[str, str, str, str]], total_width: float, styles: Dict[str, ParagraphStyle]) -> Table:
    """Horizontal row of KPI cards: (label, big_value, subtext, top_accent_hex)."""
    n = len(items)
    gap = 0.10 * inch
    card_w = (total_width - gap * (n - 1)) / n
    cells = []
    col_widths = []
    cmds = [("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
    for i, (lbl, val, sub, accent) in enumerate(items):
        card = Table(
            [
                [Paragraph(esc(lbl.upper()), styles["kpi_lbl"])],
                [Paragraph(esc(val), styles["kpi_val"])],
                [Paragraph(esc(sub), styles["kpi_sub"])],
            ],
            colWidths=[card_w],
        )
        card.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface"])),
                    ("LINEABOVE", (0, 0), (-1, 0), 2.5, colors.HexColor(accent)),
                    ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor(PALETTE["border"])),
                    ("TOPPADDING", (0, 0), (-1, 0), 4.5),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 1),
                    ("TOPPADDING", (0, 1), (-1, 1), 0.5),
                    ("BOTTOMPADDING", (0, 1), (-1, 1), 0.5),
                    ("TOPPADDING", (0, 2), (-1, 2), 0),
                    ("BOTTOMPADDING", (0, 2), (-1, 2), 4.5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        cells.append(card)
        col_widths.append(card_w)
        if i < n - 1:
            cells.append("")
            col_widths.append(gap)
    tbl = Table([cells], colWidths=col_widths)
    tbl.setStyle(
        TableStyle(
            cmds + [("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]
        )
    )
    return tbl


def _rl_image_fit(img_path: Path, max_w: float, max_h: float) -> RLImage:
    """Scale a chart PNG proportionally to fit within (max_w, max_h) without distortion."""
    img = RLImage(str(img_path))
    iw, ih = float(img.imageWidth), float(img.imageHeight)
    ratio = min(max_w / iw, max_h / ih)
    img.drawWidth = iw * ratio
    img.drawHeight = ih * ratio
    img.hAlign = "CENTER"
    return img


def generate_pdf_report(
    df_clean: pd.DataFrame,
    results: AnalysisResults,
    output_pdf: Path,
) -> None:
    """Build the polished 7-page academic PDF report using ReportLab."""
    print_banner("SECTION 14: PDF REPORT GENERATION")

    fonts = _register_pdf_fonts()
    styles = _build_styles(fonts)
    f_reg, f_bold = fonts["regular"], fonts["bold"]

    page_w, page_h = A4  # 595.27 x 841.89 pt (8.27 x 11.69 in)
    margin_l = 0.45 * inch
    margin_r = 0.45 * inch
    content_w = page_w - margin_l - margin_r  # ~7.37 in

    # Canvas callbacks for Cover Page and Content Pages
    def draw_cover_bg(canvas, doc):
        canvas.saveState()
        # Full-bleed dark-navy hero banner at top
        banner_h = 3.88 * inch
        canvas.setFillColor(colors.HexColor(PALETTE["navy"]))
        canvas.rect(0, page_h - banner_h, page_w, banner_h, stroke=0, fill=1)

        # Subtle geometric decorative shapes in hero banner
        canvas.setFillColor(colors.HexColor(PALETTE["navy_mid"]))
        canvas.circle(page_w - 0.55 * inch, page_h - 0.70 * inch, 2.05 * inch, stroke=0, fill=1)
        canvas.setFillColor(colors.HexColor(PALETTE["teal"]))
        canvas.rect(0, page_h - banner_h - 0.08 * inch, page_w, 0.08 * inch, stroke=0, fill=1)

        # Decorative thin vertical accent line left of title block
        canvas.setFillColor(colors.HexColor("#38BDF8"))
        canvas.rect(margin_l, page_h - 3.30 * inch, 0.06 * inch, 2.08 * inch, stroke=0, fill=1)

        # Subtle bottom accent bar and page footer
        canvas.setFillColor(colors.HexColor(PALETTE["navy"]))
        canvas.rect(0, 0, page_w, 0.14 * inch, stroke=0, fill=1)
        canvas.setFont(f_reg, 7.2)
        canvas.setFillColor(colors.HexColor(PALETTE["muted"]))
        canvas.drawString(margin_l, 0.28 * inch, f"{PROJECT_SHORT_TITLE}  ·  Exploratory Data Analysis Report (No ML Model)")
        canvas.drawRightString(page_w - margin_r, 0.28 * inch, "Page 1 of 7")
        canvas.restoreState()

    def draw_content_chrome(canvas, doc):
        canvas.saveState()
        # Slim top header strip
        canvas.setStrokeColor(colors.HexColor(PALETTE["border"]))
        canvas.setLineWidth(0.55)
        y_hdr = page_h - 0.36 * inch
        canvas.line(margin_l, y_hdr - 0.04 * inch, page_w - margin_r, y_hdr - 0.04 * inch)
        canvas.setFont(f_bold, 6.8)
        canvas.setFillColor(colors.HexColor(PALETTE["navy"]))
        canvas.drawString(margin_l, y_hdr, "AUTOSCOPE")
        canvas.setFont(f_reg, 6.8)
        canvas.setFillColor(colors.HexColor(PALETTE["muted"]))
        canvas.drawString(margin_l + 0.72 * inch, y_hdr, "|   Exploratory Data Analysis of the Indian Used-Car Market")
        canvas.drawRightString(page_w - margin_r, y_hdr, f"{STUDENT_NAME}  ·  CarDekho Dataset (n = {results.clean_shape[0]:,})")

        # Footer
        y_ftr = 0.25 * inch
        canvas.line(margin_l, y_ftr + 0.13 * inch, page_w - margin_r, y_ftr + 0.13 * inch)
        canvas.setFont(f_reg, 6.7)
        canvas.setFillColor(colors.HexColor(PALETTE["muted"]))
        canvas.drawString(margin_l, y_ftr, f"AutoScope EDA Report  ·  Generated {REPORT_DATE_STR}  ·  All figures computed from verified public data")
        canvas.setFont(f_bold, 6.8)
        canvas.setFillColor(colors.HexColor(PALETTE["navy"]))
        canvas.drawRightString(page_w - margin_r, y_ftr, f"Page {doc.page} of 7")
        canvas.restoreState()

    cover_frame = Frame(
        margin_l, 0.52 * inch, content_w, page_h - 1.15 * inch,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="cover",
    )
    body_frame = Frame(
        margin_l, 0.48 * inch, content_w, page_h - 1.01 * inch,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="body",
    )

    doc = BaseDocTemplate(
        str(output_pdf),
        pagesize=A4,
        title=PROJECT_TITLE,
        author=STUDENT_NAME,
        subject="College-Level Exploratory Data Analysis (EDA) Report",
        leftMargin=margin_l,
        rightMargin=margin_r,
        topMargin=0.52 * inch,
        bottomMargin=0.46 * inch,
    )
    doc.addPageTemplates(
        [
            PageTemplate(id="Cover", frames=[cover_frame], onPage=draw_cover_bg),
            PageTemplate(id="Body", frames=[body_frame], onPage=draw_content_chrome),
        ]
    )

    story: List[object] = []

    # =========================================================================
    # PAGE 1 — COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 0.35 * inch))
    cover_hero = Table(
        [
            [Paragraph("PYTHON   ·   DATA ANALYTICS   ·   EXPLORATORY DATA ANALYSIS", styles["cover_pill"])],
            [Spacer(1, 0.14 * inch)],
            [Paragraph("AutoScope", ParagraphStyle("c_brand", fontName=f_bold, fontSize=34, leading=37, textColor=colors.white))],
            [Paragraph("Exploratory Data Analysis of the<br/>Indian Used-Car Market", ParagraphStyle("c_ttl", fontName=f_bold, fontSize=18.5, leading=22.5, textColor=colors.HexColor("#E0F2FE")))],
            [Spacer(1, 0.10 * inch)],
            [Paragraph(esc(PROJECT_SUBTITLE), styles["cover_sub"])],
        ],
        colWidths=[content_w - 0.30 * inch],
    )
    cover_hero.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(cover_hero)
    story.append(Spacer(1, 1.08 * inch))

    # KPI snapshot strip
    em = results.extra_metrics
    story.append(
        _kpi_strip(
            [
                ("Dataset Records", f"{results.raw_shape[0]:,} → {results.clean_shape[0]:,}", f"{results.duplicate_count_raw:,} exact dups removed", PALETTE["navy"]),
                ("Attributes", f"{results.raw_shape[1]} → {results.clean_shape[1]}", "Raw → engineered cols", PALETTE["blue"]),
                ("Unique Brands", f"{em['n_brands']}", f"{em['top1_brand']} leads ({em['top1_share']:.1f}%)", PALETTE["teal"]),
                ("Price Range (INR)", f"{format_inr_short(em['price_min_inr'])}–{format_inr_short(em['price_max_inr'])}", f"Median {format_inr_short(em['price_median_inr'])}", PALETTE["amber"]),
            ],
            content_w,
            styles,
        )
    )
    story.append(Spacer(1, 0.38 * inch))

    # Academic Metadata Card
    meta_hdr = Paragraph(
        "PROJECT &amp; SUBMISSION DETAILS",
        ParagraphStyle("mh", fontName=f_bold, fontSize=8.0, leading=10, textColor=colors.white),
    )
    meta_rows = [
        [meta_hdr, ""],
        [Paragraph("<b>Student Name</b>", styles["body_left"]), Paragraph(esc(STUDENT_NAME), styles["body_left"])],
        [Paragraph("<b>Batch</b>", styles["body_left"]), Paragraph(f"{esc(BATCH_LABEL)}  <i>(placeholder — replace before final submission if required)</i>", styles["body_left"])],
        [Paragraph("<b>Project Category</b>", styles["body_left"]), Paragraph(esc(PROJECT_CATEGORY) + " — <b>EDA-Only (No ML Model)</b>", styles["body_left"])],
        [Paragraph("<b>Project Title</b>", styles["body_left"]), Paragraph(esc(PROJECT_TITLE), styles["body_left"])],
        [Paragraph("<b>Dataset Name</b>", styles["body_left"]), Paragraph(esc(DATASET_NAME), styles["body_left"])],
        [Paragraph("<b>Original Source</b>", styles["body_left"]), Paragraph(f"{esc(DATASET_ORIGINAL_SOURCE)}  ·  {esc(DATASET_LICENSE)}", styles["body_left"])],
        [Paragraph("<b>Direct CSV Mirror</b>", styles["body_left"]), Paragraph(f"<font size=6.6>{esc(DATASET_URL)}</font>", styles["body_left"])],
        [Paragraph("<b>Dataset Access Date</b>", styles["body_left"]), Paragraph(f"{esc(ACCESS_DATE_UTC)} (UTC)", styles["body_left"])],
        [Paragraph("<b>Report Generated</b>", styles["body_left"]), Paragraph(esc(REPORT_DATE_STR), styles["body_left"])],
        [Paragraph("<b>Deliverable Scope</b>", styles["body_left"]), Paragraph("7 Charts (6 Chart Types)  ·  8 Evidence-Based Insights  ·  7-Page Report", styles["body_left"])],
    ]
    meta_tbl = Table(meta_rows, colWidths=[1.75 * inch, content_w - 1.75 * inch])
    meta_tbl.setStyle(
        TableStyle(
            [
                ("SPAN", (0, 0), (1, 0)),
                ("BACKGROUND", (0, 0), (1, 0), colors.HexColor(PALETTE["navy"])),
                ("TOPPADDING", (0, 0), (1, 0), 6.5),
                ("BOTTOMPADDING", (0, 0), (1, 0), 6.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 1), (-1, -1), 5.0),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 5.0),
                ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor(PALETTE["navy"])),
                ("LINEBELOW", (0, 1), (-1, -2), 0.4, colors.HexColor(PALETTE["border"])),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor(PALETTE["surface"])),
                ("BACKGROUND", (0, 4), (-1, 4), colors.HexColor(PALETTE["surface"])),
                ("BACKGROUND", (0, 6), (-1, 6), colors.HexColor(PALETTE["surface"])),
                ("BACKGROUND", (0, 8), (-1, 8), colors.HexColor(PALETTE["surface"])),
                ("BACKGROUND", (0, 10), (-1, 10), colors.HexColor(PALETTE["surface"])),
            ]
        )
    )
    story.append(meta_tbl)
    story.append(Spacer(1, 0.34 * inch))

    # Executive brief strip + TOC overview
    toc_card = Table(
        [
            [
                Paragraph("<b>REPORT CONTENTS</b>", ParagraphStyle("tc1", fontName=f_bold, fontSize=7.4, leading=9.5, textColor=colors.HexColor(PALETTE["navy"]))),
                Paragraph("<b>Page 2</b> — Introduction &amp; Dataset Overview", styles["body_small"]),
                Paragraph("<b>Page 5</b> — Visual EDA (Charts 1–3)", styles["body_small"]),
            ],
            [
                Paragraph("<b>AT A GLANCE</b>", ParagraphStyle("tc2", fontName=f_bold, fontSize=7.4, leading=9.5, textColor=colors.HexColor(PALETTE["teal"]))),
                Paragraph("<b>Page 3</b> — Data Quality &amp; Cleaning", styles["body_small"]),
                Paragraph("<b>Page 6</b> — Visual EDA (Charts 4–7)", styles["body_small"]),
            ],
            [
                Paragraph("<font color='#64748B'>Pandas · NumPy · Matplotlib · Seaborn · ReportLab</font>", styles["body_small"]),
                Paragraph("<b>Page 4</b> — Descriptive Statistics", styles["body_small"]),
                Paragraph("<b>Page 7</b> — Key Findings &amp; Conclusion", styles["body_small"]),
            ],
        ],
        colWidths=[2.65 * inch, 2.40 * inch, content_w - 5.05 * inch],
    )
    toc_card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface_blue"])),
                ("LINEBEFORE", (0, 0), (0, -1), 3.0, colors.HexColor(PALETTE["blue"])),
                ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor(PALETTE["border"])),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5.0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5.0),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(toc_card)

    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2 — INTRODUCTION AND DATASET OVERVIEW
    # =========================================================================
    story.append(_section_header("Section 01  ·  Context & Data Profile", "Introduction and Dataset Overview", styles, content_w))
    story.append(Spacer(1, 0.08 * inch))

    story.append(Paragraph("1.1  Project Objective &amp; Why Exploratory Data Analysis Matters", styles["h2"]))
    story.append(
        Paragraph(
            "India's pre-owned passenger-vehicle market spans entry-level hatchbacks, high-mileage diesel sedans, "
            "family SUVs, and flagship luxury imports. <b>AutoScope</b> applies systematic Exploratory Data Analysis (EDA) "
            "to real-world used-car listings to uncover structural patterns, pricing distributions, vehicle characteristics, "
            "feature relationships, outliers, and underlying data-quality defects. Rigorous EDA is an essential foundation "
            "of trustworthy analytics: without auditing duplicates, mixed units, invalid zeros, and skewed tails first, "
            "summary averages and charts can easily mislead decision-makers. This project is strictly <b>EDA-only</b>; "
            "no machine-learning model is built or trained.",
            styles["body"],
        )
    )

    story.append(Paragraph("1.2  Key Questions Investigated", styles["h2"]))
    q_left = [
        "•  Which car brands dominate listing supply in the dataset?",
        "•  Which fuel types are most common, and how do their prices compare?",
        "•  How are selling prices distributed (typical value, spread, skew)?",
        "•  How does vehicle age relate to resale pricing across segments?",
    ]
    q_right = [
        "•  Does distance driven relate strongly to selling price?",
        "•  Do Automatic and Manual vehicles show distinct price distributions?",
        "•  Which numerical features correlate most strongly with one another?",
        "•  Which established brands price highest, and which records are outliers?",
    ]
    q_tbl = Table(
        [[Paragraph("<br/>".join(q_left), styles["body_small"]), Paragraph("<br/>".join(q_right), styles["body_small"])]],
        colWidths=[content_w * 0.50, content_w * 0.50],
    )
    q_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface"])),
                ("LINEBEFORE", (0, 0), (0, -1), 2.5, colors.HexColor(PALETTE["teal"])),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(q_tbl)

    story.append(Paragraph("1.3  Dataset Provenance, Dimensions &amp; Currency Confirmation", styles["h2"]))
    prov_rows = [
        [Paragraph("<b>Dataset</b>", styles["tbl_cell_b"]), Paragraph(esc(DATASET_NAME), styles["tbl_cell"]),
         Paragraph("<b>Raw Shape</b>", styles["tbl_cell_b"]), Paragraph(f"{results.raw_shape[0]:,} rows × {results.raw_shape[1]} cols", styles["tbl_cell"])],
        [Paragraph("<b>Publisher</b>", styles["tbl_cell_b"]), Paragraph(esc(DATASET_ORIGINAL_SOURCE), styles["tbl_cell"]),
         Paragraph("<b>License</b>", styles["tbl_cell_b"]), Paragraph(esc(DATASET_LICENSE), styles["tbl_cell"])],
        [Paragraph("<b>Mirror URL</b>", styles["tbl_cell_b"]), Paragraph(f"<font size=5.7>{esc(DATASET_URL)}</font>", styles["tbl_cell"]),
         Paragraph("<b>Access Date</b>", styles["tbl_cell_b"]), Paragraph(f"{esc(ACCESS_DATE_UTC)} (UTC)", styles["tbl_cell"])],
        [Paragraph("<b>Price Unit</b>", styles["tbl_cell_b"]), Paragraph(esc(PRICE_CURRENCY_NOTE), styles["tbl_cell"]),
         Paragraph("<b>Year Span</b>", styles["tbl_cell_b"]), Paragraph(f"{int(df_clean['year'].min())}–{int(df_clean['year'].max())} (anchor: {results.reference_year})", styles["tbl_cell"])],
    ]
    prov_tbl = Table(prov_rows, colWidths=[0.85 * inch, 3.65 * inch, 0.85 * inch, content_w - 5.35 * inch])
    prov_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface_blue"])),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor(PALETTE["border"])),
                ("INNERGRID", (0, 0), (-1, -1), 0.35, colors.HexColor(PALETTE["border"])),
                ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
                ("TOPPADDING", (0, 0), (-1, -1), 3.2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(prov_tbl)

    story.append(Paragraph("1.4  Feature Dictionary &amp; Raw Data Types (13 Original Attributes)", styles["h2"]))
    feat_defs = [
        ("name", "str / object", "Categorical (Text)", "Full vehicle brand, model, and variant label (e.g., Maruti Swift Dzire VDI)."),
        ("year", "int64", "Numerical (Discrete)", "Model/purchase year reported in listing (range: 1983–2020)."),
        ("selling_price", "int64", "Numerical (Continuous)", "Listed asking price in raw Indian Rupees (INR / ₹; confirmed via Kaggle docs)."),
        ("km_driven", "int64", "Numerical (Continuous)", "Cumulative odometer distance recorded in kilometres."),
        ("fuel", "str / object", "Categorical (Nominal)", "Propulsion fuel type: Diesel, Petrol, CNG, or LPG."),
        ("seller_type", "str / object", "Categorical (Nominal)", "Listing channel: Individual, Dealer, or Trustmark Dealer."),
        ("transmission", "str / object", "Categorical (Binary)", "Gearbox configuration: Manual or Automatic."),
        ("owner", "str / object", "Categorical (Ordinal)", "Prior ownership tier (First through Fourth & Above Owner, Test Drive Car)."),
        ("mileage", "str / object", "Num-in-Text (Mixed Unit)", "Rated fuel efficiency stored as text ('kmpl' for Petrol/Diesel, 'km/kg' for CNG/LPG)."),
        ("engine", "str / object", "Num-in-Text", "Engine displacement stored as text with 'CC' unit suffix."),
        ("max_power", "str / object", "Num-in-Text", "Peak engine power output stored as text with 'bhp' suffix."),
        ("torque", "str / object", "Text (Compound)", "Peak torque and RPM rating with mixed 'Nm' and 'kgm' formats; retained as text."),
        ("seats", "float64", "Numerical (Discrete)", "Passenger seating capacity (nullable float in raw CSV; cast to Int64 after cleaning)."),
    ]
    fd_data = [[
        Paragraph("Column", styles["tbl_hdr"]),
        Paragraph("Raw Dtype", styles["tbl_hdr"]),
        Paragraph("Variable Type", styles["tbl_hdr"]),
        Paragraph("Description &amp; Units", styles["tbl_hdr"]),
    ]]
    for col, dt, vt, desc in feat_defs:
        fd_data.append([
            Paragraph(esc(col), styles["tbl_cell_b"]),
            Paragraph(esc(dt), styles["tbl_cell"]),
            Paragraph(esc(vt), styles["tbl_cell"]),
            Paragraph(esc(desc), styles["tbl_cell"]),
        ])
    story.append(_styled_table(fd_data, [0.95 * inch, 0.90 * inch, 1.40 * inch, content_w - 3.25 * inch], vpad=2.5))
    story.append(
        Paragraph(
            f"<i>Classification summary (raw CSV):</i> {len(results.num_cols_raw)} numerical columns "
            f"(year, selling_price, km_driven, seats) and {len(results.cat_cols_raw)} text/object columns "
            f"(5 true categorical/identifier fields plus 4 unit-embedded specification strings). After cleaning, "
            f"3 unit-embedded specs are parsed into numeric features alongside unit/derived fields "
            f"(<i>brand, mileage_value, mileage_unit, mileage_kmpl, engine_cc, max_power_bhp, vehicle_age, "
            f"selling_price_lakhs, km_anomaly_flag</i>) — <b>{results.clean_shape[1]} columns total</b>.",
            styles["caption"],
        )
    )

    story.append(Paragraph("1.5  Sample Records From the Raw Dataset (First 5 Listings)", styles["h2"]))
    s_data = [[
        Paragraph("Name", styles["tbl_hdr"]),
        Paragraph("Year", styles["tbl_hdr_c"]),
        Paragraph("Price (₹)", styles["tbl_hdr_r"]),
        Paragraph("Km Driven", styles["tbl_hdr_r"]),
        Paragraph("Fuel", styles["tbl_hdr_c"]),
        Paragraph("Trans.", styles["tbl_hdr_c"]),
        Paragraph("Mileage", styles["tbl_hdr_r"]),
        Paragraph("Engine", styles["tbl_hdr_r"]),
        Paragraph("Power", styles["tbl_hdr_r"]),
        Paragraph("Seats", styles["tbl_hdr_c"]),
    ]]
    for _, r in results.sample_records.iterrows():
        short_name = str(r["name"])
        if len(short_name) > 28:
            short_name = short_name[:26] + "…"
        s_data.append([
            Paragraph(esc(short_name), styles["tbl_cell"]),
            Paragraph(str(int(r["year"])), styles["tbl_cell_c"]),
            Paragraph(f"{int(r['selling_price']):,}", styles["tbl_cell_r"]),
            Paragraph(f"{int(r['km_driven']):,}", styles["tbl_cell_r"]),
            Paragraph(esc(r["fuel"]), styles["tbl_cell_c"]),
            Paragraph(esc(r["transmission"]), styles["tbl_cell_c"]),
            Paragraph(esc(r["mileage"]), styles["tbl_cell_r"]),
            Paragraph(esc(r["engine"]), styles["tbl_cell_r"]),
            Paragraph(esc(r["max_power"]), styles["tbl_cell_r"]),
            Paragraph(f"{int(r['seats'])}" if pd.notna(r["seats"]) else "NaN", styles["tbl_cell_c"]),
        ])
    story.append(
        _styled_table(
            s_data,
            [1.60 * inch, 0.42 * inch, 0.68 * inch, 0.68 * inch, 0.52 * inch, 0.56 * inch, 0.72 * inch, 0.66 * inch, 0.67 * inch, content_w - 6.51 * inch],
            vpad=2.8,
            hpad=3.2,
        )
    )
    story.append(
        Paragraph(
            "Note: Original raw CSV is kept unmodified in memory (df_raw) alongside the cleaned DataFrame for exact "
            "before/after verification. Seller type, owner, and torque columns are omitted from this preview for horizontal readability.",
            styles["caption"],
        )
    )

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3 — DATA QUALITY ASSESSMENT AND CLEANING
    # =========================================================================
    story.append(_section_header("Section 02  ·  Auditing & Preparation", "Data Quality Assessment and Cleaning", styles, content_w))
    story.append(Spacer(1, 0.08 * inch))

    story.append(
        _kpi_strip(
            [
                ("Before Cleaning", f"{results.raw_shape[0]:,} × {results.raw_shape[1]}", "Raw CSV records × cols", PALETTE["navy"]),
                ("Duplicates Dropped", f"{results.duplicate_count_raw:,}", f"{results.duplicate_pct_raw:.2f}% exact repeats", PALETTE["amber"]),
                ("After Cleaning", f"{results.clean_shape[0]:,} × {results.clean_shape[1]}", "Unique listings × cols", PALETTE["teal"]),
                ("NaN-Spec Rows Kept", f"{results.rows_with_any_missing_clean_core:,}", "No blind row deletion", PALETTE["blue"]),
            ],
            content_w,
            styles,
        )
    )
    story.append(Spacer(1, 0.08 * inch))

    story.append(Paragraph("2.1  Missing-Value &amp; Invalid-Value Audit (Raw vs. Post-Deduplication)", styles["h2"]))
    ma_data = [[
        Paragraph("Column", styles["tbl_hdr"]),
        Paragraph("Raw Missing", styles["tbl_hdr_r"]),
        Paragraph("Raw %", styles["tbl_hdr_r"]),
        Paragraph("Post-Dedup", styles["tbl_hdr_r"]),
        Paragraph("Post-Dedup %", styles["tbl_hdr_r"]),
        Paragraph("Issues Detected", styles["tbl_hdr"]),
        Paragraph("Cleaning Action", styles["tbl_hdr"]),
    ]]
    for _, r in results.missing_audit.iterrows():
        ma_data.append([
            Paragraph(esc(r["Column"]), styles["tbl_cell_b"]),
            Paragraph(f"{int(r['Raw Missing']):,}", styles["tbl_cell_r"]),
            Paragraph(f"{r['Raw %']:.2f}%", styles["tbl_cell_r"]),
            Paragraph(f"{int(r['Post-Dedup Missing']):,}", styles["tbl_cell_r"]),
            Paragraph(f"{r['Post-Dedup %']:.2f}%", styles["tbl_cell_r"]),
            Paragraph(esc(r["Issues Found"]), styles["tbl_cell"]),
            Paragraph(esc(r["Action"]), styles["tbl_cell"]),
        ])
    story.append(
        _styled_table(
            ma_data,
            [0.86 * inch, 0.64 * inch, 0.50 * inch, 0.66 * inch, 0.66 * inch, 2.28 * inch, content_w - 5.60 * inch],
            vpad=2.4,
            hpad=3.2,
        )
    )
    story.append(
        Paragraph(
            f"Note: {results.rows_with_any_missing_raw} raw rows ({results.rows_with_any_missing_dedup} post-dedup) "
            f"contain ≥1 missing value — largely the exact same ~208 older/discontinued listings missing the entire "
            f"technical-spec block (mileage, engine, max_power, torque, seats) simultaneously.",
            styles["caption"],
        )
    )

    story.append(Paragraph("2.2  Duplicate Records &amp; Categorical / Unit Inconsistencies", styles["h2"]))
    ws_desc = ", ".join(f"{v} {k}" for k, v in results.whitespace_issues.items()) or "none"
    inc_left = (
        f"<b>Exact &amp; Near Duplicates:</b> {results.duplicate_count_raw:,} rows "
        f"({results.duplicate_pct_raw:.2f}%) are exact duplicates across all 13 columns and were removed. "
        f"An additional {results.dup_excl_price_raw - results.duplicate_count_raw} rows share identical specs "
        f"except asking price; these are <i>retained</i> because distinct sellers or relistings legitimately quote different prices.<br/>"
        f"<b>Whitespace &amp; Brand Naming:</b> Leading/trailing whitespace occurred in {esc(ws_desc)} raw rows (stripped before dedup). "
        f"Splitting the first token of <i>name</i> fragments three multi-word marques, corrected via explicit mapping: "
        f"Land → Land Rover (6), Ashok → Ashok Leyland (1), and Force → Force Motors (6)."
    )
    inc_right = (
        f"<b>Mixed Units in Mileage:</b> <i>mileage</i> embeds two physically distinct units: "
        f"<b>kmpl</b> ({results.mileage_units_raw.get('kmpl', 0):,} raw Petrol/Diesel cars) and "
        f"<b>km/kg</b> ({results.mileage_units_raw.get('km/kg', 0):,} raw CNG/LPG cars). "
        f"Equating km/kg directly with kmpl would distort averages and correlations, so gas-fuel values are "
        f"isolated into <i>mileage_unit</i> and summarized separately.<br/>"
        f"<b>Placeholder / Zero Specs:</b> After deduplication, {results.invalid_mileage_zero_dedup} rows report "
        f"<i>0.0 kmpl</i>, {results.invalid_power_zero_dedup} report <i>max_power = 0</i>, and "
        f"{results.invalid_power_blank_dedup} record reads literally <i>' bhp'</i>. All are converted to NaN "
        f"while preserving the car's valid price, year, brand, and usage data."
    )
    inc_tbl = Table(
        [[Paragraph(inc_left, styles["body_small"]), Paragraph(inc_right, styles["body_small"])]],
        colWidths=[content_w * 0.50, content_w * 0.50],
    )
    inc_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface"])),
                ("LINEBEFORE", (0, 0), (0, -1), 2.5, colors.HexColor(PALETTE["blue"])),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(inc_tbl)

    story.append(Paragraph("2.3  Cleaning Decisions Log &amp; Rationale", styles["h2"]))
    cl_data = [[
        Paragraph("Cleaning Step", styles["tbl_hdr"]),
        Paragraph("Records Affected", styles["tbl_hdr"]),
        Paragraph("Justification / Analytical Impact", styles["tbl_hdr"]),
    ]]
    for step, impact, rationale in results.cleaning_log:
        cl_data.append([
            Paragraph(esc(step), styles["tbl_cell_b"]),
            Paragraph(esc(impact), styles["tbl_cell"]),
            Paragraph(esc(rationale), styles["tbl_cell"]),
        ])
    story.append(_styled_table(cl_data, [2.15 * inch, 1.72 * inch, content_w - 3.87 * inch], vpad=2.7, hpad=3.8))

    story.append(Paragraph("2.4  Notable Extreme &amp; Anomalous Records Audited (Retained, Not Blindly Deleted)", styles["h2"]))
    an_data = [[
        Paragraph("Category", styles["tbl_hdr"]),
        Paragraph("Vehicle Name", styles["tbl_hdr"]),
        Paragraph("Year", styles["tbl_hdr_c"]),
        Paragraph("Observed Value", styles["tbl_hdr"]),
        Paragraph("Assessment &amp; Handling", styles["tbl_hdr"]),
    ]]
    for _, r in results.flagged_anomalies.iterrows():
        vname = str(r["Vehicle Name"])
        if len(vname) > 34:
            vname = vname[:32] + "…"
        an_data.append([
            Paragraph(esc(r["Category"]), styles["tbl_cell_b"]),
            Paragraph(esc(vname), styles["tbl_cell"]),
            Paragraph(str(int(r["Year"])), styles["tbl_cell_c"]),
            Paragraph(esc(r["Observed Value"]), styles["tbl_cell"]),
            Paragraph(esc(r["Assessment"]), styles["tbl_cell"]),
        ])
    story.append(_styled_table(an_data, [0.95 * inch, 1.88 * inch, 0.42 * inch, 1.65 * inch, content_w - 4.90 * inch], vpad=2.6, hpad=3.5))

    story.append(Spacer(1, 0.06 * inch))
    # Explicit integrity statement
    story.append(
        _obs_box(
            "No blind listwise deletion and no global median/mode imputation were applied. Retaining all 6,926 unique "
            "listings preserves true market variance and exposes genuine luxury, commercial, and data-entry extremes; "
            "missing technical specs remain NaN and exact non-null sample sizes (n) are reported for every calculation. "
            "The raw DataFrame (df_raw) remains untouched for reproducible before/after checks.",
            content_w,
            styles,
            accent=PALETTE["navy"],
        )
    )

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4 — DESCRIPTIVE STATISTICS & MARKET BREAKDOWN
    # =========================================================================
    story.append(_section_header("Section 03  ·  Quantitative Summary", "Descriptive Statistics and Market Breakdown", styles, content_w))
    story.append(Spacer(1, 0.04 * inch))

    story.append(Paragraph("3.1  Numerical Descriptive Statistics (Cleaned Dataset, Pairwise Non-Null n)", styles["h2"]))
    ns_data = [[
        Paragraph("Feature", styles["tbl_hdr"]),
        Paragraph("n", styles["tbl_hdr_r"]),
        Paragraph("Mean", styles["tbl_hdr_r"]),
        Paragraph("Median", styles["tbl_hdr_r"]),
        Paragraph("Std Dev", styles["tbl_hdr_r"]),
        Paragraph("Min", styles["tbl_hdr_r"]),
        Paragraph("Q1", styles["tbl_hdr_r"]),
        Paragraph("Q3", styles["tbl_hdr_r"]),
        Paragraph("IQR", styles["tbl_hdr_r"]),
        Paragraph("Max", styles["tbl_hdr_r"]),
        Paragraph("Skew", styles["tbl_hdr_r"]),
    ]]
    for _, r in results.numeric_stats.iterrows():
        col = r["Column"]
        if col == "year":
            fmt = lambda v: f"{v:.0f}"
            fmt_std = lambda v: f"{v:.2f}"
        elif col in ("km_driven", "engine_cc"):
            fmt = lambda v: f"{v:,.0f}"
            fmt_std = fmt
        elif col == "seats":
            fmt = lambda v: f"{v:.1f}"
            fmt_std = fmt
        else:
            fmt = lambda v: f"{v:.2f}"
            fmt_std = fmt
        ns_data.append([
            Paragraph(esc(r["Feature"]), styles["tbl_cell_b"]),
            Paragraph(f"{int(r['Count']):,}", styles["tbl_cell_r"]),
            Paragraph(fmt(r["Mean"]), styles["tbl_cell_r"]),
            Paragraph(fmt(r["Median"]), styles["tbl_cell_r"]),
            Paragraph(fmt_std(r["Std"]), styles["tbl_cell_r"]),
            Paragraph(fmt(r["Min"]), styles["tbl_cell_r"]),
            Paragraph(fmt(r["Q1"]), styles["tbl_cell_r"]),
            Paragraph(fmt(r["Q3"]), styles["tbl_cell_r"]),
            Paragraph(fmt(r["IQR"]), styles["tbl_cell_r"]),
            Paragraph(fmt(r["Max"]), styles["tbl_cell_r"]),
            Paragraph(f"{r['Skewness']:.2f}", styles["tbl_cell_r"]),
        ])
    story.append(
        _styled_table(
            ns_data,
            [1.62 * inch, 0.45 * inch, 0.60 * inch, 0.56 * inch, 0.60 * inch, 0.48 * inch, 0.52 * inch, 0.54 * inch, 0.52 * inch, 0.63 * inch, content_w - 6.52 * inch],
            vpad=1.7,
            hpad=2.6,
        )
    )
    mk = results.mileage_kmkg_stats
    story.append(
        Paragraph(
            f"*CNG/LPG mileage (<b>km/kg</b>) kept separate from kmpl: n = {mk['count']} "
            f"(CNG: {mk['cng_count']}, LPG: {mk['lpg_count']}), mean = {mk['mean']:.2f} km/kg, "
            f"median = {mk['median']:.2f} km/kg, range = {mk['min']:.2f}–{mk['max']:.2f} km/kg.",
            styles["caption"],
        )
    )

    story.append(Paragraph("3.2  Key Categorical Frequency &amp; Price Distributions (n = 6,926)", styles["h2"]))

    def mini_cat_table(cat_col: str, price_df: pd.DataFrame, heading: str, width: float) -> Table:
        cdf = results.categorical_stats[cat_col].merge(
            price_df[[cat_col, "Median"]].rename(columns={cat_col: "Category"}),
            on="Category",
            how="left",
        )
        rows = [[
            Paragraph(esc(heading), styles["tbl_hdr"]),
            Paragraph("Count", styles["tbl_hdr_r"]),
            Paragraph("Share", styles["tbl_hdr_r"]),
            Paragraph("Med ₹L", styles["tbl_hdr_r"]),
        ]]
        for _, r in cdf.iterrows():
            rows.append([
                Paragraph(esc(r["Category"]), styles["tbl_cell"]),
                Paragraph(f"{int(r['Count']):,}", styles["tbl_cell_r"]),
                Paragraph(f"{r['Share %']:.1f}%", styles["tbl_cell_r"]),
                Paragraph(f"₹{r['Median']:.2f}" if pd.notna(r["Median"]) else "—", styles["tbl_cell_r"]),
            ])
        return _styled_table(rows, [width - 1.56 * inch, 0.50 * inch, 0.48 * inch, 0.58 * inch], header_bg=PALETTE["blue"], vpad=1.5, hpad=3.2)

    half_w = (content_w - 0.14 * inch) / 2.0
    cat_grid = Table(
        [
            [
                mini_cat_table("fuel", results.fuel_price_stats, "Fuel Type (4 unique)", half_w),
                "",
                mini_cat_table("transmission", results.trans_price_stats, "Transmission (2 unique)", half_w),
            ],
            [Spacer(1, 0.03 * inch), "", Spacer(1, 0.03 * inch)],
            [
                mini_cat_table("owner", results.owner_price_stats, "Owner Category (5 unique)", half_w),
                "",
                mini_cat_table("seller_type", results.seller_price_stats, "Seller Type (3 unique)", half_w),
            ],
        ],
        colWidths=[half_w, 0.14 * inch, half_w],
    )
    cat_grid.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(cat_grid)

    # Top 8 brands multivariate snapshot table
    story.append(Paragraph("3.3  Top 8 Brands — Volume Share, Automatic Adoption, Age &amp; Median Price", styles["h2"]))
    b8_merge = results.top_brands.head(8).merge(
        results.brand_trans_crosstab, left_on="Brand", right_on="brand", how="left"
    ).sort_values("Count", ascending=False)
    b8_data = [[
        Paragraph("Brand (of 32)", styles["tbl_hdr"]),
        Paragraph("Listings", styles["tbl_hdr_r"]),
        Paragraph("Share %", styles["tbl_hdr_r"]),
        Paragraph("Automatic %", styles["tbl_hdr_r"]),
        Paragraph("Median Age (yrs)", styles["tbl_hdr_r"]),
        Paragraph("Median Price (₹L)", styles["tbl_hdr_r"]),
    ]]
    for _, r in b8_merge.iterrows():
        b8_data.append([
            Paragraph(esc(r["Brand"]), styles["tbl_cell_b"]),
            Paragraph(f"{int(r['Count']):,}", styles["tbl_cell_r"]),
            Paragraph(f"{r['Share %']:.1f}%", styles["tbl_cell_r"]),
            Paragraph(f"{r['Automatic %']:.1f}%", styles["tbl_cell_r"]),
            Paragraph(f"{r['Median Age']:.1f}", styles["tbl_cell_r"]),
            Paragraph(f"₹{r['Median Price (L)']:.2f}", styles["tbl_cell_r"]),
        ])
    story.append(_styled_table(b8_data, [1.50 * inch, 0.85 * inch, 0.85 * inch, 1.25 * inch, 1.35 * inch, content_w - 5.80 * inch], vpad=1.5, hpad=4.0))

    story.append(Paragraph(f"3.4  Price Depreciation by Vehicle Age Cohort (Anchor Year: {results.reference_year})", styles["h2"]))
    ac_base = float(results.age_cohort_stats.iloc[0]["Median"])
    ac_data = [[
        Paragraph("Age Cohort", styles["tbl_hdr"]),
        Paragraph("Listings", styles["tbl_hdr_r"]),
        Paragraph("Share %", styles["tbl_hdr_r"]),
        Paragraph("Mean Price (₹L)", styles["tbl_hdr_r"]),
        Paragraph("Median Price (₹L)", styles["tbl_hdr_r"]),
        Paragraph("Change vs. 0–3 yrs", styles["tbl_hdr_r"]),
    ]]
    for idx_ac, r in results.age_cohort_stats.iterrows():
        pct_chg = ((float(r["Median"]) / ac_base) - 1.0) * 100.0
        chg_str = "Baseline" if idx_ac == 0 else f"{pct_chg:.1f}%"
        ac_data.append([
            Paragraph(esc(r["Age Cohort"]), styles["tbl_cell_b"]),
            Paragraph(f"{int(r['Count']):,}", styles["tbl_cell_r"]),
            Paragraph(f"{(r['Count'] / len(df_clean)) * 100:.1f}%", styles["tbl_cell_r"]),
            Paragraph(f"₹{r['Mean']:.2f}", styles["tbl_cell_r"]),
            Paragraph(f"₹{r['Median']:.2f}", styles["tbl_cell_r"]),
            Paragraph(chg_str, styles["tbl_cell_r"]),
        ])
    story.append(_styled_table(ac_data, [1.20 * inch, 0.90 * inch, 0.85 * inch, 1.40 * inch, 1.45 * inch, content_w - 5.80 * inch], header_bg=PALETTE["blue"], vpad=1.5, hpad=4.0))

    story.append(Paragraph("3.5  Statistical Outlier Audit (1.5 × IQR Fence Rule)", styles["h2"]))
    iqr_data = [[
        Paragraph("Feature", styles["tbl_hdr"]),
        Paragraph("Q1", styles["tbl_hdr_r"]),
        Paragraph("Q3", styles["tbl_hdr_r"]),
        Paragraph("IQR", styles["tbl_hdr_r"]),
        Paragraph("Lower Fence", styles["tbl_hdr_r"]),
        Paragraph("Upper Fence", styles["tbl_hdr_r"]),
        Paragraph("Low", styles["tbl_hdr_r"]),
        Paragraph("High", styles["tbl_hdr_r"]),
        Paragraph("Total %", styles["tbl_hdr_r"]),
    ]]
    for _, r in results.outlier_summary.iterrows():
        large = "Km" in r["Feature"] or "Engine" in r["Feature"]
        fn = (lambda v: f"{v:,.0f}") if large else (lambda v: f"{v:.2f}")
        iqr_data.append([
            Paragraph(esc(r["Feature"]), styles["tbl_cell_b"]),
            Paragraph(fn(r["Q1"]), styles["tbl_cell_r"]),
            Paragraph(fn(r["Q3"]), styles["tbl_cell_r"]),
            Paragraph(fn(r["IQR"]), styles["tbl_cell_r"]),
            Paragraph(fn(r["Lower Fence"]), styles["tbl_cell_r"]),
            Paragraph(fn(r["Upper Fence"]), styles["tbl_cell_r"]),
            Paragraph(f"{int(r['Low Outliers']):,}", styles["tbl_cell_r"]),
            Paragraph(f"{int(r['High Outliers']):,}", styles["tbl_cell_r"]),
            Paragraph(f"{r['Total %']:.1f}%", styles["tbl_cell_r"]),
        ])
    story.append(
        _styled_table(
            iqr_data,
            [1.45 * inch, 0.68 * inch, 0.68 * inch, 0.68 * inch, 0.80 * inch, 0.80 * inch, 0.56 * inch, 0.60 * inch, content_w - 6.25 * inch],
            header_bg=PALETTE["teal"],
            vpad=1.5,
            hpad=3.0,
        )
    )

    story.append(Paragraph("3.6  Notable Patterns &amp; Analytical Observations", styles["h2"]))
    em = results.extra_metrics
    td = results.trans_price_stats.set_index("transmission")
    story.append(
        Paragraph(
            f"<b>• Skewness &amp; Central Tendency:</b> Selling price (skewness {results.numeric_stats.iloc[0]['Skewness']:.2f}) "
            f"and kilometres driven (skewness {results.numeric_stats.iloc[3]['Skewness']:.2f}) are severely right-skewed, "
            f"making the <b>median and IQR</b> far more reliable indicators of a 'typical' vehicle than the mean and standard deviation. "
            f"Roughly {em['five_seater_pct']:.1f}% of non-null listings are 5-seaters, explaining why Q1 = Q3 = 5.0 and IQR = 0 "
            f"flags every non-5-seater (e.g., 7-seat SUVs) as a statistical fence outlier despite being completely genuine.<br/>"
            f"<b>• Multivariate Confounding:</b> Dealers list a much higher share of Automatic cars "
            f"({em['seller_auto_pct']['Dealer']:.1f}%) than Individual sellers ({em['seller_auto_pct']['Individual']:.1f}%), "
            f"and Automatic vehicles are both newer (median {em['trans_median_age']['Automatic']:.0f} vs. "
            f"{em['trans_median_age']['Manual']:.0f} yrs) and more powerful ({em['trans_median_power']['Automatic']:.0f} vs. "
            f"{em['trans_median_power']['Manual']:.0f} bhp). Thus, the ₹{td.loc['Automatic','Median'] - td.loc['Manual','Median']:.2f} L "
            f"median Automatic premium reflects combined segment, age, and brand effects — not gearbox alone.",
            styles["body"],
        )
    )

    story.append(PageBreak())

    # =========================================================================
    # PAGE 5 — VISUAL EXPLORATORY DATA ANALYSIS (PART I: CHARTS 1–3)
    # =========================================================================
    story.append(_section_header("Section 04  ·  Visual EDA (Part I)", "Univariate & Group-Comparison Visualisations", styles, content_w))
    story.append(Spacer(1, 0.10 * inch))

    for key, max_h, accent in [
        ("chart1", 2.52 * inch, PALETTE["navy"]),
        ("chart2", 2.50 * inch, PALETTE["blue"]),
        ("chart3", 2.54 * inch, PALETTE["teal"]),
    ]:
        story.append(_rl_image_fit(results.chart_paths[key], content_w, max_h))
        story.append(Spacer(1, 0.04 * inch))
        story.append(_obs_box(results.chart_observations[key], content_w, styles, accent=accent))
        if key != "chart3":
            story.append(Spacer(1, 0.18 * inch))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 6 — VISUAL EXPLORATORY DATA ANALYSIS (PART II: CHARTS 4–7)
    # =========================================================================
    story.append(_section_header("Section 04  ·  Visual EDA (Part II)", "Bivariate & Multivariate Visualisations", styles, content_w))
    story.append(Spacer(1, 0.08 * inch))

    story.append(_rl_image_fit(results.chart_paths["chart4"], content_w, 2.36 * inch))
    story.append(Spacer(1, 0.035 * inch))
    story.append(_obs_box(results.chart_observations["chart4"], content_w, styles, accent=PALETTE["amber_dark"]))
    story.append(Spacer(1, 0.13 * inch))

    story.append(_rl_image_fit(results.chart_paths["chart5"], content_w, 2.36 * inch))
    story.append(Spacer(1, 0.035 * inch))
    story.append(_obs_box(results.chart_observations["chart5"], content_w, styles, accent=PALETTE["blue"]))
    story.append(Spacer(1, 0.13 * inch))

    # Bottom dual-column row: Chart 6 (Heatmap) & Chart 7 (Top 10 Priciest Brands)
    col_gap = 0.15 * inch
    col_w = (content_w - col_gap) / 2.0
    bottom_row = Table(
        [
            [
                _rl_image_fit(results.chart_paths["chart6"], col_w, 2.55 * inch),
                "",
                _rl_image_fit(results.chart_paths["chart7"], col_w, 2.55 * inch),
            ],
            [Spacer(1, 0.03 * inch), "", Spacer(1, 0.03 * inch)],
            [
                _obs_box(results.chart_observations["chart6"], col_w, styles, accent=PALETTE["navy"]),
                "",
                _obs_box(results.chart_observations["chart7"], col_w, styles, accent=PALETTE["teal"]),
            ],
        ],
        colWidths=[col_w, col_gap, col_w],
    )
    bottom_row.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, 0), "BOTTOM"),
                ("VALIGN", (0, 2), (-1, 2), "TOP"),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(bottom_row)

    story.append(PageBreak())

    # =========================================================================
    # PAGE 7 — KEY FINDINGS, LIMITATIONS, CONCLUSION & FUTURE WORK
    # =========================================================================
    story.append(_section_header("Section 05  ·  Synthesis & Conclusion", "Key Findings, Limitations and Conclusion", styles, content_w))
    story.append(Spacer(1, 0.07 * inch))

    story.append(Paragraph("5.1  Eight Evidence-Based Key Insights (Computed Directly From Cleaned Data)", styles["h2"]))

    card_gap = 0.13 * inch
    card_w = (content_w - card_gap) / 2.0

    def insight_card(title: str, accent: str, body: str) -> Table:
        t = Table(
            [
                [Paragraph(esc(title), styles["insight_title"])],
                [Paragraph(esc(body), styles["insight_body"])],
            ],
            colWidths=[card_w],
        )
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface"])),
                    ("LINEBEFORE", (0, 0), (0, -1), 3.0, colors.HexColor(accent)),
                    ("BOX", (0, 0), (-1, -1), 0.35, colors.HexColor(PALETTE["border"])),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, 0), 4.2),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 0.8),
                    ("TOPPADDING", (0, 1), (-1, 1), 0),
                    ("BOTTOMPADDING", (0, 1), (-1, 1), 4.5),
                ]
            )
        )
        return t

    grid_rows = []
    for i in range(0, len(results.insights), 2):
        t1, a1, b1 = results.insights[i]
        t2, a2, b2 = results.insights[i + 1]
        grid_rows.append([insight_card(t1, a1, b1), "", insight_card(t2, a2, b2)])
        if i + 2 < len(results.insights):
            grid_rows.append([Spacer(1, 0.065 * inch), "", Spacer(1, 0.065 * inch)])

    ins_tbl = Table(grid_rows, colWidths=[card_w, card_gap, card_w])
    ins_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(ins_tbl)
    story.append(Spacer(1, 0.09 * inch))

    # Two-column block: Dataset Limitations & Challenges Encountered
    lim_text = (
        "• <b>Snapshot vintage (2020 max year):</b> Listing prices reflect ~2020 Indian market conditions "
        "(pre-EV surge, pre-inflation), not 2026 showroom values.<br/>"
        "• <b>No geographic or city variable:</b> Regional tax, road-condition, and metro vs. tier-2 demand "
        "differences cannot be isolated.<br/>"
        "• <b>Asking vs. final transaction price:</b> Listed prices typically exceed negotiated closing prices.<br/>"
        "• <b>Missing condition history:</b> No accident records, service logs, insurance status, colour, or "
        "BS emission-stage standardization across all rows.<br/>"
        "• <b>Small niche samples:</b> CNG (n=56), LPG (n=38), Test Drive Car (n=5), and several luxury marques "
        "(e.g., Land Rover n=6, MG n=3) carry wide sampling uncertainty.<br/>"
        "• <b>Platform bias:</b> CarDekho listings may under-represent informal rural transactions and fleets."
    )
    chal_text = (
        "• <b>Heavy exact duplication:</b> 1,202 repeated rows (14.8% of raw CSV) required early removal "
        "before computing counts, shares, or statistical tests.<br/>"
        "• <b>Heterogeneous unit strings:</b> <i>mileage</i> mixes kmpl and km/kg; <i>torque</i> blends "
        "Nm and kgm with RPM ranges and trailing spaces, precluding lossless single-unit parsing.<br/>"
        "• <b>Invalid numeric placeholders:</b> Literal <i>' bhp'</i> strings, zero horsepower, and zero "
        "mileage values required domain-informed masking rather than naïve string stripping.<br/>"
        "• <b>Distinguishing errors from genuine extremes:</b> Preserving authentic outliers (₹1 Cr Volvo, "
        "14-seat Winger, 1983 Willys) while flagging probable entry typos (1 km, 2.36M km).<br/>"
        "• <b>Extreme right-skew in plots:</b> Log axes and dual-scale panels were essential so budget "
        "and luxury segments remained legible simultaneously."
    )
    lc_tbl = Table(
        [
            [
                Paragraph("5.2  Dataset Limitations", ParagraphStyle("lch1", fontName=f_bold, fontSize=8.6, leading=10.5, textColor=colors.HexColor(PALETTE["navy"]))),
                "",
                Paragraph("5.3  Challenges Encountered", ParagraphStyle("lch2", fontName=f_bold, fontSize=8.6, leading=10.5, textColor=colors.HexColor(PALETTE["navy"]))),
            ],
            [
                Paragraph(lim_text, styles["body_small"]),
                "",
                Paragraph(chal_text, styles["body_small"]),
            ],
        ],
        colWidths=[card_w, card_gap, card_w],
    )
    lc_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 1), colors.HexColor(PALETTE["surface_amber"])),
                ("BACKGROUND", (2, 0), (2, 1), colors.HexColor(PALETTE["surface_blue"])),
                ("LINEABOVE", (0, 0), (0, 0), 2.2, colors.HexColor(PALETTE["amber"])),
                ("LINEABOVE", (2, 0), (2, 0), 2.2, colors.HexColor(PALETTE["blue"])),
                ("BOX", (0, 0), (0, 1), 0.35, colors.HexColor(PALETTE["border"])),
                ("BOX", (2, 0), (2, 1), 0.35, colors.HexColor(PALETTE["border"])),
                ("LEFTPADDING", (0, 0), (0, 1), 7),
                ("RIGHTPADDING", (0, 0), (0, 1), 6),
                ("LEFTPADDING", (2, 0), (2, 1), 7),
                ("RIGHTPADDING", (2, 0), (2, 1), 6),
                ("TOPPADDING", (0, 0), (-1, 0), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 2.0),
                ("TOPPADDING", (0, 1), (-1, 1), 0.5),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 5.0),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(lc_tbl)
    story.append(Spacer(1, 0.10 * inch))

    # 5.4 Overall Conclusion
    story.append(Paragraph("5.4  Overall Conclusion", styles["h2"]))
    concl_tbl = Table(
        [
            [
                Paragraph(
                    f"Exploratory analysis of <b>{results.clean_shape[0]:,} unique, audited Indian used-car listings</b> "
                    f"(from {results.raw_shape[0]:,} raw records) paints a clear portrait of a budget-oriented, brand-concentrated "
                    f"marketplace. A typical car lists around <b>{format_inr_short(em['price_median_inr'])}</b>, carries a manual "
                    f"gearbox, seats five, and hails from Maruti Suzuki, Hyundai, Mahindra, or Tata "
                    f"({em['top4_share']:.1f}% combined share). Higher listed prices are most strongly associated with "
                    f"greater engine output (<i>max_power_bhp</i>, <i>engine_cc</i>), diesel powertrains, automatic "
                    f"transmissions, first-owner provenance, and newer manufacturing years — though cross-attribute "
                    f"confounding means observational correlations do <i>not</i> prove causation. Equally important, "
                    f"auditing duplicates, mixed mileage units, zero placeholders, and odometer anomalies proved critical "
                    f"to ensuring every table, chart, and conclusion reflects genuine data quality.",
                    styles["body"],
                )
            ]
        ],
        colWidths=[content_w],
    )
    concl_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface_blue"])),
                ("LINEBEFORE", (0, 0), (0, -1), 3.4, colors.HexColor(PALETTE["navy"])),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(concl_tbl)
    story.append(Spacer(1, 0.08 * inch))

    # 5.5 Scope for Future Analysis
    story.append(Paragraph("5.5  Possible Future Analysis", styles["h2"]))
    story.append(
        Paragraph(
            "Future extensions — building strictly beyond this EDA-only baseline — could incorporate: "
            "(1) <b>city-level &amp; recent (2024–2026) listings</b> including electric and hybrid vehicles to measure "
            "inflation and EV adoption; (2) <b>regex normalization of compound torque strings</b> separating Nm and kgm "
            "at standardized peak RPM; (3) <b>brand- and segment-stratified depreciation curves</b> controlling for "
            "age, fuel, and transmission simultaneously; and (4) <b>formal statistical hypothesis tests or regression "
            "diagnostics</b> (only in a separate modelling study, outside this project's EDA-only scope).",
            styles["body"],
        )
    )
    story.append(Spacer(1, 0.08 * inch))

    # References & Reproducibility Box
    ref_tbl = Table(
        [
            [
                Paragraph(
                    f"<b>References &amp; Reproducibility:</b>  "
                    f"Original dataset: Nehal Birla, <i>Vehicle Dataset from CarDekho</i> (Kaggle; {esc(DATASET_LICENSE)}), "
                    f"<font size=6.0>{esc(DATASET_KAGGLE_REF)}</font>.  "
                    f"Direct CSV mirror accessed {esc(ACCESS_DATE_UTC)}: <font size=5.9>{esc(DATASET_URL)}</font>.  "
                    f"All metrics, charts, and PDF pages were generated programmatically by <b>Saravanan_Cars_EDA_Project.py</b> "
                    f"(Python {sys.version_info.major}.{sys.version_info.minor}, Pandas {pd.__version__}, "
                    f"NumPy {np.__version__}, Matplotlib {matplotlib.__version__}, Seaborn {sns.__version__}, ReportLab). "
                    f"Zero fabricated statistics; zero ML models trained.",
                    ParagraphStyle("ref", fontName=f_reg, fontSize=6.35, leading=8.4, textColor=colors.HexColor(PALETTE["gray_text"])),
                )
            ]
        ],
        colWidths=[content_w],
    )
    ref_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(PALETTE["surface"])),
                ("BOX", (0, 0), (-1, -1), 0.45, colors.HexColor(PALETTE["border"])),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ]
        )
    )
    story.append(ref_tbl)

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc.build(story)
    if not output_pdf.is_file() or output_pdf.stat().st_size == 0:
        raise RuntimeError(f"Failed to generate non-empty PDF report at {output_pdf}")
    print(f"PDF report generated: {output_pdf} ({output_pdf.stat().st_size / 1024:,.1f} KB)")


def export_dashboard_json(
    df_clean: pd.DataFrame,
    results: AnalysisResults,
    summary_path: Path = DEFAULT_WEB_SUMMARY_PATH,
    records_path: Path = DEFAULT_WEB_RECORDS_PATH,
) -> None:
    """
    Export Python-computed EDA statistics, chart-ready aggregations, verified insights,
    and cleaned vehicle records to JSON for the Next.js / Vercel dashboard.
    Reuses existing `results` and `df_clean` without duplicating statistical logic.
    """
    print_banner("WEB DASHBOARD JSON EXPORT")

    def _clean_val(val):
        if pd.isna(val):
            return None
        if isinstance(val, (np.integer,)):
            return int(val)
        if isinstance(val, (np.floating, float)):
            f = float(val)
            return round(f, 4) if np.isfinite(f) else None
        if isinstance(val, (np.bool_, bool)):
            return bool(val)
        return val

    em = results.extra_metrics
    # 1. Price distribution bins (Linear ₹0-₹30L & Log buckets across 100% of records)
    prices_l = df_clean["selling_price_lakhs"].dropna().to_numpy(dtype=float)
    p_focus = prices_l[prices_l <= 30.0]
    lin_edges = np.linspace(0, 30, 16)  # ₹2L buckets
    lin_counts, _ = np.histogram(p_focus, bins=lin_edges)
    linear_bins = [
        {
            "bucket": f"₹{int(lin_edges[i])}–{int(lin_edges[i + 1])}L",
            "minL": float(lin_edges[i]),
            "maxL": float(lin_edges[i + 1]),
            "count": int(lin_counts[i]),
            "sharePct": round((int(lin_counts[i]) / len(df_clean)) * 100.0, 2),
        }
        for i in range(len(lin_counts))
    ]

    log_specs = [
        ("< ₹1L", 0.0, 1.0),
        ("₹1–2L", 1.0, 2.0),
        ("₹2–4L", 2.0, 4.0),
        ("₹4–6L", 4.0, 6.0),
        ("₹6–10L", 6.0, 10.0),
        ("₹10–20L", 10.0, 20.0),
        ("₹20–40L", 20.0, 40.0),
        ("₹40L+", 40.0, float("inf")),
    ]
    log_bins = []
    for label, lo, hi in log_specs:
        cnt = int(((prices_l >= lo) & (prices_l < hi)).sum())
        log_bins.append(
            {
                "bucket": label,
                "count": cnt,
                "sharePct": round((cnt / len(df_clean)) * 100.0, 2),
            }
        )

    # 2. Brand volume (Top 15) enriched with median price & automatic share
    brand_auto = (
        df_clean.groupby("brand")["transmission"]
        .apply(lambda s: (s == "Automatic").mean() * 100.0)
        .to_dict()
    )
    brand_med = df_clean.groupby("brand")["selling_price_lakhs"].median().to_dict()
    brand_volume = [
        {
            "brand": str(r["Brand"]),
            "count": int(r["Count"]),
            "sharePct": round(float(r["Share %"]), 2),
            "medianPriceL": round(float(brand_med.get(r["Brand"], 0.0)), 2),
            "automaticPct": round(float(brand_auto.get(r["Brand"], 0.0)), 1),
        }
        for _, r in results.top_brands.head(15).iterrows()
    ]

    # 3. Fuel & Transmission breakdown
    km_by_fuel = em.get("median_km_by_fuel", {})
    fuel_breakdown = [
        {
            "fuel": str(r["fuel"]),
            "count": int(r["Count"]),
            "sharePct": round((int(r["Count"]) / len(df_clean)) * 100.0, 2),
            "mean": round(float(r["Mean"]), 2),
            "median": round(float(r["Median"]), 2),
            "q1": round(float(r["Q1"]), 2),
            "q3": round(float(r["Q3"]), 2),
            "min": round(float(r["Min"]), 2),
            "max": round(float(r["Max"]), 2),
            "medianKmDriven": int(km_by_fuel.get(r["fuel"], 0)),
        }
        for _, r in results.fuel_price_stats.iterrows()
    ]

    trans_age = em.get("trans_median_age", {})
    trans_pwr = em.get("trans_median_power", {})
    transmission_breakdown = [
        {
            "transmission": str(r["transmission"]),
            "count": int(r["Count"]),
            "sharePct": round((int(r["Count"]) / len(df_clean)) * 100.0, 2),
            "mean": round(float(r["Mean"]), 2),
            "median": round(float(r["Median"]), 2),
            "q1": round(float(r["Q1"]), 2),
            "q3": round(float(r["Q3"]), 2),
            "min": round(float(r["Min"]), 2),
            "max": round(float(r["Max"]), 2),
            "medianAge": float(trans_age.get(r["transmission"], 0.0)),
            "medianPowerBhp": round(float(trans_pwr.get(r["transmission"], 0.0)), 1),
        }
        for _, r in results.trans_price_stats.iterrows()
    ]

    # 4. Age vs Price (cohorts + per-age trend lines by transmission)
    base_cohort_med = float(results.age_cohort_stats.iloc[0]["Median"])
    age_cohorts = [
        {
            "cohort": str(r["Age Cohort"]),
            "count": int(r["Count"]),
            "sharePct": round((int(r["Count"]) / len(df_clean)) * 100.0, 1),
            "mean": round(float(r["Mean"]), 2),
            "median": round(float(r["Median"]), 2),
            "changePct": 0.0 if i == 0 else round(((float(r["Median"]) / base_cohort_med) - 1.0) * 100.0, 1),
        }
        for i, (_, r) in enumerate(results.age_cohort_stats.iterrows())
    ]

    m_trend = df_clean[df_clean["transmission"] == "Manual"].groupby("vehicle_age")["selling_price_lakhs"].agg(["count", "median"])
    a_trend = df_clean[df_clean["transmission"] == "Automatic"].groupby("vehicle_age")["selling_price_lakhs"].agg(["count", "median"])
    all_ages = sorted(set(m_trend.index).union(set(a_trend.index)))
    trend_by_age = []
    for age in all_ages:
        if age > 22:
            continue
        m_cnt = int(m_trend.loc[age, "count"]) if age in m_trend.index else 0
        a_cnt = int(a_trend.loc[age, "count"]) if age in a_trend.index else 0
        trend_by_age.append(
            {
                "age": int(age),
                "manualMedian": round(float(m_trend.loc[age, "median"]), 2) if m_cnt >= 5 else None,
                "manualCount": m_cnt,
                "automaticMedian": round(float(a_trend.loc[age, "median"]), 2) if a_cnt >= 5 else None,
                "automaticCount": a_cnt,
            }
        )

    # Deterministic representative sample (450 points + key extremes) for responsive browser scatter plots
    sample_idx = set(df_clean.sample(n=min(420, len(df_clean)), random_state=42).index.tolist())
    sample_idx.update(df_clean.index[df_clean["km_anomaly_flag"]].tolist())
    sample_idx.add(int(df_clean["selling_price"].idxmax()))
    sample_idx.add(int(df_clean["selling_price"].idxmin()))
    sample_idx.add(int(df_clean["vehicle_age"].idxmax()))
    scatter_sample = []
    for idx in sorted(sample_idx):
        row = df_clean.loc[idx]
        scatter_sample.append(
            {
                "name": str(row["name"]),
                "brand": str(row["brand"]),
                "age": int(row["vehicle_age"]),
                "year": int(row["year"]),
                "priceL": round(float(row["selling_price_lakhs"]), 2),
                "km": int(row["km_driven"]),
                "mileageKmpl": _clean_val(row["mileage_kmpl"]),
                "fuel": str(row["fuel"]),
                "transmission": str(row["transmission"]),
                "anomaly": bool(row["km_anomaly_flag"]),
            }
        )

    # Mileage (kmpl) vs Price binned summary (Petrol & Diesel only)
    kmpl_df = df_clean.dropna(subset=["mileage_kmpl"]).copy()
    kmpl_bins_spec = [
        ("< 12", 0.0, 12.0),
        ("12–16", 12.0, 16.0),
        ("16–20", 16.0, 20.0),
        ("20–24", 20.0, 24.0),
        ("24+", 24.0, 100.0),
    ]
    mileage_bins = []
    for lbl, lo, hi in kmpl_bins_spec:
        sub = kmpl_df[(kmpl_df["mileage_kmpl"] >= lo) & (kmpl_df["mileage_kmpl"] < hi)]
        mileage_bins.append(
            {
                "bucket": f"{lbl} kmpl",
                "count": int(len(sub)),
                "medianPriceL": round(float(sub["selling_price_lakhs"].median()), 2) if len(sub) else None,
                "meanPriceL": round(float(sub["selling_price_lakhs"].mean()), 2) if len(sub) else None,
            }
        )

    # 5. Average & Median Price by Brand (n >= 15)
    brand_price_ranked = [
        {
            "brand": str(r["brand"]),
            "count": int(r["Count"]),
            "mean": round(float(r["Mean"]), 2),
            "median": round(float(r["Median"]), 2),
            "q1": round(float(r["Q1"]), 2),
            "q3": round(float(r["Q3"]), 2),
        }
        for _, r in results.brand_price_ranked.iterrows()
    ]

    # 6. Correlation matrices
    corr_labels = list(results.pearson_corr.columns)
    pearson_grid = [
        [round(float(results.pearson_corr.iloc[i, j]), 3) for j in range(len(corr_labels))]
        for i in range(len(corr_labels))
    ]
    spearman_grid = [
        [round(float(results.spearman_corr.iloc[i, j]), 3) for j in range(len(corr_labels))]
        for i in range(len(corr_labels))
    ]

    # 7. Categorical tables
    categorical_tables = {}
    for col, key_name, p_df in [
        ("fuel", "fuel", results.fuel_price_stats),
        ("transmission", "transmission", results.trans_price_stats),
        ("owner", "owner", results.owner_price_stats),
        ("seller_type", "sellerType", results.seller_price_stats),
    ]:
        merged = results.categorical_stats[col].merge(
            p_df[[col, "Median", "Mean"]].rename(columns={col: "Category"}), on="Category", how="left"
        )
        categorical_tables[key_name] = [
            {
                "category": str(r["Category"]),
                "count": int(r["Count"]),
                "sharePct": round(float(r["Share %"]), 2),
                "medianPriceL": round(float(r["Median"]), 2),
                "meanPriceL": round(float(r["Mean"]), 2),
            }
            for _, r in merged.iterrows()
        ]

    summary_payload = {
        "meta": {
            "projectTitle": PROJECT_TITLE,
            "shortTitle": PROJECT_SHORT_TITLE,
            "subtitle": PROJECT_SUBTITLE,
            "studentName": STUDENT_NAME,
            "batchLabel": BATCH_LABEL,
            "category": PROJECT_CATEGORY,
            "datasetName": DATASET_NAME,
            "originalSource": DATASET_ORIGINAL_SOURCE,
            "kaggleUrl": DATASET_KAGGLE_REF,
            "mirrorUrl": DATASET_URL,
            "license": DATASET_LICENSE,
            "currencyNote": PRICE_CURRENCY_NOTE,
            "accessDateUtc": ACCESS_DATE_UTC,
            "reportDate": REPORT_DATE_STR,
            "referenceYear": int(results.reference_year),
            "minBrandSample": MIN_BRAND_SAMPLE_FOR_RANKING,
            "githubUrl": "https://github.com/Saravanan-Codez/AutoScope",
            "pdfPath": f"/{REPORT_FILENAME}",
        },
        "overview": {
            "rawRows": int(results.raw_shape[0]),
            "rawCols": int(results.raw_shape[1]),
            "cleanRows": int(results.clean_shape[0]),
            "cleanCols": int(results.clean_shape[1]),
            "uniqueBrands": int(em["n_brands"]),
            "topBrand": str(em["top1_brand"]),
            "topBrandSharePct": round(float(em["top1_share"]), 1),
            "top4SharePct": round(float(em["top4_share"]), 1),
            "duplicatesRemoved": int(results.duplicate_count_raw),
            "duplicatesPct": round(float(results.duplicate_pct_raw), 2),
            "missingSpecRowsRetained": int(results.rows_with_any_missing_clean_core),
            "meanPriceInr": round(float(em["price_mean_inr"]), 2),
            "medianPriceInr": round(float(em["price_median_inr"]), 2),
            "minPriceInr": int(em["price_min_inr"]),
            "maxPriceInr": int(em["price_max_inr"]),
            "meanPriceL": round(float(em["price_mean_inr"]) / 100_000.0, 2),
            "medianPriceL": round(float(em["price_median_inr"]) / 100_000.0, 2),
            "minPriceL": round(float(em["price_min_inr"]) / 100_000.0, 2),
            "maxPriceL": round(float(em["price_max_inr"]) / 100_000.0, 2),
            "p95PriceL": round(float(em["price_p95_inr"]) / 100_000.0, 2),
            "under10LPct": round(float(em["under_10l_pct"]), 1),
            "over30LCount": int(em["over_30l_count"]),
            "yearMin": int(df_clean["year"].min()),
            "yearMax": int(df_clean["year"].max()),
        },
        "cleaning": {
            "dupExclPrice": int(results.dup_excl_price_raw),
            "rowsMissingRaw": int(results.rows_with_any_missing_raw),
            "rowsMissingDedup": int(results.rows_with_any_missing_dedup),
            "rowsMissingCleanCore": int(results.rows_with_any_missing_clean_core),
            "mileageUnitsRaw": {str(k): int(v) for k, v in results.mileage_units_raw.items()},
            "invalidMileageZero": int(results.invalid_mileage_zero_dedup),
            "invalidPowerZero": int(results.invalid_power_zero_dedup),
            "invalidPowerBlank": int(results.invalid_power_blank_dedup),
            "missingAudit": [
                {
                    "column": str(r["Column"]),
                    "rawMissing": int(r["Raw Missing"]),
                    "rawPct": round(float(r["Raw %"]), 2),
                    "dedupMissing": int(r["Post-Dedup Missing"]),
                    "dedupPct": round(float(r["Post-Dedup %"]), 2),
                    "issues": str(r["Issues Found"]),
                    "action": str(r["Action"]),
                }
                for _, r in results.missing_audit.iterrows()
            ],
            "cleaningLog": [
                {"step": s, "impact": i, "rationale": r} for s, i, r in results.cleaning_log
            ],
            "flaggedAnomalies": [
                {
                    "category": str(r["Category"]),
                    "vehicleName": str(r["Vehicle Name"]),
                    "year": int(r["Year"]),
                    "observedValue": str(r["Observed Value"]),
                    "assessment": str(r["Assessment"]),
                }
                for _, r in results.flagged_anomalies.iterrows()
            ],
        },
        "descriptiveStats": {
            "numerical": [
                {
                    "feature": str(r["Feature"]),
                    "column": str(r["Column"]),
                    "count": int(r["Count"]),
                    "mean": round(float(r["Mean"]), 2),
                    "median": round(float(r["Median"]), 2),
                    "std": round(float(r["Std"]), 2),
                    "min": round(float(r["Min"]), 2),
                    "q1": round(float(r["Q1"]), 2),
                    "q3": round(float(r["Q3"]), 2),
                    "iqr": round(float(r["IQR"]), 2),
                    "max": round(float(r["Max"]), 2),
                    "skewness": round(float(r["Skewness"]), 2),
                }
                for _, r in results.numeric_stats.iterrows()
            ],
            "mileageKmkg": {
                k: (int(v) if "count" in k.lower() else round(float(v), 2))
                for k, v in results.mileage_kmkg_stats.items()
            },
            "categorical": categorical_tables,
            "outlierSummary": [
                {
                    "feature": str(r["Feature"]),
                    "q1": round(float(r["Q1"]), 2),
                    "q3": round(float(r["Q3"]), 2),
                    "iqr": round(float(r["IQR"]), 2),
                    "lowerFence": round(float(r["Lower Fence"]), 2),
                    "upperFence": round(float(r["Upper Fence"]), 2),
                    "lowOutliers": int(r["Low Outliers"]),
                    "highOutliers": int(r["High Outliers"]),
                    "totalPct": round(float(r["Total %"]), 2),
                }
                for _, r in results.outlier_summary.iterrows()
            ],
        },
        "charts": {
            "priceDistribution": {
                "linearBins": linear_bins,
                "logBins": log_bins,
                "omittedLuxuryCount": int(em["over_30l_count"]),
                "observation": results.chart_observations.get("chart2", ""),
            },
            "brandVolume": {
                "items": brand_volume,
                "observation": results.chart_observations.get("chart1", ""),
            },
            "fuelDistribution": {
                "items": fuel_breakdown,
                "observation": results.chart_observations.get("chart3", ""),
            },
            "transmissionDistribution": {
                "items": transmission_breakdown,
                "observation": results.chart_observations.get("chart3", ""),
            },
            "ageVsPrice": {
                "cohorts": age_cohorts,
                "trendByAge": trend_by_age,
                "scatterSample": scatter_sample,
                "pearsonR": round(float(results.pearson_corr.loc["Selling Price", "Vehicle Age"]), 3),
                "spearmanRho": round(float(results.spearman_corr.loc["Selling Price", "Vehicle Age"]), 3),
                "observation": results.chart_observations.get("chart4", ""),
            },
            "usageAndMileageVsPrice": {
                "kmPearsonR": round(float(results.pearson_corr.loc["Selling Price", "Km Driven"]), 3),
                "kmSpearmanRho": round(float(results.spearman_corr.loc["Selling Price", "Km Driven"]), 3),
                "kmObservation": results.chart_observations.get("chart5", ""),
                "mileagePearsonR": round(float(results.pearson_corr.loc["Selling Price", "Mileage (kmpl)*"]), 3),
                "mileageSpearmanRho": round(float(results.spearman_corr.loc["Selling Price", "Mileage (kmpl)*"]), 3),
                "mileageBins": mileage_bins,
                "mileageObservation": (
                    f"Across {len(kmpl_df):,} Petrol/Diesel vehicles, rated efficiency (kmpl) shows a weak negative "
                    f"linear correlation with price (r = {results.pearson_corr.loc['Selling Price', 'Mileage (kmpl)*']:.2f}), "
                    f"because smaller economy hatchbacks deliver high kmpl while heavier premium SUVs and sedans consume more fuel."
                ),
            },
            "brandPriceRanked": {
                "items": brand_price_ranked,
                "observation": results.chart_observations.get("chart7", ""),
            },
            "correlationMatrix": {
                "labels": corr_labels,
                "pearson": pearson_grid,
                "spearman": spearman_grid,
                "nKmpl": int(kmpl_df.shape[0]),
                "observation": results.chart_observations.get("chart6", ""),
            },
        },
        "insights": [
            {"id": idx, "title": title, "accent": accent, "body": body}
            for idx, (title, accent, body) in enumerate(results.insights, 1)
        ],
        "explorerMeta": {
            "totalRecords": int(len(df_clean)),
            "brands": sorted(df_clean["brand"].dropna().unique().tolist()),
            "fuels": sorted(df_clean["fuel"].dropna().unique().tolist()),
            "transmissions": sorted(df_clean["transmission"].dropna().unique().tolist()),
            "owners": sorted(df_clean["owner"].dropna().unique().tolist()),
            "sellerTypes": sorted(df_clean["seller_type"].dropna().unique().tolist()),
        },
    }

    # Export compact record array for Dataset Explorer
    records_list = []
    for idx, row in df_clean.iterrows():
        records_list.append(
            {
                "id": int(idx) + 1,
                "name": str(row["name"]),
                "brand": str(row["brand"]),
                "year": int(row["year"]),
                "age": int(row["vehicle_age"]),
                "price": int(row["selling_price"]),
                "priceL": round(float(row["selling_price_lakhs"]), 2),
                "km": int(row["km_driven"]),
                "fuel": str(row["fuel"]),
                "sellerType": str(row["seller_type"]),
                "transmission": str(row["transmission"]),
                "owner": str(row["owner"]),
                "mileage": _clean_val(row["mileage_value"]),
                "mileageUnit": _clean_val(row["mileage_unit"]),
                "engineCc": _clean_val(row["engine_cc"]),
                "powerBhp": _clean_val(row["max_power_bhp"]),
                "seats": _clean_val(row["seats"]),
                "kmAnomaly": bool(row["km_anomaly_flag"]),
            }
        )

    summary_path.parent.mkdir(parents=True, exist_ok=True)
    records_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    records_path.write_text(json.dumps(records_list, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    print(
        f"Exported dashboard JSON: {summary_path.name} ({summary_path.stat().st_size / 1024:,.1f} KB), "
        f"{records_path.name} ({records_path.stat().st_size / 1024:,.1f} KB)"
    )


# ==============================================================================
# SECTION 15: INTERACTIVE CLI, AUTOMATED MODE & FINAL EXECUTION SUMMARY
# ==============================================================================

@dataclass
class CliState:
    """Holds reusable in-memory analysis state for the interactive CLI session."""
    local_csv: Optional[str] = None
    output_pdf: Path = field(default_factory=lambda: DEFAULT_REPORT_PATH)
    force_refresh: bool = False
    export_json: bool = False
    df_raw: Optional[pd.DataFrame] = None
    df_clean: Optional[pd.DataFrame] = None
    results: AnalysisResults = field(default_factory=AnalysisResults)
    chart_dir: Optional[Path] = None
    is_ready: bool = False
    pdf_generated: bool = False
    last_run_seconds: float = 0.0

    def ensure_chart_dir(self) -> Path:
        if self.chart_dir is None or not self.chart_dir.exists():
            self.chart_dir = Path(tempfile.mkdtemp(prefix="autoscope_charts_"))
        return self.chart_dir

    def cleanup_temp_charts(self) -> None:
        if self.chart_dir is not None and self.chart_dir.exists():
            shutil.rmtree(self.chart_dir, ignore_errors=True)
            self.chart_dir = None


def _status_tag(kind: str, text: str) -> str:
    """Render a compact status badge (OK / WARN / ERR / INFO)."""
    if kind == "ok":
        return f"{UI.style(f'[{UI.ok}]', UI.BOLD, UI.GREEN)} {UI.safe_text(text)}"
    if kind == "warn":
        return f"{UI.style(f'[{UI.warn}]', UI.BOLD, UI.YELLOW)} {UI.safe_text(text)}"
    if kind == "err":
        return f"{UI.style(f'[{UI.err}]', UI.BOLD, UI.RED)} {UI.safe_text(text)}"
    return f"{UI.style(f'[{UI.info}]', UI.BOLD, UI.CYAN)} {UI.safe_text(text)}"


def _require_ready(state: CliState, section_name: str) -> bool:
    """Guard menu views that depend on completed pipeline results."""
    if state.is_ready and state.df_raw is not None and state.df_clean is not None:
        return True
    print()
    print(_status_tag("warn", f"Cannot display {section_name}: analysis pipeline has not run yet."))
    print(UI.style("    Select Option [1] 'Run Complete EDA Pipeline' first (or launch with --run-all).", UI.DIM))
    return False


def _print_key_value(rows: List[Tuple[str, str]], label_width: int = 24) -> None:
    for label, val in rows:
        lbl_s = UI.style(f"  {label:<{label_width}}", UI.DIM)
        print(f"{lbl_s} {UI.safe_text(val)}")


def _print_progress(step: int, total: int, label: str, detail: str = "") -> None:
    """Render a sleek single-line progress bar step indicator."""
    bar_w = 18
    filled = int(round((step / total) * bar_w))
    bar = UI.style(UI.bar_fill * filled, UI.CYAN) + UI.style(UI.bar_empty * (bar_w - filled), UI.DIM)
    suffix = f"  {UI.style(UI.safe_text(detail), UI.DIM)}" if detail else ""
    step_txt = UI.style(f"[{step}/{total}]", UI.BOLD, UI.CYAN)
    print(f"  {step_txt} {bar}  {UI.safe_text(label)}{suffix}", flush=True)


def _run_quiet_step(fn: Callable, *args, **kwargs):
    """Run an existing EDA function quietly; dump captured output if it raises."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            return fn(*args, **kwargs)
    except Exception:
        captured = buf.getvalue()
        if captured.strip():
            print(UI.safe_text(captured), file=sys.stderr)
        raise


def _print_final_summary(state: CliState) -> None:
    """Print structured completion summary matching both interactive & automated modes."""
    res = state.results
    pdf_kb = state.output_pdf.stat().st_size / 1024.0 if state.output_pdf.is_file() else 0.0
    print_banner("EXECUTION SUMMARY")
    print(_status_tag("ok", f"Pipeline completed in {state.last_run_seconds:.2f}s"))
    print()
    _print_key_value(
        [
            ("Dataset Source", f"{DATASET_NAME}"),
            ("Acquisition", res.csv_source_used),
            ("Raw Dimensions", f"{res.raw_shape[0]:,} rows x {res.raw_shape[1]} columns"),
            ("Cleaned Dimensions", f"{res.clean_shape[0]:,} rows x {res.clean_shape[1]} columns"),
            ("Duplicates Removed", f"{res.duplicate_count_raw:,} ({res.duplicate_pct_raw:.2f}%)"),
            ("Charts Generated", f"{len(res.chart_paths)} (6 distinct chart types; temp session cache)"),
            ("Evidence-Based Insights", f"{len(res.insights)}"),
            ("PDF Deliverable", f"{state.output_pdf} ({pdf_kb:,.1f} KB)"),
            ("Python Script", str(Path(__file__).resolve())),
        ]
    )


def print_menu(state: CliState) -> None:
    """Display the interactive AutoScope terminal menu and live session status."""
    w = 78
    rule = UI.style(UI.h * w, UI.DIM)
    if state.is_ready:
        pdf_tag = "PDF ready" if state.pdf_generated and state.output_pdf.is_file() else "PDF pending"
        status_line = _status_tag(
            "ok",
            f"Session Ready  |  {state.results.raw_shape[0]:,} -> {state.results.clean_shape[0]:,} rows  |  "
            f"{len(state.results.chart_paths)} charts  |  {len(state.results.insights)} insights  |  {pdf_tag}",
        )
    else:
        status_line = _status_tag("info", "Pipeline not yet run  |  Select [1] to load, clean, analyse & build PDF")

    print()
    print(f"  {status_line}")
    print(rule)
    print(f"  {UI.style('MAIN MENU', UI.BOLD, UI.WHITE)}")
    print()
    items = [
        ("1", "Run Complete EDA Pipeline", "Load, clean, analyse, chart & build PDF"),
        ("2", "Dataset Overview", "Dimensions, dtypes, feature split & sample"),
        ("3", "Data Quality Analysis", "Missing values, duplicates & cleaning log"),
        ("4", "Statistical Summary", "Descriptive stats, categories & age cohorts"),
        ("5", "Visualisation Summary", "All 7 charts, types & observations"),
        ("6", "Key Findings", "8 evidence-based insights with metrics"),
        ("7", "Generate PDF Report", "Build / regenerate Saravanan_Cars_EDA_Report.pdf"),
        ("0", "Exit", "Close AutoScope & clean temp files"),
    ]
    for key, title, desc in items:
        key_col = UI.YELLOW if key == "0" else UI.CYAN
        k_str = UI.style(f"[{key}]", UI.BOLD, key_col)
        t_str = UI.style(f"{title:<28}", UI.WHITE if key != "0" else UI.DIM)
        d_str = UI.style(desc, UI.DIM)
        print(f"    {k_str}  {t_str}  {d_str}")
    print(rule)


def run_complete_analysis(
    state: CliState,
    *,
    force_redownload: bool = False,
    show_summary: bool = True,
) -> bool:
    """Execute the complete existing EDA workflow with live progress indicators."""
    t_start = time.perf_counter()
    total_steps = 8
    print_banner("RUNNING COMPLETE EDA PIPELINE")

    try:
        # Step 1: Acquire & load dataset
        _print_progress(1, total_steps, "Acquiring dataset...", DATASET_NAME)
        csv_path, source_desc = _run_quiet_step(
            acquire_dataset,
            local_csv=state.local_csv,
            force_refresh=force_redownload or state.force_refresh,
        )
        df_raw = _run_quiet_step(load_raw_dataset, csv_path)
        results = AnalysisResults(csv_source_used=source_desc)

        # Step 2: Initial inspection
        _print_progress(2, total_steps, "Inspecting dataset schema...", f"{df_raw.shape[0]:,} x {df_raw.shape[1]}")
        _run_quiet_step(inspect_raw_dataset, df_raw, results)

        # Step 3: Data quality assessment
        _print_progress(3, total_steps, "Auditing missing values & duplicates...")
        _run_quiet_step(assess_data_quality, df_raw, results)

        # Step 4: Data cleaning (preserves df_raw untouched)
        _print_progress(4, total_steps, "Cleaning & engineering features...")
        df_clean = _run_quiet_step(clean_dataset, df_raw, results)

        # Step 5: Statistical analyses (descriptive + uni + bi + multi + outliers)
        _print_progress(5, total_steps, "Computing statistics, correlations & outliers...", f"{len(df_clean):,} rows")
        _run_quiet_step(compute_descriptive_statistics, df_clean, results)
        _run_quiet_step(perform_univariate_analysis, df_clean, results)
        _run_quiet_step(perform_bivariate_analysis, df_clean, results)
        _run_quiet_step(perform_multivariate_analysis, df_clean, results)
        _run_quiet_step(detect_outliers, df_clean, results)

        # Step 6: Generate charts (overwrite cleanly in single session temp dir)
        chart_dir = state.ensure_chart_dir()
        for stale in chart_dir.glob("*.png"):
            stale.unlink(missing_ok=True)
        _print_progress(6, total_steps, "Rendering 7 visualisations (6 chart types)...")
        _run_quiet_step(generate_charts, df_clean, chart_dir, results)

        # Step 7: Automated insights
        _print_progress(7, total_steps, "Generating evidence-based insights...")
        _run_quiet_step(generate_insights, df_clean, results)

        # Step 8: Build PDF report
        _print_progress(8, total_steps, "Building PDF report...", state.output_pdf.name)
        _run_quiet_step(generate_pdf_report, df_clean, results, state.output_pdf)

        # Optional Web Dashboard JSON + PDF sync when web/ directory exists or --export-json requested
        if state.export_json or (REPO_ROOT / "web").is_dir():
            _run_quiet_step(
                export_dashboard_json,
                df_clean,
                results,
                DEFAULT_WEB_SUMMARY_PATH,
                DEFAULT_WEB_RECORDS_PATH,
            )
            if (REPO_ROOT / "web" / "public").is_dir() and state.output_pdf.is_file():
                shutil.copy2(state.output_pdf, DEFAULT_WEB_PDF_COPY_PATH)

        state.df_raw = df_raw
        state.df_clean = df_clean
        state.results = results
        state.is_ready = True
        state.pdf_generated = state.output_pdf.is_file() and state.output_pdf.stat().st_size > 0
        state.last_run_seconds = time.perf_counter() - t_start

        if show_summary:
            _print_final_summary(state)
        return True
    except Exception as exc:
        print()
        print(_status_tag("err", f"Pipeline failed: {exc}"))
        return False


def display_dataset_overview(state: CliState) -> None:
    """Option 2: Show dimensions, columns, data types, feature counts, and sample rows."""
    if not _require_ready(state, "Dataset Overview"):
        return
    assert state.df_raw is not None and state.df_clean is not None
    res = state.results
    df_raw = state.df_raw

    print_banner("DATASET OVERVIEW")
    _print_key_value(
        [
            ("Dataset Name", DATASET_NAME),
            ("Original Source", DATASET_ORIGINAL_SOURCE),
            ("Price Unit", "Indian Rupees (INR / ₹; 1 L = 100,000)"),
            ("Raw Dimensions", f"{res.raw_shape[0]:,} rows x {res.raw_shape[1]} columns"),
            ("Cleaned Dimensions", f"{res.clean_shape[0]:,} rows x {res.clean_shape[1]} columns"),
            ("Numerical Cols (raw)", f"{len(res.num_cols_raw)}: {', '.join(res.num_cols_raw)}"),
            ("Text/Cat Cols (raw)", f"{len(res.cat_cols_raw)}: {', '.join(res.cat_cols_raw)}"),
            ("Normalized Brands", f"{state.df_clean['brand'].nunique()} unique marques"),
            ("Year Span", f"{int(state.df_clean['year'].min())} - {int(state.df_clean['year'].max())} (anchor: {res.reference_year})"),
        ]
    )

    print(f"\n  {UI.style('COLUMNS & RAW DATA TYPES', UI.BOLD, UI.CYAN)}")
    col_hdr = f"{'Column':<16} {'Raw Dtype':<12} {'Non-Null':>9} {'Unique':>8}  Kind"
    print(f"  {UI.style(col_hdr, UI.DIM)}")
    print(f"  {UI.style(UI.h * 66, UI.DIM)}")
    for col in df_raw.columns:
        nn = int(df_raw[col].notna().sum())
        nu = int(df_raw[col].nunique(dropna=True))
        kind = "Numerical" if col in res.num_cols_raw else "Categorical / Text"
        print(f"  {col:<16} {str(df_raw[col].dtype):<12} {nn:>9,} {nu:>8,}  {kind}")

    print(f"\n  {UI.style('SAMPLE RECORDS (FIRST 5 LISTINGS)', UI.BOLD, UI.CYAN)}")
    sample_cols = ["name", "year", "selling_price", "km_driven", "fuel", "transmission", "owner"]
    preview = res.sample_records[sample_cols].copy()
    preview["name"] = preview["name"].astype(str).str.slice(0, 26)
    with pd.option_context("display.max_columns", 10, "display.width", 110):
        for line in preview.to_string(index=False).splitlines():
            print(f"  {UI.safe_text(line)}")


def display_data_quality(state: CliState) -> None:
    """Option 3: Display missing values, duplicate counts, cleaning actions, and anomalies."""
    if not _require_ready(state, "Data Quality Analysis"):
        return
    res = state.results

    print_banner("DATA QUALITY ANALYSIS")
    _print_key_value(
        [
            ("Before Cleaning", f"{res.raw_shape[0]:,} rows x {res.raw_shape[1]} columns"),
            ("After Cleaning", f"{res.clean_shape[0]:,} rows x {res.clean_shape[1]} columns"),
            ("Exact Duplicates", f"{res.duplicate_count_raw:,} removed ({res.duplicate_pct_raw:.2f}% of raw rows)"),
            ("Same Specs, Diff Price", f"{res.dup_excl_price_raw - res.duplicate_count_raw:,} retained"),
            ("Rows w/ Any NaN (raw)", f"{res.rows_with_any_missing_raw:,} -> {res.rows_with_any_missing_dedup:,} post-dedup"),
            ("Rows w/ NaN Specs Kept", f"{res.rows_with_any_missing_clean_core:,} (no blind deletion / imputation)"),
            ("Mileage Mixed Units", f"kmpl={res.mileage_units_raw.get('kmpl', 0):,}, km/kg={res.mileage_units_raw.get('km/kg', 0):,}"),
            ("Invalid Zeros/Blanks", f"mileage=0: {res.invalid_mileage_zero_dedup}  |  power=0: {res.invalid_power_zero_dedup}  |  'bhp': {res.invalid_power_blank_dedup}"),
        ]
    )

    print(f"\n  {UI.style('MISSING-VALUE AUDIT (COLUMNS WITH MISSING DATA OR ISSUES)', UI.BOLD, UI.CYAN)}")
    miss_hdr = f"{'Column':<14} {'Raw Miss':>9} {'Raw %':>7} {'Dedup':>7} {'Dedup %':>8}  Action"
    print(f"  {UI.style(miss_hdr, UI.DIM)}")
    print(f"  {UI.style(UI.h * 74, UI.DIM)}")
    for _, r in res.missing_audit.iterrows():
        if int(r["Raw Missing"]) > 0 or r["Issues Found"] != "None detected":
            print(
                f"  {r['Column']:<14} {int(r['Raw Missing']):>9,} {r['Raw %']:>6.2f}% "
                f"{int(r['Post-Dedup Missing']):>7,} {r['Post-Dedup %']:>7.2f}%  {UI.safe_text(r['Action'])}"
            )

    print(f"\n  {UI.style('CLEANING DECISIONS LOG', UI.BOLD, UI.CYAN)}")
    for idx, (step, impact, rationale) in enumerate(res.cleaning_log, 1):
        print(f"  {UI.style(f'{idx}.', UI.BOLD, UI.CYAN)} {UI.style(UI.safe_text(step), UI.WHITE)}  --  {UI.safe_text(impact)}")
        print(f"     {UI.style(UI.safe_text(rationale), UI.DIM)}")

    print(f"\n  {UI.style('FLAGGED EXTREME & ANOMALOUS RECORDS (RETAINED)', UI.BOLD, UI.CYAN)}")
    for _, r in res.flagged_anomalies.iterrows():
        print(
            f"  {UI.bullet} {r['Category']:<17} {str(r['Vehicle Name'])[:28]:<28} ({int(r['Year'])})  "
            f"{UI.safe_text(r['Observed Value'])}  [{UI.safe_text(r['Assessment'])}]"
        )


def display_statistics(state: CliState) -> None:
    """Option 4: Show numerical descriptive stats, categorical shares, and age cohorts."""
    if not _require_ready(state, "Statistical Summary"):
        return
    res = state.results

    print_banner("STATISTICAL SUMMARY")
    print(f"  {UI.style('NUMERICAL DESCRIPTIVE STATISTICS (PAIRWISE NON-NULL n)', UI.BOLD, UI.CYAN)}")
    hdr = f"  {'Feature':<26} {'n':>6} {'Mean':>9} {'Median':>9} {'Std':>9} {'Min':>7} {'Q1':>8} {'Q3':>8} {'Max':>10}"
    print(UI.style(hdr, UI.DIM))
    print(f"  {UI.style(UI.h * 100, UI.DIM)}")
    for _, r in res.numeric_stats.iterrows():
        col = r["Column"]
        if col == "year":
            f_v = lambda v: f"{v:.0f}"
            f_s = lambda v: f"{v:.2f}"
        elif col in ("km_driven", "engine_cc"):
            f_v = lambda v: f"{v:,.0f}"
            f_s = f_v
        else:
            f_v = lambda v: f"{v:,.2f}"
            f_s = f_v
        print(
            f"  {UI.safe_text(r['Feature']):<26} {int(r['Count']):>6,} {f_v(r['Mean']):>9} "
            f"{f_v(r['Median']):>9} {f_s(r['Std']):>9} {f_v(r['Min']):>7} "
            f"{f_v(r['Q1']):>8} {f_v(r['Q3']):>8} {f_v(r['Max']):>10}"
        )

    mk = res.mileage_kmkg_stats
    print(
        UI.style(
            f"\n  *CNG/LPG mileage (km/kg, separate from kmpl): n={mk['count']} "
            f"(CNG={mk['cng_count']}, LPG={mk['lpg_count']}), mean={mk['mean']:.2f}, "
            f"median={mk['median']:.2f}, range={mk['min']:.2f}-{mk['max']:.2f} km/kg",
            UI.DIM,
        )
    )

    print(f"\n  {UI.style('KEY CATEGORICAL DISTRIBUTIONS', UI.BOLD, UI.CYAN)}")
    for col, label, pdf_tbl in [
        ("fuel", "Fuel Type", res.fuel_price_stats),
        ("transmission", "Transmission", res.trans_price_stats),
        ("owner", "Owner Category", res.owner_price_stats),
    ]:
        merged = res.categorical_stats[col].merge(
            pdf_tbl[[col, "Median"]].rename(columns={col: "Category"}), on="Category", how="left"
        )
        print(f"\n  {UI.style(label, UI.BOLD, UI.WHITE)}")
        for _, r in merged.iterrows():
            med_s = UI.safe_text(f"₹{r['Median']:.2f} L") if pd.notna(r["Median"]) else "N/A"
            print(f"    {r['Category']:<22} {int(r['Count']):>5,}  ({r['Share %']:>5.1f}%)   median: {med_s}")

    print(f"\n  {UI.style(f'PRICE BY VEHICLE AGE COHORT (ANCHOR YEAR: {res.reference_year})', UI.BOLD, UI.CYAN)}")
    base_med = float(res.age_cohort_stats.iloc[0]["Median"])
    for idx, r in res.age_cohort_stats.iterrows():
        chg = "baseline" if idx == 0 else f"{((float(r['Median']) / base_med) - 1.0) * 100:.1f}%"
        mean_str = UI.safe_text(f"₹{float(r['Mean']):.2f} L")
        med_str = UI.safe_text(f"₹{float(r['Median']):.2f} L")
        print(
            f"    {UI.safe_text(r['Age Cohort']):<12} n={int(r['Count']):>5,}   "
            f"mean={mean_str:>9}   "
            f"median={med_str:>9}   ({chg})"
        )


def display_visualisation_summary(state: CliState) -> None:
    """Option 5: Display generated chart count, titles, types, and real observations."""
    if not _require_ready(state, "Visualisation Summary"):
        return
    res = state.results

    print_banner("VISUALISATION SUMMARY")
    distinct_types = len({ctype for _, _, ctype in res.chart_meta})
    _print_key_value(
        [
            ("Charts Generated", f"{len(res.chart_paths)}"),
            ("Chart Type Coverage", f"{distinct_types} entries across 6 distinct chart types"),
            ("Storage Location", "Temporary session directory (auto-cleaned on exit)"),
        ]
    )
    print()
    for idx, (key, title, ctype) in enumerate(res.chart_meta, 1):
        path = res.chart_paths.get(key)
        exists = path is not None and path.is_file()
        status = UI.style("READY", UI.GREEN) if exists else UI.style("MISSING", UI.YELLOW)
        obs = res.chart_observations.get(key, "")
        print(
            f"  {UI.style(f'Chart {idx}', UI.BOLD, UI.CYAN)}  "
            f"{UI.style(UI.safe_text(title), UI.BOLD, UI.WHITE)}  "
            f"{UI.style(f'[{ctype}]', UI.DIM)}  ({status})"
        )
        for wrapped in textwrap.wrap(UI.safe_text(obs), width=74):
            print(f"     {UI.style(wrapped, UI.DIM)}")
        print()


def display_key_findings(state: CliState) -> None:
    """Option 6: Print all 8 evidence-based findings computed from the cleaned dataset."""
    if not _require_ready(state, "Key Findings"):
        return
    res = state.results

    print_banner(f"KEY FINDINGS ({len(res.insights)} EVIDENCE-BASED INSIGHTS)")
    for title, _, body in res.insights:
        print(f"  {UI.style(UI.safe_text(title), UI.BOLD, UI.CYAN)}")
        for wrapped in textwrap.wrap(UI.safe_text(body), width=74):
            print(f"    {wrapped}")
        print()


def handle_generate_pdf_report(state: CliState) -> None:
    """Option 7: Generate or regenerate the PDF report using existing analysis results."""
    if not _require_ready(state, "PDF Report Generation"):
        return
    assert state.df_clean is not None
    res = state.results

    print_banner("GENERATE PDF REPORT")
    # Reuse existing rendered chart PNGs when present; re-render only if missing
    missing_charts = [
        k for k in ("chart1", "chart2", "chart3", "chart4", "chart5", "chart6", "chart7")
        if k not in res.chart_paths or not res.chart_paths[k].is_file()
    ]
    try:
        if missing_charts:
            _print_progress(1, 2, "Re-rendering missing charts...", f"{len(missing_charts)} needed")
            chart_dir = state.ensure_chart_dir()
            _run_quiet_step(generate_charts, state.df_clean, chart_dir, res)
            _print_progress(2, 2, "Building PDF report...", state.output_pdf.name)
        else:
            _print_progress(1, 1, "Rebuilding PDF from existing analysis & charts...", state.output_pdf.name)

        _run_quiet_step(generate_pdf_report, state.df_clean, res, state.output_pdf)
        if state.output_pdf.is_file() and state.output_pdf.stat().st_size > 0:
            state.pdf_generated = True
            size_kb = state.output_pdf.stat().st_size / 1024.0
            print()
            print(_status_tag("ok", f"PDF report generated successfully ({size_kb:,.1f} KB)."))
            _print_key_value([("Output Path", str(state.output_pdf)), ("Reused Charts", "Yes" if not missing_charts else "Regenerated")])
        else:
            print(_status_tag("err", f"PDF file missing or empty at {state.output_pdf}"))
    except Exception as exc:
        print()
        print(_status_tag("err", f"PDF generation failed: {exc}"))


def parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="Saravanan_Cars_EDA_Project.py",
        description=(
            f"{CLI_NAME} — {CLI_TAGLINE} (v{CLI_VERSION}).\n"
            "Run without flags for the interactive terminal menu, or pass --run-all "
            "for non-interactive full pipeline execution."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--run-all",
        action="store_true",
        help="Automated mode: execute the complete EDA pipeline and build the PDF without prompts.",
    )
    parser.add_argument(
        "--csv",
        dest="local_csv",
        default=None,
        help="Optional local path to Car details v3.csv (fallback if offline).",
    )
    parser.add_argument(
        "--output",
        dest="output_pdf",
        default=str(DEFAULT_REPORT_PATH),
        help="Output PDF report path (default: Saravanan_Cars_EDA_Report.pdf next to script).",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Force re-download of the dataset from the public URL.",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI terminal colors and output plain text.",
    )
    parser.add_argument(
        "--export-json",
        action="store_true",
        help="Export structured JSON datasets for the Next.js web dashboard.",
    )
    return parser.parse_args()


def _pause_if_tty() -> None:
    if sys.stdin.isatty():
        try:
            input(UI.style("\n  Press Enter to return to the menu...", UI.DIM))
        except (EOFError, KeyboardInterrupt):
            pass


def run_interactive_cli(state: CliState) -> int:
    """Run the interactive menu loop until the user chooses Exit (0) or EOF."""
    print_banner()
    prompt_str = f"  {UI.style('Select an option [0-7]', UI.BOLD, UI.CYAN)} {UI.style(UI.arrow, UI.DIM)} "

    actions = {
        "2": display_dataset_overview,
        "3": display_data_quality,
        "4": display_statistics,
        "5": display_visualisation_summary,
        "6": display_key_findings,
        "7": handle_generate_pdf_report,
    }

    while True:
        print_menu(state)
        try:
            choice = input(prompt_str).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            print(_status_tag("info", "Session terminated cleanly."))
            return 0

        if choice == "0":
            print()
            print(_status_tag("ok", "Exiting AutoScope. Temporary chart cache cleaned."))
            return 0
        if choice == "1":
            run_complete_analysis(state, show_summary=True)
            _pause_if_tty()
        elif choice in actions:
            actions[choice](state)
            _pause_if_tty()
        elif choice == "":
            print(_status_tag("warn", "Please enter a menu option between 0 and 7."))
        else:
            print(_status_tag("err", f"Invalid option '{choice}'. Enter a digit from 0 to 7."))


def main() -> None:
    args = parse_cli_args()
    UI.configure(force_no_color=args.no_color)

    state = CliState(
        local_csv=args.local_csv,
        output_pdf=Path(args.output_pdf).resolve(),
        force_refresh=args.refresh,
        export_json=args.export_json,
    )
    atexit.register(state.cleanup_temp_charts)

    if args.run_all:
        print_banner()
        ok = run_complete_analysis(state, show_summary=True)
        state.cleanup_temp_charts()
        if not ok:
            sys.exit(1)
        return

    exit_code = run_interactive_cli(state)
    state.cleanup_temp_charts()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
