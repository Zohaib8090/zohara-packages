#!/bin/sh
# count-report.py with made-up readings.
set -u
cd "$(dirname "$0")"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; fails=0
read_on() { # read_on DATE day week month first
    printf 'day-stable\t%s\nweek-stable\t%s\nmonth-stable\t%s\nfirst-stable\t%s\n' "$2" "$3" "$4" "$5" >"$T/c.tsv"
    python3 -I count-report.py "$T/c.tsv" "$T/out" "$1" >/dev/null
}
row() { grep '^| stable' "$T/out/README.md"; }
check() { if [ "$(row)" = "$2" ]; then echo "PASS $1"; else echo "FAIL $1: $(row)"; fails=$((fails + 1)); fi; }
read_on 2026-12-07 0 0 0 0
check "the first reading has nothing to compare with" '| stable | – | – | – | 0 |'
read_on 2026-12-08 5 5 5 5
check "a day later" '| stable | 5 | 5 | 5 | 5 |'
read_on 2026-12-09 11 7 6 7
check "the day alone, the week and what is counted of it" '| stable | 6 | 7 | 6 | 7 |'
read_on 2026-12-09 12 8 7 8
check "a second reading the same day replaces the first" '| stable | 7 | 8 | 7 | 8 |'
[ "$(grep -c '^2026-12-09' "$T/out/history.csv")" = 4 ] && echo "PASS one line per file and day" || { echo FAIL history; fails=1; }
read_on 2026-12-14 40 12 9 12
check "on a Monday: the whole week before; no reading yesterday, no day" '| stable | – | 12 | 9 | 12 |'
read_on 2026-12-15 3 13 10 13
check "a counter set back is not shown as a number" '| stable | – | 1 | 10 | 13 |'
echo "failures: $fails"; exit $((fails > 0))
