import subprocess
import sys
from decimal import Decimal

import pytest

from tipcalc.cli import main
from tipcalc.split import SplitError, format_share, shares


def test_even_split_without_tip():
    assert shares(Decimal("100"), Decimal("0"), 4) == [
        Decimal("25.00"),
        Decimal("25.00"),
        Decimal("25.00"),
        Decimal("25.00"),
    ]


def test_tip_is_included_before_the_split():
    assert shares(Decimal("100"), Decimal("20"), 2) == [
        Decimal("60.00"),
        Decimal("60.00"),
    ]


def test_leftover_cents_go_to_the_earliest_shares():
    assert shares(Decimal("100"), Decimal("0"), 3) == [
        Decimal("33.34"),
        Decimal("33.33"),
        Decimal("33.33"),
    ]


def test_total_rounds_half_up_before_splitting():
    # 10.05 * 1.10 = 11.055, which rounds half up to 11.06.
    assert shares(Decimal("10.05"), Decimal("10"), 1) == [Decimal("11.06")]


def test_fractional_tip_percent():
    # 50 * 1.185 = 59.25 exactly; one leftover cent.
    assert shares(Decimal("50"), Decimal("18.5"), 2) == [
        Decimal("29.63"),
        Decimal("29.62"),
    ]


def test_zero_bill():
    assert shares(Decimal("0"), Decimal("15"), 5) == [Decimal("0.00")] * 5


def test_shares_sum_to_the_rounded_total():
    split = shares(Decimal("84.30"), Decimal("18"), 4)
    assert split == [
        Decimal("24.87"),
        Decimal("24.87"),
        Decimal("24.87"),
        Decimal("24.86"),
    ]
    assert sum(split) == Decimal("99.47")


def test_round_up_raises_each_share_to_the_next_dollar():
    assert shares(Decimal("84.30"), Decimal("18"), 4, round_up=True) == [
        Decimal("25"),
        Decimal("25"),
        Decimal("25"),
        Decimal("25"),
    ]


def test_round_up_leaves_whole_dollar_shares_unchanged():
    assert shares(Decimal("100"), Decimal("0"), 4, round_up=True) == [
        Decimal("25"),
        Decimal("25"),
        Decimal("25"),
        Decimal("25"),
    ]


def test_round_up_zero_share_stays_zero():
    assert shares(Decimal("0"), Decimal("15"), 3, round_up=True) == [
        Decimal("0"),
        Decimal("0"),
        Decimal("0"),
    ]


def test_round_up_fractional_cents_become_one_dollar():
    # 100 / 3 leaves shares of 33.34, 33.33, 33.33.
    assert shares(Decimal("100"), Decimal("0"), 3, round_up=True) == [
        Decimal("34"),
        Decimal("34"),
        Decimal("34"),
    ]


@pytest.mark.parametrize(
    ("bill", "tip", "people"),
    [
        (Decimal("-1"), Decimal("10"), 2),
        (Decimal("10"), Decimal("-1"), 2),
        (Decimal("10"), Decimal("10"), 0),
        (Decimal("NaN"), Decimal("10"), 2),
        (Decimal("10"), Decimal("Infinity"), 2),
    ],
)
def test_rejects_invalid_amounts(bill, tip, people):
    with pytest.raises(SplitError):
        shares(bill, tip, people)


def test_format_share_defaults_to_a_dollar_sign():
    assert format_share(Decimal("24.87")) == "$24.87"


def test_format_share_uses_the_given_symbol():
    assert format_share(Decimal("24.87"), "€") == "€24.87"
    assert format_share(Decimal("25"), "£") == "£25.00"
    assert format_share(Decimal("1.2"), "USD ") == "USD 1.20"


