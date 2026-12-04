"""Exact opening-hand comparison for the synthetic baseline.csv fixture."""
import argparse
import csv
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import re

HAND = 5
SWAPS = (("I01", "S05"), ("I02", "S06"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def baseline():
    with Path(__file__).with_name("baseline.csv").open(encoding="ascii", newline="") as f:
        rows = csv.reader(f)
        require(next(rows, None) == ["slot", "copies"], "expected slot,copies header")
        cards = Counter()
        for label, copies in rows:
            require(re.fullmatch(r"[SIF][0-9]{2}", label) and label not in cards,
                    f"invalid or repeated label: {label}")
            require(copies in {"1", "2", "3"}, f"invalid fixture count: {copies}")
            cards[label] = int(copies)
    require(role_counts(cards) == (10, 10, 20), "expected baseline S/I/F=10/10/20")
    return cards


def role_counts(cards):
    return tuple(sum(n for label, n in cards.items() if label[0] == role) for role in "SIF")


def compare(cards, swaps):
    cards = cards.copy()
    for old, new in SWAPS[:swaps]:
        require(cards[old] > 0 and new not in cards, f"cannot replace {old} with {new}")
        cards[old] -= 1
        cards[new] = 1
    s, i, f = role_counts(cards)
    require((s, i, f) == (10 + swaps, 10 - swaps, 20), "unexpected role counts")
    n = s + i + f
    total = comb(n, HAND)
    no_s, no_i = comb(n - s, HAND), comb(n - i, HAND)
    expected = total - no_s, total - no_i, total - no_s - no_i + comb(f, HAND)

    # Enumerate distinct physical copies, not distinct multisets of labels.
    masks = [{"S": 1, "I": 2, "F": 0}[label[0]] for label in cards.elements()]
    observed = [0, 0, 0, 0]
    for a, b, c, d, e in combinations(masks, HAND):
        observed[a | b | c | d | e] += 1
    require(sum(observed) == total and
            (observed[1] + observed[3], observed[2] + observed[3], observed[3]) == expected,
            "physical-hand enumeration disagrees with formula")

    failures = []
    if 5 * expected[0] < 4 * total:
        failures.append("P(S>=1) < 80%")
    if i < 9:
        failures.append("I slots < 9")
    rates = " / ".join(f"{hits / total:.6%}" for hits in expected)
    outcome = "REJECT: " + ", ".join(failures) if failures else "PASS"
    print(f"swap={swaps} S/I/F={s}/{i}/{f} N={n} hands={total} "
          f"P(S)/P(I)/P(both)={rates} {outcome}")
    return not failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--swap", type=int, choices=range(3), help="check one variant only")
    args = parser.parse_args()
    cards = baseline()
    if args.swap is not None:
        return 0 if compare(cards, args.swap) else 1
    passing = [swaps for swaps in range(3) if compare(cards, swaps)]
    require(passing == [1], f"expected only one swap to pass, got {passing}")
    print("RECOMMEND: replace one I01 with one S05; keep I02 unchanged.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
