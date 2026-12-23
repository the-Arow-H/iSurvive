"""Supplier-quote landed-cost checker.

Pure stdlib. Reuses ``isurvive.kit_pricing`` for plain floors, Stripe
fee-inclusive ceil floors, and estimated fee math. Dollar inputs are
``Decimal`` or ``str`` only — never float.

A candidate ``--price`` PASSes only when it is at least the fee-inclusive
ceil floor and net contribution after the estimated Stripe fee still clears
the 30% rule. Illustrative retail snapshots do not replace supplier quotes.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from isurvive.kit_pricing import (
    cents_to_dollars,
    clears_min_margin,
    dollars_to_cents,
    fee_inclusive_floor_cents,
    net_contribution_cents,
    net_margin_ratio,
    plain_floor_cents,
    stripe_fee_cents,
)

STRIPE_FEE_NOTE = (
    "Estimated Stripe fees are 2.9% + $0.30. "
    "Illustrative retail snapshots do not replace supplier quotes."
)

ADDON_FLAGS = ("inbound", "packaging", "outbound", "labor", "reserve", "tax")


@dataclass(frozen=True)
class QuoteCheck:
    sku: str | None
    base_landed_cents: int
    inbound_cents: int
    packaging_cents: int
    outbound_cents: int
    labor_cents: int
    reserve_cents: int
    tax_cents: int
    total_landed_cents: int
    plain_floor_cents: int
    fee_inclusive_floor_cents: int
    price_cents: int | None
    stripe_fee_cents: int | None
    net_profit_cents: int | None
    net_margin: Decimal | None
    passed: bool | None

    def as_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "sku": self.sku,
            "base_landed_cents": self.base_landed_cents,
            "inbound_cents": self.inbound_cents,
            "packaging_cents": self.packaging_cents,
            "outbound_cents": self.outbound_cents,
            "labor_cents": self.labor_cents,
            "reserve_cents": self.reserve_cents,
            "tax_cents": self.tax_cents,
            "total_landed_cents": self.total_landed_cents,
            "total_landed": cents_to_dollars(self.total_landed_cents),
            "plain_floor_cents": self.plain_floor_cents,
            "plain_floor": cents_to_dollars(self.plain_floor_cents),
            "fee_inclusive_floor_cents": self.fee_inclusive_floor_cents,
            "fee_inclusive_floor": cents_to_dollars(self.fee_inclusive_floor_cents),
            "stripe_fee_note": STRIPE_FEE_NOTE,
        }
        if self.price_cents is not None:
            assert self.stripe_fee_cents is not None
            assert self.net_profit_cents is not None
            assert self.net_margin is not None
            assert self.passed is not None
            payload.update(
                {
                    "price_cents": self.price_cents,
                    "price": cents_to_dollars(self.price_cents),
                    "stripe_fee_cents": self.stripe_fee_cents,
                    "stripe_fee": cents_to_dollars(self.stripe_fee_cents),
                    "net_profit_cents": self.net_profit_cents,
                    "net_profit": cents_to_dollars(self.net_profit_cents),
                    "net_margin": f"{self.net_margin:.4f}",
                    "net_margin_pct": f"{self.net_margin:.2%}",
                    "pass": self.passed,
                    "result": "PASS" if self.passed else "FAIL",
                }
            )
        return payload


def parse_dollars(amount: object, name: str) -> int:
    """Parse a dollar amount into integer cents. Rejects floats and sub-cents."""
    if isinstance(amount, bool) or isinstance(amount, float):
        raise TypeError(f"{name} must be a dollar string or Decimal, not float")
    try:
        return dollars_to_cents(amount)
    except (TypeError, ValueError) as exc:
        raise type(exc)(f"{name}: {exc}") from exc


def _require_cents(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int number of cents")
    if value < 0:
        raise ValueError(f"{name} must be >= 0")
    return value


def evaluate_quote(
    *,
    landed_cents: int | None = None,
    landed: object | None = None,
    inbound: object = "0",
    packaging: object = "0",
    outbound: object = "0",
    labor: object = "0",
    reserve: object = "0",
    tax: object = "0",
    price: object | None = None,
    sku: str | None = None,
) -> QuoteCheck:
    if (landed_cents is None) == (landed is None):
        raise ValueError("provide exactly one of landed or landed_cents")
    if landed_cents is not None:
        base = _require_cents(landed_cents, "landed_cents")
    else:
        base = parse_dollars(landed, "landed")

    addons = {
        "inbound": parse_dollars(inbound, "inbound"),
        "packaging": parse_dollars(packaging, "packaging"),
        "outbound": parse_dollars(outbound, "outbound"),
        "labor": parse_dollars(labor, "labor"),
        "reserve": parse_dollars(reserve, "reserve"),
        "tax": parse_dollars(tax, "tax"),
    }
    total = base + sum(addons.values())
    plain = plain_floor_cents(total)
    inclusive = fee_inclusive_floor_cents(total)

    price_cents: int | None = None
    fee: int | None = None
    net: int | None = None
    margin: Decimal | None = None
    passed: bool | None = None
    if price is not None:
        price_cents = parse_dollars(price, "price")
        if price_cents <= 0:
            raise ValueError("price must be > 0")
        fee = stripe_fee_cents(price_cents)
        net = net_contribution_cents(price_cents, total)
        margin = net_margin_ratio(price_cents, total)
        passed = price_cents >= inclusive and clears_min_margin(price_cents, total)

    sku_value = sku.strip() if isinstance(sku, str) and sku.strip() else None
    return QuoteCheck(
        sku=sku_value,
        base_landed_cents=base,
        inbound_cents=addons["inbound"],
        packaging_cents=addons["packaging"],
        outbound_cents=addons["outbound"],
        labor_cents=addons["labor"],
        reserve_cents=addons["reserve"],
        tax_cents=addons["tax"],
        total_landed_cents=total,
        plain_floor_cents=plain,
        fee_inclusive_floor_cents=inclusive,
        price_cents=price_cents,
        stripe_fee_cents=fee,
        net_profit_cents=net,
        net_margin=margin,
        passed=passed,
    )


def format_quote(result: QuoteCheck) -> str:
    lines: list[str] = []
    if result.sku:
        lines.append(f"sku: {result.sku}")
    lines.append(
        f"landed: ${cents_to_dollars(result.total_landed_cents)} "
        f"({result.total_landed_cents} cents)"
    )
    if result.total_landed_cents != result.base_landed_cents:
        lines.append(
            f"base_landed: ${cents_to_dollars(result.base_landed_cents)} "
            f"({result.base_landed_cents} cents)"
        )
        lines.append(
            "addons: "
            f"inbound=${cents_to_dollars(result.inbound_cents)} "
            f"packaging=${cents_to_dollars(result.packaging_cents)} "
            f"outbound=${cents_to_dollars(result.outbound_cents)} "
            f"labor=${cents_to_dollars(result.labor_cents)} "
            f"reserve=${cents_to_dollars(result.reserve_cents)} "
            f"tax=${cents_to_dollars(result.tax_cents)}"
        )
    lines.append(
        f"plain_floor: ${cents_to_dollars(result.plain_floor_cents)} "
        f"({result.plain_floor_cents} cents)"
    )
    lines.append(
        f"fee_inclusive_floor: ${cents_to_dollars(result.fee_inclusive_floor_cents)} "
        f"({result.fee_inclusive_floor_cents} cents)"
    )
    if result.price_cents is not None:
        assert result.stripe_fee_cents is not None
        assert result.net_profit_cents is not None
        assert result.net_margin is not None
        assert result.passed is not None
        lines.append(
            f"price: ${cents_to_dollars(result.price_cents)} ({result.price_cents} cents)"
        )
        lines.append(
            f"stripe_fee: ${cents_to_dollars(result.stripe_fee_cents)} "
            f"({result.stripe_fee_cents} cents)"
        )
        lines.append(
            f"net_profit: ${cents_to_dollars(result.net_profit_cents)} "
            f"({result.net_profit_cents} cents)"
        )
        lines.append(f"net_margin: {result.net_margin:.2%}")
        lines.append("PASS" if result.passed else "FAIL")
    lines.append(STRIPE_FEE_NOTE)
    return "\n".join(lines) + "\n"


def add_quote_check_arguments(parser: argparse.ArgumentParser) -> None:
    landed = parser.add_mutually_exclusive_group(required=True)
    landed.add_argument(
        "--landed",
        help="base landed cost in dollars, e.g. 89.99 (Decimal; no floats)",
    )
    landed.add_argument(
        "--landed-cents",
        type=int,
        help="base landed cost in integer cents",
    )
    parser.add_argument("--inbound", default="0", help="inbound freight in dollars (default 0)")
    parser.add_argument(
        "--packaging", default="0", help="packaging / insert / labels in dollars (default 0)"
    )
    parser.add_argument("--outbound", default="0", help="outbound postage in dollars (default 0)")
    parser.add_argument("--labor", default="0", help="kitting labor in dollars (default 0)")
    parser.add_argument(
        "--reserve", default="0", help="return/warranty reserve in dollars (default 0)"
    )
    parser.add_argument("--tax", default="0", help="sales tax and related tax fees in dollars (default 0)")
    parser.add_argument("--price", default=None, help="candidate list price in dollars")
    parser.add_argument("--sku", default=None, help="optional SKU label")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")


def run_quote_check(args: argparse.Namespace) -> int:
    try:
        result = evaluate_quote(
            landed_cents=args.landed_cents,
            landed=args.landed,
            inbound=args.inbound,
            packaging=args.packaging,
            outbound=args.outbound,
            labor=args.labor,
            reserve=args.reserve,
            tax=args.tax,
            price=args.price,
            sku=args.sku,
        )
    except (TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        json.dump(result.as_dict(), sys.stdout, indent=2)
        print()
    else:
        sys.stdout.write(format_quote(result))

    if result.passed is False:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m isurvive quote-check",
        description=(
            "Roll up a supplier quote into landed cost, plain floor, and "
            "Stripe fee-inclusive ceil floor. " + STRIPE_FEE_NOTE
        ),
    )
    add_quote_check_arguments(parser)
    args = parser.parse_args(argv)
    return run_quote_check(args)


if __name__ == "__main__":
    raise SystemExit(main())
