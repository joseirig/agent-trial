# agent-trial
Agent Trial Repo

## Usage

`tipcalc` takes a bill amount, a tip percent, and the number of people, then prints each person's share on its own line.

```bash
python -m pip install -e ".[dev]"
tipcalc 84.30 18 4
```

```text
$24.87
$24.87
$24.87
$24.86
```

The three arguments, in order, are:

- bill amount before tip
- tip percent (`18` means 18%)
- number of people, an integer of at least 1

The same command works without installing the script:

```bash
python -m tipcalc 84.30 18 4
```

The total, including tip, is rounded half up to the nearest cent. Shares differ by at most one cent so they add up to that total. The earliest shares receive any leftover cents.

Pass `--json` to print those same shares as a JSON list:

```bash
tipcalc 84.30 18 4 --json
```

```text
["$24.87", "$24.87", "$24.87", "$24.86"]
```

`--json` can be combined with `--round-up` and `--currency`. On invalid input, tipcalc still prints the error on stderr and does not write a JSON list.

Pass `--currency` to set the symbol printed before each share. The default symbol is `$`.

```bash
tipcalc 84.30 18 4 --currency €
```

```text
€24.87
€24.87
€24.87
€24.86
```

Pass `--round-up` to round each person's share up to the next whole dollar:

```bash
tipcalc 84.30 18 4 --round-up
```

```text
$25.00
$25.00
$25.00
$25.00
```

Run the tests with:

```bash
pytest
```
