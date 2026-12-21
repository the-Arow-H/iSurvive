"""Fee-inclusive kit floors and quote-status guards.

Stdlib only. Money stays in integer cents; ratios use Decimal.

Locked gross rule: price >= landed / (1 - min_margin), default min_margin 0.30.
Fee-inclusive rule: after an estimated Stripe fee, net contribution still
clears min_margin:

    (price - landed - stripe_fee(price)) / price >= min_margin

stripe_fee(price) is pct_fee * price + fixed_fee, with the percentage part
rounded half-up to the cent (standard US card pricing: 2.9% + $0.30).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DEFAULT_MIN_MARGIN = Decimal("0.30")
DEFAULT_PCT_FEE = Decimal("0.029")
DEFAULT_FIXED_FEE_CENTS = 30

QUOTE_ESTIMATE = "estimate"
QUOTE_VERIFIED = "verified_vendor_quote"
QUOTE_STATUSES = frozenset({QUOTE_ESTIMATE, QUOTE_VERIFIED})


@dataclass(frozen=True)
class BundleRollup:
    landed_cents: int
    plain_floor_cents: int
    fee_inclusive_floor_cents: int
    stripe_fee_cents: int
    stripe_fee_at_plain_floor_cents: int
    net_contribution_cents: int
    net_contribution_margin: Decimal
    net_after_fee_at_plain_floor_cents: int
    price_cents: int


@dataclass(frozen=True)
class SkuCheck:
    ok: bool
    errors: tuple[str, ...]


def _require_cents(value: object, name: str, *, allow_zero: bool = True) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int number of cents")
    if value < 0 or (value == 0 and not allow_zero):
        bound = "> 0" if not allow_zero else ">= 0"
        raise ValueError(f"{name} must be {bound}")
    return value


def _as_decimal(value: object, name: str) -> Decimal:
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError(f"{name} must be Decimal or str, not {type(value).__name__}")
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, str)):
        return Decimal(str(value))
    raise TypeError(f"{name} must be Decimal or str")


def _require_margin(min_margin: object) -> Decimal:
    margin = _as_decimal(min_margin, "min_margin")
    if margin < 0 or margin >= 1:
        raise ValueError("min_margin must be in [0, 1)")
    return margin


def _require_pct_fee(pct_fee: object) -> Decimal:
    fee = _as_decimal(pct_fee, "pct_fee")
    if fee < 0 or fee >= 1:
        raise ValueError("pct_fee must be in [0, 1)")
    return fee


def _ceil_div_cents(numerator: Decimal, denominator: Decimal) -> int:
    if denominator <= 0:
        raise ValueError("floor denominator must be > 0")
    return int((numerator / denominator).to_integral_value(rounding=ROUND_CEILING))


def dollars_to_cents(amount: object) -> int:
    """Parse a dollar amount into integer cents. Rejects sub-cent precision."""
    if isinstance(amount, bool) or isinstance(amount, float):
        raise TypeError("dollar amounts must be Decimal, int, or str — not float")
    dollars = _as_decimal(amount, "amount")
    cents = dollars * Decimal(100)
    if cents != cents.to_integral_value(rounding=ROUND_HALF_UP):
        raise ValueError(f"amount {amount!r} is not an exact cent value")
    as_int = int(cents)
    if as_int < 0:
        raise ValueError("amount must be >= 0")
    return as_int


def cents_to_dollars(cents: int) -> str:
    cents = _require_cents(cents, "cents")
    return f"{cents // 100}.{cents % 100:02d}"


def stripe_fee_cents(
    price_cents: int,
    pct_fee: Decimal | str = DEFAULT_PCT_FEE,
    fixed_fee_cents: int = DEFAULT_FIXED_FEE_CENTS,
) -> int:
    """Estimated Stripe fee in cents: half-up(pct_fee * price) + fixed_fee."""
    price_cents = _require_cents(price_cents, "price_cents")
    pct = _require_pct_fee(pct_fee)
    fixed = _require_cents(fixed_fee_cents, "fixed_fee_cents")
    pct_part = (Decimal(price_cents) * pct).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(pct_part) + fixed


def net_contribution_cents(
    price_cents: int,
    landed_cents: int,
    pct_fee: Decimal | str = DEFAULT_PCT_FEE,
    fixed_fee_cents: int = DEFAULT_FIXED_FEE_CENTS,
) -> int:
    price_cents = _require_cents(price_cents, "price_cents")
    landed_cents = _require_cents(landed_cents, "landed_cents")
    return price_cents - landed_cents - stripe_fee_cents(
        price_cents, pct_fee=pct_fee, fixed_fee_cents=fixed_fee_cents
    )


def net_margin_ratio(
    price_cents: int,
    landed_cents: int,
    pct_fee: Decimal | str = DEFAULT_PCT_FEE,
    fixed_fee_cents: int = DEFAULT_FIXED_FEE_CENTS,
) -> Decimal:
    price_cents = _require_cents(price_cents, "price_cents", allow_zero=False)
    net = net_contribution_cents(
        price_cents,
        landed_cents,
        pct_fee=pct_fee,
        fixed_fee_cents=fixed_fee_cents,
    )
    return Decimal(net) / Decimal(price_cents)


def clears_min_margin(
    price_cents: int,
    landed_cents: int,
    min_margin: Decimal | str = DEFAULT_MIN_MARGIN,
    pct_fee: Decimal | str = DEFAULT_PCT_FEE,
    fixed_fee_cents: int = DEFAULT_FIXED_FEE_CENTS,
) -> bool:
    """True when (price - landed - stripe_fee(price)) / price >= min_margin."""
    margin = _require_margin(min_margin)
    if price_cents <= 0:
        return False
    return net_margin_ratio(
        price_cents,
        landed_cents,
        pct_fee=pct_fee,
        fixed_fee_cents=fixed_fee_cents,
    ) >= margin


def plain_floor_cents(
    landed_cents: int,
    min_margin: Decimal | str = DEFAULT_MIN_MARGIN,
) -> int:
    """Smallest integer-cent price with (price - landed) / price >= min_margin."""
    landed_cents = _require_cents(landed_cents, "landed_cents")
    margin = _require_margin(min_margin)
    keep = Decimal(1) - margin
    return _ceil_div_cents(Decimal(landed_cents), keep)


def fee_inclusive_floor_cents(
    landed_cents: int,
    min_margin: Decimal | str = DEFAULT_MIN_MARGIN,
    pct_fee: Decimal | str = DEFAULT_PCT_FEE,
    fixed_fee_cents: int = DEFAULT_FIXED_FEE_CENTS,
) -> int:
    """Fee-inclusive floor in integer cents.

    Starts from ceil((landed + fixed_fee) / (1 - min_margin - pct_fee)), then
    walks up one cent at a time if half-up fee rounding would otherwise leave
    net contribution under the margin floor. The published price always
    satisfies (price - landed - stripe_fee(price)) / price >= min_margin.
    """
    landed_cents = _require_cents(landed_cents, "landed_cents")
    margin = _require_margin(min_margin)
    pct = _require_pct_fee(pct_fee)
    fixed = _require_cents(fixed_fee_cents, "fixed_fee_cents")
    denom = Decimal(1) - margin - pct
    if denom <= 0:
        raise ValueError("pct_fee must be < 1 - min_margin")

    price = _ceil_div_cents(Decimal(landed_cents + fixed), denom)
    plain = plain_floor_cents(landed_cents, min_margin=margin)
    if price < plain:
        price = plain
    if price == 0:
        # Zero landed and zero fees: the plain floor is already 0.
        if fixed == 0 and pct == 0:
            return 0
        price = 1

    # Half-up fee rounding can cost up to half a cent versus the continuous
    # model; a short walk restores the cent-level invariant.
    for _ in range(8):
        if clears_min_margin(
            price,
            landed_cents,
            min_margin=margin,
            pct_fee=pct,
            fixed_fee_cents=fixed,
        ):
            return price
        price += 1
    raise RuntimeError("fee-inclusive floor failed to converge")


def _item_landed_cents(item: object) -> int:
    if isinstance(item, bool):
        raise TypeError("bundle items must be cents or mappings, not bool")
    if isinstance(item, int):
        return _require_cents(item, "landed_cents")
    if isinstance(item, Mapping):
        if "landed_cents" in item:
            return _require_cents(item["landed_cents"], "landed_cents")
        if "landed" in item:
            return dollars_to_cents(item["landed"])
        raise ValueError("bundle item mapping needs landed_cents or landed")
    raise TypeError("bundle items must be int cents or mappings")


def rollup_bundle(
    items: Sequence[object],
    *,
    min_margin: Decimal | str = DEFAULT_MIN_MARGIN,
    pct_fee: Decimal | str = DEFAULT_PCT_FEE,
    fixed_fee_cents: int = DEFAULT_FIXED_FEE_CENTS,
    price_cents: int | None = None,
) -> BundleRollup:
    """Sum landed cents and compute plain / fee-inclusive floors for one checkout.

    Stripe is estimated once on the sale price (default: the fee-inclusive floor).
    """
    if isinstance(items, (str, bytes)) or not isinstance(items, Sequence):
        raise TypeError("items must be a sequence of landed amounts")
    landed = sum(_item_landed_cents(item) for item in items)
    plain = plain_floor_cents(landed, min_margin=min_margin)
    inclusive = fee_inclusive_floor_cents(
        landed,
        min_margin=min_margin,
        pct_fee=pct_fee,
        fixed_fee_cents=fixed_fee_cents,
    )
    sale = inclusive if price_cents is None else _require_cents(price_cents, "price_cents")
    fee_at_sale = stripe_fee_cents(sale, pct_fee=pct_fee, fixed_fee_cents=fixed_fee_cents)
    fee_at_plain = stripe_fee_cents(plain, pct_fee=pct_fee, fixed_fee_cents=fixed_fee_cents)
    net = sale - landed - fee_at_sale
    net_at_plain = plain - landed - fee_at_plain
    margin = Decimal(0) if sale <= 0 else Decimal(net) / Decimal(sale)
    return BundleRollup(
        landed_cents=landed,
        plain_floor_cents=plain,
        fee_inclusive_floor_cents=inclusive,
        stripe_fee_cents=fee_at_sale,
        stripe_fee_at_plain_floor_cents=fee_at_plain,
        net_contribution_cents=net,
        net_contribution_margin=margin,
        net_after_fee_at_plain_floor_cents=net_at_plain,
        price_cents=sale,
    )


def _nonempty_str(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _is_https_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.netloc)


def _is_iso_date(value: str) -> bool:
    if len(value) != 10:
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _checkout_enabled(record: Mapping[str, Any]) -> bool:
    flag = record.get("checkout_enabled", False)
    if flag is True:
        return True
    if isinstance(flag, str) and flag.strip().lower() in {"true", "1", "yes"}:
        return True
    return False


def validate_sku_record(record: Mapping[str, Any]) -> SkuCheck:
    """Enforce quote_status so estimates cannot be mistaken for live vendor quotes.

    ``verified_vendor_quote`` requires non-empty vendor, https source_url, and
    verified_date YYYY-MM-DD. ``estimate`` records cannot set checkout_enabled.
    """
    if not isinstance(record, Mapping):
        return SkuCheck(ok=False, errors=("record must be a mapping",))

    errors: list[str] = []
    status = record.get("quote_status")
    if status not in QUOTE_STATUSES:
        errors.append('quote_status must be "estimate" or "verified_vendor_quote"')
        return SkuCheck(ok=False, errors=tuple(errors))

    if status == QUOTE_VERIFIED:
        vendor = _nonempty_str(record.get("vendor"))
        source_url = _nonempty_str(record.get("source_url"))
        verified_date = _nonempty_str(record.get("verified_date"))
        if not vendor:
            errors.append("verified_vendor_quote requires non-empty vendor")
        if not source_url:
            errors.append("verified_vendor_quote requires non-empty source_url")
        elif not _is_https_url(source_url):
            errors.append("verified_vendor_quote source_url must be https://...")
        if not verified_date:
            errors.append("verified_vendor_quote requires verified_date YYYY-MM-DD")
        elif not _is_iso_date(verified_date):
            errors.append("verified_date must be a real calendar date YYYY-MM-DD")

    if status == QUOTE_ESTIMATE and _checkout_enabled(record):
        errors.append("estimate records must not set checkout_enabled: true")

    return SkuCheck(ok=not errors, errors=tuple(errors))


def _print_landed(landed_cents: int) -> None:
    plain = plain_floor_cents(landed_cents)
    inclusive = fee_inclusive_floor_cents(landed_cents)
    fee = stripe_fee_cents(inclusive)
    net = inclusive - landed_cents - fee
    margin = Decimal(net) / Decimal(inclusive)
    print(f"landed: ${cents_to_dollars(landed_cents)} ({landed_cents} cents)")
    print(f"plain_floor: ${cents_to_dollars(plain)} ({plain} cents)")
    print(f"fee_inclusive_floor: ${cents_to_dollars(inclusive)} ({inclusive} cents)")
    print(f"stripe_fee_at_fee_inclusive_floor: ${cents_to_dollars(fee)} ({fee} cents)")
    print(f"net_contribution: ${cents_to_dollars(net)} ({net} cents)")
    print(f"net_contribution_margin: {margin:.4%}")


def _print_rollup(rollup: BundleRollup) -> None:
    print(f"landed: ${cents_to_dollars(rollup.landed_cents)} ({rollup.landed_cents} cents)")
    print(
        f"plain_floor: ${cents_to_dollars(rollup.plain_floor_cents)} "
        f"({rollup.plain_floor_cents} cents)"
    )
    print(
        f"fee_inclusive_floor: ${cents_to_dollars(rollup.fee_inclusive_floor_cents)} "
        f"({rollup.fee_inclusive_floor_cents} cents)"
    )
    print(
        f"stripe_fee_at_plain_floor: "
        f"${cents_to_dollars(rollup.stripe_fee_at_plain_floor_cents)} "
        f"({rollup.stripe_fee_at_plain_floor_cents} cents)"
    )
    print(
        f"stripe_fee_at_fee_inclusive_floor: "
        f"${cents_to_dollars(rollup.stripe_fee_cents)} "
        f"({rollup.stripe_fee_cents} cents)"
    )
    print(
        f"net_contribution: ${cents_to_dollars(rollup.net_contribution_cents)} "
        f"({rollup.net_contribution_cents} cents)"
    )
    print(f"net_contribution_margin: {rollup.net_contribution_margin:.4%}")


def _load_bundle_items(path: Path) -> list[object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("items"), list):
        return payload["items"]
    raise ValueError("bundle JSON must be a list or an object with an items list")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m isurvive.kit_pricing",
        description="Plain and Stripe fee-inclusive kit price floors.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--landed", help="landed cost in dollars, e.g. 89.99")
    group.add_argument("--landed-cents", type=int, help="landed cost in integer cents")
    group.add_argument("--bundle-json", type=Path, help="JSON list of bundle items")
    args = parser.parse_args(argv)

    try:
        if args.landed is not None:
            _print_landed(dollars_to_cents(args.landed))
            return 0
        if args.landed_cents is not None:
            _print_landed(_require_cents(args.landed_cents, "landed_cents"))
            return 0
        items = _load_bundle_items(args.bundle_json)
        _print_rollup(rollup_bundle(items))
        return 0
    except (OSError, TypeError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
