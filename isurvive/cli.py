from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from isurvive.biomes import (
    BiomeError,
    format_list,
    format_search,
    render_show,
    resolve_biome,
    search_biomes,
)
from isurvive.catalog import ROOT, catalog
from isurvive.costing import evaluate_catalog
from isurvive.dual_host import verify_tags
from isurvive.kit_check import add_kit_check_arguments, run_kit_check
from isurvive.offline_export import DEFAULT_OUT_NAME, ExportError, export_offline
from isurvive.quote_check import add_quote_check_arguments, run_quote_check
from isurvive.simulators.knowledge_loader import KnowledgeTamperError
from isurvive.wmm import (
    WmmError,
    decimal_year_from_date,
    field,
    format_field,
    parse_iso_date,
    today_utc,
    verify_against_noaa,
)


def _cmd_margin(_args: argparse.Namespace) -> int:
    rows = evaluate_catalog()
    bad = [row for row in rows if not row.ok]
    for row in rows:
        mark = "OK" if row.ok else "FAIL"
        print(
            f"{row.sku:12} {mark:4} landed={row.landed_cents:6} "
            f"price={row.price_cents:6} min={row.min_price_cents:6} "
            f"bom={row.bom_sum_cents:6} margin={row.gross_margin:.1%}"
        )
    if bad:
        print(f"{len(bad)} SKU(s) fail price >= landed / 0.70 or BOM mismatch", file=sys.stderr)
        return 1
    print(f"{len(rows)} SKU(s) pass margin floor")
    return 0


def _cmd_catalog(_args: argparse.Namespace) -> int:
    cat = catalog()
    payload = {
        "currency": cat.currency,
        "price_rule": cat.price_rule,
        "kits": [kit.public_dict() for kit in cat.kits],
    }
    json.dump(payload, sys.stdout, indent=2)
    print()
    return 0


def _cmd_verify(_args: argparse.Namespace) -> int:
    result = verify_tags()
    json.dump(result, sys.stdout, indent=2)
    print()
    return 0 if result.get("ok") else 1


def _cmd_biomes(args: argparse.Namespace) -> int:
    try:
        if args.biomes_cmd == "list":
            print(format_list())
            return 0
        if args.biomes_cmd == "search":
            hits = search_biomes(args.query, limit=args.limit)
            print(format_search(hits, args.query))
            return 0 if hits else 1
        if args.biomes_cmd == "show":
            doc = resolve_biome(args.slug)
            text = render_show(doc, section=args.section)
            sys.stdout.write(text if text.endswith("\n") else text + "\n")
            return 0
    except BiomeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print("error: unknown biomes command", file=sys.stderr)
    return 2