def test_cli_prints_one_share_per_person(capsys):
    assert main(["84.30", "18", "4"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "$24.87\n$24.87\n$24.87\n$24.86\n"
    assert captured.err == ""


def test_cli_round_up_prints_whole_dollars(capsys):
    assert main(["84.30", "18", "4", "--round-up"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "$25.00\n$25.00\n$25.00\n$25.00\n"
    assert captured.err == ""


def test_cli_round_up_flag_can_precede_positional_args(capsys):
    assert main(["--round-up", "100", "0", "3"]) == 0
    assert capsys.readouterr().out == "$34.00\n$34.00\n$34.00\n"


def test_cli_json_prints_shares_as_a_list(capsys):
    assert main(["84.30", "18", "4", "--json"]) == 0
    captured = capsys.readouterr()
    assert captured.out == '["$24.87", "$24.87", "$24.87", "$24.86"]\n'
    assert captured.err == ""


def test_cli_json_with_round_up(capsys):
    assert main(["84.30", "18", "4", "--round-up", "--json"]) == 0
    captured = capsys.readouterr()
    assert captured.out == '["$25.00", "$25.00", "$25.00", "$25.00"]\n'
    assert captured.err == ""


def test_cli_json_flag_can_precede_positional_args(capsys):
    assert main(["--json", "100", "0", "3"]) == 0
    assert capsys.readouterr().out == '["$33.34", "$33.33", "$33.33"]\n'


def test_cli_json_still_reports_errors_on_stderr(capsys):
    assert main(["--json", "40", "15", "0"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "at least 1" in captured.err


def test_cli_currency_sets_the_symbol(capsys):
    assert main(["84.30", "18", "4", "--currency", "€"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "€24.87\n€24.87\n€24.87\n€24.86\n"
    assert captured.err == ""


def test_cli_currency_flag_can_precede_positional_args(capsys):
    assert main(["--currency", "£", "100", "0", "3"]) == 0
    assert capsys.readouterr().out == "£33.34\n£33.33\n£33.33\n"


def test_cli_currency_with_json_and_round_up(capsys):
    assert main(["84.30", "18", "4", "--currency", "€", "--round-up", "--json"]) == 0
    captured = capsys.readouterr()
    assert captured.out == '["€25.00", "€25.00", "€25.00", "€25.00"]\n'
    assert captured.err == ""


@pytest.mark.parametrize(
    ("symbol", "expected"),
    [
        pytest.param("$", "$25.00", id="dollar"),
        pytest.param("€", "€25.00", id="euro"),
        pytest.param("£", "£25.00", id="pound"),
        pytest.param("¥", "¥25.00", id="yen"),
        pytest.param("USD ", "USD 25.00", id="prefix"),
    ],
)
def test_cli_currency_symbol_is_parametrized(capsys, symbol, expected):
    assert main(["100", "0", "4", "--currency", symbol]) == 0
    captured = capsys.readouterr()
    assert captured.out == f"{expected}\n" * 4
    assert captured.err == ""


def test_cli_rejects_zero_people(capsys):
    assert main(["40", "15", "0"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "at least 1" in captured.err


def test_cli_rejects_non_numeric_bill(capsys):
    assert main(["abc", "15", "2"]) == 1
    assert "bill amount" in capsys.readouterr().err


def test_cli_rejects_fractional_people(capsys):
    assert main(["40", "15", "2.5"]) == 1
    assert "integer" in capsys.readouterr().err


def test_cli_requires_three_arguments():
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2


def test_module_entrypoint():
    result = subprocess.run(
        [sys.executable, "-m", "tipcalc", "84.30", "18", "4"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout == "$24.87\n$24.87\n$24.87\n$24.86\n"


def test_module_entrypoint_json():
    result = subprocess.run(
        [sys.executable, "-m", "tipcalc", "--json", "84.30", "18", "4"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout == '["$24.87", "$24.87", "$24.87", "$24.86"]\n'
    assert result.stderr == ""


def test_module_entrypoint_currency():
    result = subprocess.run(
        [sys.executable, "-m", "tipcalc", "--currency", "€", "84.30", "18", "4"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout == "€24.87\n€24.87\n€24.87\n€24.86\n"
    assert result.stderr == ""


def test_console_script():
    result = subprocess.run(
        ["tipcalc", "100", "0", "3"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout == "$33.34\n$33.33\n$33.33\n"
