"""Offline WMM2025 declination solver, NOAA test values, and CLI handling."""

from datetime import date

import pytest

from isurvive.cli import main
from isurvive.wmm import (
    WmmError,
    assert_valid_year,
    decimal_year_from_date,
    field,
    load_test_values,
    verify_against_noaa,
)


def test_decimal_year_new_year_and_midyear():
    assert decimal_year_from_date(date(2025, 1, 1)) == 2025.0
    mid = decimal_year_from_date(date(2027, 7, 2))
    assert 2027.49 < mid < 2027.51


def test_noaa_wmm2025_test_values_match():
    result = verify_against_noaa()
    assert result.rows == 12
    assert result.ok, result.mismatches
    for row in load_test_values():
        got = field(row.lat, row.lon, row.alt_km, row.decimal_year)
        assert abs(got.declination_deg - row.declination_deg) <= 0.01
        assert abs(got.inclination_deg - row.inclination_deg) <= 0.01
        assert abs(got.h_nt - row.h_nt) <= 0.2
        assert abs(got.f_nt - row.f_nt) <= 0.2


def test_out_of_range_years_raise():
    with pytest.raises(WmmError, match="outside WMM2025 validity"):
        assert_valid_year(2024.999)
    with pytest.raises(WmmError, match="outside WMM2025 validity"):
        assert_valid_year(2030.0)
    with pytest.raises(WmmError, match="outside WMM2025 validity"):
        field(0.0, 0.0, 0.0, 2024.0)


def test_cli_declination_prints_components(capsys):
    rc = main(
        [
            "declination",
            "--lat",
            "80.0",
            "--lon",
            "0.0",
            "--alt-km",
            "0.0",
            "--date",
            "2025-01-01",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "declination:" in out
    assert "1.28 deg E" in out
    assert "inclination (dip):" in out
    assert "horizontal intensity H:" in out
    assert "total intensity F:" in out


def test_cli_verify_flag(capsys):
    assert main(["declination", "--verify"]) == 0
    out = capsys.readouterr().out
    assert "WMM2025 verify OK: 12 NOAA test values matched" in out


def test_cli_out_of_range_date(capsys):
    rc = main(
        [
            "declination",
            "--lat",
            "35.6",
            "--lon",
            "-82.5",
            "--date",
            "2024-12-31",
        ]
    )
    assert rc == 2
    err = capsys.readouterr().err
    assert "outside WMM2025 validity" in err
    assert "2025.0" in err and "2030.0" in err


def test_cli_end_of_validity_2030_is_rejected(capsys):
    rc = main(["declination", "--lat", "0", "--lon", "0", "--date", "2030-01-01"])
    assert rc == 2
    err = capsys.readouterr().err
    assert "outside WMM2025 validity" in err


def test_cli_requires_lat_lon_without_verify(capsys):
    assert main(["declination"]) == 2
    err = capsys.readouterr().err
    assert "--lat and --lon are required" in err


def test_cli_bad_date_format(capsys):
    rc = main(["declination", "--lat", "0", "--lon", "0", "--date", "22-12-2026"])
    assert rc == 2
    err = capsys.readouterr().err
    assert "YYYY-MM-DD" in err


def test_east_west_label():
    east = field(39.739, -104.990, 1.609, 2026.97)
    west = field(35.595, -82.551, 0.65, 2026.97)
    assert east.declination_deg > 0
    assert east.declination_ew.endswith(" E")
    assert west.declination_deg < 0
    assert west.declination_ew.endswith(" W")