def _cmd_declination(args: argparse.Namespace) -> int:
    try:
        if args.verify:
            result = verify_against_noaa()
            if not result.ok:
                print(
                    f"WMM2025 verify FAILED: {len(result.mismatches)} mismatch(es) "
                    f"across {result.rows} NOAA test row(s)",
                    file=sys.stderr,
                )
                for line in result.mismatches:
                    print(line, file=sys.stderr)
                return 1
            print(f"WMM2025 verify OK: {result.rows} NOAA test values matched")
            if args.lat is None and args.lon is None:
                return 0
        if args.lat is None or args.lon is None:
            print("error: --lat and --lon are required unless --verify is used alone", file=sys.stderr)
            return 2
        iso = args.date
        day = parse_iso_date(iso) if iso else today_utc()
        iso = day.isoformat()
        year = decimal_year_from_date(day)
        result = field(args.lat, args.lon, args.alt_km, year)
        print(format_field(result, iso_date=iso))
        return 0
    except WmmError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _cmd_export_offline(args: argparse.Namespace) -> int:
    try:
        result = export_offline(args.out, write_sha256=args.write_sha256)
    except KnowledgeTamperError as exc:
        print(f"REFUSED: hash-checked knowledge verification failed: {exc}", file=sys.stderr)
        return 1
    except (ExportError, WmmError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {result.path}")
    print(f"bytes: {result.bytes}")
    print(f"modules: {result.modules}")
    print(f"biomes: {result.biomes}")
    print(f"flora: {result.flora}")
    print(f"fauna: {result.fauna}")
    print(f"first-aid: {result.first_aid}")
    print(f"sha256: {result.sha256}")
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    os.chdir(ROOT)
    host = args.host or os.environ.get("HOST", "127.0.0.1")
    port = int(args.port or os.environ.get("PORT", "8080"))
    try:
        from isurvive.hub import run_hub

        run_hub(host=host, port=port)
        return 0
    except ImportError:
        web = ROOT / "web"
        handler = SimpleHTTPRequestHandler
        os.chdir(web)
        server = ThreadingHTTPServer((host, port), handler)
        print(f"static fallback http://{host}:{port}")
        server.serve_forever()
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="isurvive")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("margin", help="enforce price >= landed / 0.70")
    sub.add_parser("catalog", help="print public kit catalog JSON")
    sub.add_parser("verify-host", help="GitHub + Origin remotes; tag SHAs must match")

    serve = sub.add_parser("serve", help="run the local hub")
    serve.add_argument("--host", default=None)
    serve.add_argument("--port", default=None)

    biomes = sub.add_parser("biomes", help="list, search, and read offline biome field supplements")
    biomes_sub = biomes.add_subparsers(dest="biomes_cmd", required=True)
    biomes_sub.add_parser("list", help="list the 12 biome supplements")
    search = biomes_sub.add_parser("search", help="case-insensitive offline search of biome supplements")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=20, help="maximum matching lines to print")
    show = biomes_sub.add_parser("show", help="print a biome supplement")
    show.add_argument("slug")
    show.add_argument("--section", default=None, help="print only a heading substring match")

    decl = sub.add_parser("declination", help="offline NOAA WMM2025 magnetic declination and dip")
    decl.add_argument("--lat", type=float, default=None, help="geodetic latitude, degrees")
    decl.add_argument("--lon", type=float, default=None, help="geodetic longitude, degrees")
    decl.add_argument("--alt-km", type=float, default=0.0, help="height above the WGS84 ellipsoid, km")
    decl.add_argument("--date", default=None, help="YYYY-MM-DD (default: today UTC)")
    decl.add_argument(
        "--verify",
        action="store_true",
        help="validate the solver against NOAA WMM2025_TEST_VALUES.txt",
    )

    export = sub.add_parser(
        "export-offline",
        help="write a single-file offline HTML survival guide",
    )
    export.add_argument(
        "--out",
        default=DEFAULT_OUT_NAME,
        help=f"output HTML path (default: ./{DEFAULT_OUT_NAME})",
    )
    export.add_argument(
        "--write-sha256",
        action="store_true",
        help="also write <out>.sha256 in sha256sum -c format",
    )

    quote = sub.add_parser(
        "quote-check",
        help="roll up a supplier quote against plain and fee-inclusive floors",
    )
    add_quote_check_arguments(quote)

    kit_check = sub.add_parser(
        "kit-check",
        help=(
            "launch-readiness preflight for the Hero kit storefront; "
            "pass --require-stripe-site before giving a public address to Stripe"
        ),
    )
    add_kit_check_arguments(kit_check)

    args = parser.parse_args(argv)
    if args.cmd == "margin":
        return _cmd_margin(args)
    if args.cmd == "catalog":
        return _cmd_catalog(args)
    if args.cmd == "verify-host":
        return _cmd_verify(args)
    if args.cmd == "serve":
        return _cmd_serve(args)
    if args.cmd == "biomes":
        return _cmd_biomes(args)
    if args.cmd == "declination":
        return _cmd_declination(args)
    if args.cmd == "export-offline":
        return _cmd_export_offline(args)
    if args.cmd == "quote-check":
        return run_quote_check(args)
    if args.cmd == "kit-check":
        return run_kit_check(args)
    parser.error("unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
