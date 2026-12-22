"""Offline NOAA WMM2025 magnetic-field solver (stdlib only).

The spherical-harmonic algorithm matches the verified helpers in
``tools/wmm/wmm_*_check.py``. Coefficients and NOAA test values are read from
``tools/wmm/data/WMM2025COF/``. Valid for decimal years 2025.0 inclusive to
2030.0 exclusive.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path

from isurvive.catalog import ROOT

WMM_DIR = ROOT / "tools" / "wmm" / "data" / "WMM2025COF"
COF_PATH = WMM_DIR / "WMM.COF"
TEST_VALUES_PATH = WMM_DIR / "WMM2025_TEST_VALUES.txt"

MODEL_NAME = "WMM-2025"
EPOCH = 2025.0
VALID_FROM = 2025.0
VALID_UNTIL = 2030.0
DEGREE = 12

# NOAA published test-value tolerances used by tools/wmm and existing tests.
TOL_ANGLE_DEG = 0.01
TOL_FIELD_NT = 0.2

# WGS84 / WMM reference radii (km), same constants as tools/wmm helpers.
_A_REF = 6371.2
_A_WGS84 = 6378.137
_F_WGS84 = 1 / 298.257223563
_E2 = _F_WGS84 * (2 - _F_WGS84)


class WmmError(ValueError):
    """Raised when inputs or model files cannot be used."""


@dataclass(frozen=True)
class MagneticField:
    lat: float
    lon: float
    alt_km: float
    decimal_year: float
    declination_deg: float
    inclination_deg: float
    x_nt: float
    y_nt: float
    z_nt: float
    h_nt: float
    f_nt: float

    @property
    def declination_ew(self) -> str:
        hemi = "E" if self.declination_deg >= 0 else "W"
        return f"{abs(self.declination_deg):.2f} deg {hemi}"


@dataclass(frozen=True)
class TestValueRow:
    decimal_year: float
    alt_km: float
    lat: float
    lon: float
    x_nt: float
    y_nt: float
    z_nt: float
    h_nt: float
    f_nt: float
    inclination_deg: float
    declination_deg: float


@dataclass(frozen=True)
class VerifyResult:
    rows: int
    mismatches: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.mismatches


def decimal_year_from_date(value: date) -> float:
    start = date(value.year, 1, 1)
    end = date(value.year + 1, 1, 1)
    return value.year + (value - start).days / (end - start).days


def parse_iso_date(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise WmmError(f"date must be YYYY-MM-DD, got {text!r}") from exc


def today_utc() -> date:
    return datetime.now(timezone.utc).date()


def assert_valid_year(decimal_year: float) -> None:
    if decimal_year < VALID_FROM or decimal_year >= VALID_UNTIL:
        raise WmmError(
            f"date decimal year {decimal_year:.4f} is outside WMM2025 validity "
            f"{VALID_FROM:.1f}–{VALID_UNTIL:.1f} (2025-01-01 through 2029-12-31)"
        )


def _normalize_lon(lon: float) -> float:
    if lon < -180.0 or lon > 360.0:
        raise WmmError(f"longitude {lon} is outside -180..360 degrees")
    if lon > 180.0:
        return lon - 360.0
    return lon


def _validate_coords(lat: float, lon: float, alt_km: float) -> float:
    if lat < -90.0 or lat > 90.0:
        raise WmmError(f"latitude {lat} is outside -90..90 degrees")
    if alt_km < -1.0 or alt_km > 850.0:
        raise WmmError(f"altitude {alt_km} km is outside the WMM working range")
    return _normalize_lon(lon)


@lru_cache(maxsize=1)
def _load_coefficients(cof_path: str | None = None) -> tuple[float, list[list[float]], list[list[float]], list[list[float]], list[list[float]]]:
    path = Path(cof_path) if cof_path else COF_PATH
    if not path.is_file():
        raise WmmError(f"WMM coefficient file missing: {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise WmmError(f"WMM coefficient file is empty: {path}")
    header = lines[0].split()
    if len(header) < 2 or header[1] != MODEL_NAME:
        raise WmmError(f"unexpected WMM header in {path}: {lines[0]!r}")
    epoch = float(header[0])
    nmax = DEGREE
    g = [[0.0] * (nmax + 1) for _ in range(nmax + 1)]
    h = [[0.0] * (nmax + 1) for _ in range(nmax + 1)]
    gd = [[0.0] * (nmax + 1) for _ in range(nmax + 1)]
    hd = [[0.0] * (nmax + 1) for _ in range(nmax + 1)]
    for raw in lines[1:]:
        parts = raw.split()
        if len(parts) < 6:
            continue
        n, m = int(parts[0]), int(parts[1])
        if n > nmax:
            continue
        g[n][m], h[n][m], gd[n][m], hd[n][m] = map(float, parts[2:6])
    return epoch, g, h, gd, hd


def field(lat: float, lon: float, alt_km: float, decimal_year: float) -> MagneticField:
    """Compute the WMM2025 field at a geodetic point. Same math as tools/wmm."""
    lon = _validate_coords(lat, lon, alt_km)
    assert_valid_year(decimal_year)
    epoch, g, h, gd, hd = _load_coefficients()
    nmax = DEGREE
    dt = decimal_year - epoch

    phi = math.radians(lat)
    lam = math.radians(lon)
    rc = _A_WGS84 / math.sqrt(1 - _E2 * math.sin(phi) ** 2)
    p = (rc + alt_km) * math.cos(phi)
    zz = (rc * (1 - _E2) + alt_km) * math.sin(phi)
    r = math.hypot(p, zz)
    phic = math.asin(zz / r)
    ct, st = math.sin(phic), math.cos(phic)

    P = [[0.0] * (nmax + 2) for _ in range(nmax + 2)]
    dP = [[0.0] * (nmax + 2) for _ in range(nmax + 2)]
    P[0][0] = 1.0
    for n in range(1, nmax + 1):
        for m in range(0, n + 1):
            if n == m:
                P[n][m] = st * P[n - 1][m - 1]
                dP[n][m] = st * dP[n - 1][m - 1] + ct * P[n - 1][m - 1]
            elif n == 1 and m == 0:
                P[n][m] = ct * P[n - 1][m]
                dP[n][m] = ct * dP[n - 1][m] - st * P[n - 1][m]
            else:
                k = ((n - 1) ** 2 - m * m) / ((2 * n - 1) * (2 * n - 3))
                P[n][m] = ct * P[n - 1][m] - (k * P[n - 2][m] if n >= 2 else 0)
                dP[n][m] = ct * dP[n - 1][m] - st * P[n - 1][m] - (k * dP[n - 2][m] if n >= 2 else 0)

    S = [[0.0] * (nmax + 2) for _ in range(nmax + 2)]
    S[0][0] = 1.0
    for n in range(1, nmax + 1):
        S[n][0] = S[n - 1][0] * (2 * n - 1) / n
        for m in range(1, n + 1):
            S[n][m] = S[n][m - 1] * math.sqrt(((n - m + 1) * (1 if m > 1 else 2)) / (n + m))

    br = bt = bp = 0.0
    for n in range(1, nmax + 1):
        rr = (_A_REF / r) ** (n + 2)
        for m in range(0, n + 1):
            gg = g[n][m] + dt * gd[n][m]
            hh = h[n][m] + dt * hd[n][m]
            cm, sm = math.cos(m * lam), math.sin(m * lam)
            pn = S[n][m] * P[n][m]
            dpn = S[n][m] * dP[n][m]
            br += rr * (n + 1) * (gg * cm + hh * sm) * pn
            bt += -rr * (gg * cm + hh * sm) * dpn
            bp += rr * m * (gg * sm - hh * cm) * pn / st if abs(st) > 1e-10 else 0.0

    x = -bt
    y = bp
    z = -br
    psi = phic - phi
    xg = x * math.cos(psi) - z * math.sin(psi)
    zg = x * math.sin(psi) + z * math.cos(psi)
    h_nt = math.hypot(xg, y)
    f_nt = math.hypot(h_nt, zg)
    decl = math.degrees(math.atan2(y, xg))
    incl = math.degrees(math.atan2(zg, h_nt))
    return MagneticField(
        lat=lat,
        lon=lon,
        alt_km=alt_km,
        decimal_year=decimal_year,
        declination_deg=decl,
        inclination_deg=incl,
        x_nt=xg,
        y_nt=y,
        z_nt=zg,
        h_nt=h_nt,
        f_nt=f_nt,
    )


def load_test_values(path: Path | None = None) -> list[TestValueRow]:
    target = path or TEST_VALUES_PATH
    if not target.is_file():
        raise WmmError(f"WMM test-value file missing: {target}")
    rows: list[TestValueRow] = []
    for raw in target.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 11:
            raise WmmError(f"malformed WMM test-value line: {raw!r}")
        nums = [float(x) for x in parts[:11]]
        rows.append(
            TestValueRow(
                decimal_year=nums[0],
                alt_km=nums[1],
                lat=nums[2],
                lon=nums[3],
                x_nt=nums[4],
                y_nt=nums[5],
                z_nt=nums[6],
                h_nt=nums[7],
                f_nt=nums[8],
                inclination_deg=nums[9],
                declination_deg=nums[10],
            )
        )
    if not rows:
        raise WmmError(f"no test values in {target}")
    return rows


def verify_against_noaa(path: Path | None = None) -> VerifyResult:
    mismatches: list[str] = []
    rows = load_test_values(path)
    for row in rows:
        got = field(row.lat, row.lon, row.alt_km, row.decimal_year)
        checks = (
            ("D", row.declination_deg, got.declination_deg, TOL_ANGLE_DEG),
            ("I", row.inclination_deg, got.inclination_deg, TOL_ANGLE_DEG),
            ("X", row.x_nt, got.x_nt, TOL_FIELD_NT),
            ("Y", row.y_nt, got.y_nt, TOL_FIELD_NT),
            ("Z", row.z_nt, got.z_nt, TOL_FIELD_NT),
            ("H", row.h_nt, got.h_nt, TOL_FIELD_NT),
            ("F", row.f_nt, got.f_nt, TOL_FIELD_NT),
        )
        for name, expected, actual, tol in checks:
            if abs(expected - actual) > tol:
                mismatches.append(
                    f"{row.decimal_year} {row.alt_km} {row.lat} {row.lon} "
                    f"{name}: expected {expected} got {actual:.4f} (tol {tol})"
                )
    return VerifyResult(rows=len(rows), mismatches=tuple(mismatches))


def format_field(result: MagneticField, iso_date: str | None = None) -> str:
    date_bit = f"  date={iso_date}" if iso_date else ""
    lines = [
        f"{MODEL_NAME}{date_bit}  decimal_year={result.decimal_year:.4f}",
        f"lat={result.lat:.6f}  lon={result.lon:.6f}  alt_km={result.alt_km:.3f}",
        f"declination: {result.declination_ew}  ({result.declination_deg:+.2f})",
        f"inclination (dip): {result.inclination_deg:+.2f} deg",
        f"horizontal intensity H: {result.h_nt:.1f} nT",
        f"total intensity F: {result.f_nt:.1f} nT",
        f"X={result.x_nt:.1f} nT  Y={result.y_nt:.1f} nT  Z={result.z_nt:.1f} nT",
        "Positive declination is east of true north. Offline NOAA WMM2025; re-check near polar blackout zones.",
    ]
    if result.h_nt < 2000.0:
        lines.append(
            f"WARNING: horizontal intensity {result.h_nt:.1f} nT is below 2000 nT; "
            "compass declination is unreliable in this blackout zone."
        )
    return "\n".join(lines)
