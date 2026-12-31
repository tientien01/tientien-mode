import sys

from ledger.parse import parse_line
from ledger.report import report


def main(argv, out=sys.stdout):
    percent = "0"
    if "--tax" in argv:
        at = argv.index("--tax")
        percent = argv[at + 1]
        argv = argv[:at] + argv[at + 2 :]
    with open(argv[0], encoding="utf-8") as file:
        entries = [parse_line(line) for line in file if line.strip()]
    for line in report(entries, percent):
        print(line, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
