import sys

from ledger.convert import Rates
from ledger.parse import parse_line
from ledger.report import report


def _lines(path):
    with open(path, encoding="utf-8") as file:
        return [line for line in file if line.strip()]


def _rate(line):
    parts = line.split()
    if len(parts) != 3:
        raise ValueError(f"bad rate: {line.strip()}")
    return parts


def main(argv, out=sys.stdout):
    options = {"--tax": "0", "--rates": "", "--home": "VND"}
    files = []
    rest = iter(argv)
    try:
        for arg in rest:
            if arg in options:
                options[arg] = next(rest, "")
            else:
                files.append(arg)
        if len(files) != 1:
            raise ValueError("one file, please")
        rows = _lines(options["--rates"]) if options["--rates"] else []
        entries = [parse_line(line) for line in _lines(files[0])]
        lines = report(
            entries, options["--tax"], Rates(map(_rate, rows)), options["--home"]
        )
    except ValueError as error:
        print(f"error: {error}", file=out)
        return 1
    for line in lines:
        print(line, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
