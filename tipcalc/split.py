"""Bill-splitting math. Amounts stay in cents so shares sum to the total."""

from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP

CENT = Decimal("0.01")
DOLLAR = Decimal("1")


class SplitError(ValueError):
    """The bill, tip, or party size cannot be split."""


def shares(
    bill: Decimal,
    tip_percent: Decimal,
    people: int,
    *,
    round_up: bool = False,
) -> list[Decimal]:
    """Return one cent-rounded share per person.

    The total, including tip, is rounded half up to the nearest cent. Any
    leftover cents go to the earliest shares, so the shares add up to that
    total and differ by at most one cent.

    When ``round_up`` is true, each person's share is then rounded up to the
    next whole dollar. Shares that are already a whole dollar are unchanged.
    """
    if not isinstance(bill, Decimal) or not bill.is_finite() or bill < 0:
        raise SplitError("bill amount must be zero or a positive finite number")
    if not isinstance(tip_percent, Decimal) or not tip_percent.is_finite() or tip_percent < 0:
        raise SplitError("tip percent must be zero or a positive finite number")
    if not isinstance(people, int) or isinstance(people, bool) or people < 1:
        raise SplitError("number of people must be an integer of at least 1")

    total = (bill * (Decimal(100) + tip_percent) / Decimal(100)).quantize(
        CENT, rounding=ROUND_HALF_UP
    )
    total_cents = int(total * 100)
    base, extra = divmod(total_cents, people)
    result = [
        (Decimal(base + (1 if index < extra else 0)) / Decimal(100))
        for index in range(people)
    ]
    if round_up:
        result = [
            share.quantize(DOLLAR, rounding=ROUND_CEILING) for share in result
        ]
    return result


def parse_bill(value: str) -> Decimal:
    return _parse_decimal(value, "bill amount")


def parse_tip_percent(value: str) -> Decimal:
    return _parse_decimal(value, "tip percent")


def parse_people(value: str) -> int:
    text = value.strip()
    if text.startswith("+"):
        text = text[1:]
    if not text.isdigit():
        raise SplitError("number of people must be an integer of at least 1")
    people = int(text)
    if people < 1:
        raise SplitError("number of people must be an integer of at least 1")
    return people


def format_share(amount: Decimal, currency: str = "$") -> str:
    """Format one share with a currency symbol in front.

    ``currency`` is printed as given, so it can be ``$``, ``€``, or a longer
    prefix such as ``USD ``. The default is a dollar sign.
    """
    return f"{currency}{amount.quantize(CENT):.2f}"


def _parse_decimal(value: str, label: str) -> Decimal:
    try:
        amount = Decimal(value.strip())
    except InvalidOperation as exc:
        raise SplitError(f"{label} must be a number") from exc
    if not amount.is_finite():
        raise SplitError(f"{label} must be a finite number")
    return amount
