#!/usr/bin/env python3
"""First program for the paper "The ascending-descending order of a sequential jury is not always the best one".

All arithmetic is exact (fractions) unless something else is said, and everything follows the definition of the model: a juror of ability a has a
signal s in [-1,1] with density (1+as)/2 in state A and (1-as)/2 in state B, and votes for A if and only if s >= t,
where t = (1-2*theta)/a cut to [-1,1] and theta is the probability of A given the earlier votes. Both states have
probability 1/2. The reliability is the probability that the majority is right.

  1. Three jurors: the formula of Alpern and Chen, and their theorem on the best order, for all triples of multiples of 1/12.
     The nine orders in their Table 2, where they give simulated values.
  2. Theorem 1.1 (a): all 120 orders of the abilities 1/5, 1/4, 3/10, 7/20, 2/5; Table 2.
  3. Theorem 1.1 (b): the walk of Section 3 for the abilities in the ratio 4:5:6:7:8; Table 1.
  4. Theorem 1.2: explicit juries of 7, 9, 11 and 13 jurors that follow the proof.
  5. The abilities 1/20, 2/20, ..., n/20 for n = 7, 9, 11, and a jury of seven for which no order that first increases
     and then decreases is optimal; all sets of five multiples of 1/15 and 1/16 (Section 6, in floating point).

Python 3.8 or later, no packages. Run: python3 verify.py          (the last line is CONFIRMED, or the program stops with an error)
                                       python3 verify.py tables   (also prints the tables of the paper)
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations, permutations

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = "tables" in sys.argv[1:]


def require(condition, text):
    if not condition:
        sys.exit("ERROR: " + text)


def vote_probabilities(a, theta):
    """probabilities of the vote A in state A and in state B: integrals of the densities from the threshold t to 1"""
    d = 1 - 2 * theta
    if a > abs(d):
        t = d / a
    else:
        t = F((d > 0) - (d < 0))
    linear, square = (1 - t) / 2, a * (1 - t * t) / 4
    return linear + square, linear - square


def histories(order):
    """all voting records up to the decision: (record, probability in state A, probability in state B, margins after each vote)"""
    need = len(order) // 2 + 1
    todo = [("", F(1), F(1), ())]
    while todo:
        record, x, y, margins = todo.pop()
        if max(record.count("A"), record.count("B")) == need:
            yield record, x, y, margins
            continue
        p, q = vote_probabilities(order[len(record)], x / (x + y))
        for vote, u, v in (("B", x * (1 - p), y * (1 - q)), ("A", x * p, y * q)):
            if u + v > 0:
                todo.append((record + vote, u, v, margins + ((u - v) / (u + v),)))


def reliability(order):
    right_a = right_b = F(0)
    for record, x, y, margins in histories(order):
        if record.count("A") > record.count("B"):
            right_a += x
        else:
            right_b += y
    require(right_a == right_b, "the two states are not symmetric")
    return right_a


def ado(abilities):
    """the ascending-descending order"""
    s, m = sorted(abilities), len(abilities) // 2
    return tuple(s[m:] + s[:m][::-1])


def three_jurors():
    def formula(a, b, c):
        if b <= a / 2:
            return (2 + a) / 4
        e = 8 - a * a - 2 * a * b
        if c <= 2 * (2 * b - a) / e:
            return (a * a + 4 * b * (b + 2)) / (16 * b)
        return (4 * (2 * b - a) ** 3 + 4 * e * (16 * b + (a + 2 * b) ** 2) * c + (2 * b - a) * e * e * c * c) / (128 * b * e * c)

    for triple in combinations([F(k, 12) for k in range(1, 13)], 3):
        value = {p: reliability(p) for p in permutations(triple)}
        require(all(value[p] == formula(*p) for p in value), "the formula for three jurors")
        require(all(value[p] < value[ado(triple)] for p in value if p != ado(triple)), "the theorem for three jurors")
    print("three jurors: formula and best order right for all %d triples of multiples of 1/12" % len(list(combinations(range(12), 3))))


def five_jurors(data):
    abilities = [F(x) for x in data["five"]["abilities"]]
    value = {p: reliability(p) for p in permutations(abilities)}
    old, new = ado(abilities), tuple(F(x) for x in data["five"]["better"])
    require(value[old] == F(data["five"]["reliability_ado"]) and value[new] == F(data["five"]["reliability_better"]), "values for five jurors")
    require(value[new] > value[old], "Theorem 1.1 (a)")
    require(all(value[p] < value[new] for p in value if p != new), "the better order is the best one")
    rank = 1 + sum(v > value[old] for v in value.values())
    print("five jurors: ADO %.8f, order (%s) %.8f, difference %.8f; the ADO is number %d of 120" % (value[old], ", ".join(map(str, new)), value[new], value[new] - value[old], rank))
    if TABLES:
        for order in (old, new):
            print("  order", ", ".join(map(str, order)))
            total = F(0)
            for record, x, y, margins in sorted(histories(order)):
                if record[0] == "A":
                    p = (x + y) / 2
                    total += p * abs(margins[-1])
                    print("    %-6s p = %.6f   margins %s   p*|m| = %.8f" % (record, p, " ".join("%+.6f" % m for m in margins), p * abs(margins[-1])))
            print("    sum %.8f, reliability 1/2 + sum = %.8f" % (total, F(1, 2) + total))
            require(F(1, 2) + total == value[order], "Lemma 2.2")


def walk(order):
    """the limit for small abilities (Section 3): L -> L/2 + a or L/2 - a with probabilities |L/2 + a|/(2a) and |L/2 - a|/(2a); if |L| >= 2a the
    vote follows the sign of L and L stays; returns the mean of |L| at the decision and the list of records that begin with A"""
    need, rows = len(order) // 2 + 1, []
    todo = [("A", F(1), (F(order[0]),))]
    while todo:
        record, p, path = todo.pop()
        if max(record.count("A"), record.count("B")) == need:
            rows.append((record, p, path))
            continue
        a, last = F(order[len(record)]), path[-1]
        if abs(last) >= 2 * a:
            todo.append((record + ("A" if last > 0 else "B"), p, path + (last,)))
            continue
        up, down = last / 2 + a, last / 2 - a
        todo.append((record + "A", p * up / (2 * a), path + (up,)))
        todo.append((record + "B", p * -down / (2 * a), path + (down,)))
    require(sum(p for r, p, path in rows) == 1, "probabilities of the walk")
    return sum(p * abs(path[-1]) for r, p, path in rows), sorted(rows)


def small_abilities(data):
    old, new = data["walk"]["ado"], data["walk"]["better"]
    (u, rows_old), (v, rows_new) = walk(old), walk(new)
    require(u == F(data["walk"]["value_ado"]) and v == F(data["walk"]["value_better"]) and v > u, "Theorem 1.1 (b)")
    for order, limit in ((old, u), (new, v)):
        eps = F(1, 10 ** 5)
        slope = (reliability(tuple(eps * a for a in order)) - F(1, 2)) / eps
        require(abs(slope - limit / 4) < F(1, 10 ** 6), "Lemma 3.1")
    print("small abilities in the ratio 4:5:6:7:8: E|L| = %s for the ADO and %s for the other order" % (u, v))
    if TABLES:
        for order, rows in ((old, rows_old), (new, rows_new)):
            print("  order", order)
            for record, p, path in rows:
                print("    %-6s L: %s   p = %s   p*|L| = %.6f" % (record, " ".join(str(x) for x in path), p, p * abs(path[-1])))


def larger_juries(data):
    for entry in data["larger"]:
        abilities = [F(x) for x in entry["abilities"]]
        n, m = len(abilities), len(abilities) // 2
        old = ado(abilities)
        new = old[:m - 1] + (old[m], old[m - 1]) + old[m + 1:]
        u, v = reliability(old), reliability(new)
        require(len(set(abilities)) == n and v > u, "Theorem 1.2 for n = %d" % n)
        for order in (old, new):
            # after m+1 votes the margin is larger than the abilities of the m weak jurors, so these follow
            require(max(sorted(abilities)[:m]) < min(abs(margins[m]) for r, x, y, margins in histories(order)), "the weak jurors follow")
        print("n = %d, abilities %s: ADO %.8f, two ablest exchanged %.8f" % (n, " ".join(entry["abilities"]), u, v))


def approximate(order):
    """the reliability in floating point, for the comparison of many orders"""
    need = len(order) // 2 + 1

    def go(i, votes, x, y):
        if votes == need:
            return x
        if i - votes == need:
            return 0.0
        a, d = order[i], (y - x) / (x + y)
        t = d / a if abs(d) < a else (1.0 if d > 0 else -1.0)
        p, q = (1 - t) / 2 + a * (1 - t * t) / 4, (1 - t) / 2 - a * (1 - t * t) / 4
        return (go(i + 1, votes + 1, x * p, y * q) if p > 0 else 0.0) + (go(i + 1, votes, x * (1 - p), y * (1 - q)) if p < 1 else 0.0)

    return go(0, 0, 1.0, 1.0)


def simulated_table(data):
    """the exact reliabilities of the nine orders in Table 2 of Alpern and Chen, who give simulated values"""
    for digits, count in data["table2"].items():
        value = reliability(tuple(F(int(c), 10) for c in digits))
        require(abs(value - F(count, 10 ** 6)) < F(1, 1000), "Table 2 of Alpern and Chen, order " + digits)
    print("Table 2 of Alpern and Chen: all nine simulated values are within 0.1 percentage points of the exact ones; increasing order %.4f"
          % reliability(tuple(F(k, 10) for k in (1, 3, 5, 7, 9))))


def small_denominators():
    """five distinct multiples of 1/q: the sets for which the ascending-descending order is not optimal; by Theorem 1 of Alpern
    and Chen it is enough to look at orders in which the last two abilities decrease"""
    for q, expected in ((15, []), (16, [(4, 5, 6, 7, 8)])):
        found = []
        for units in combinations(range(1, q + 1), 5):
            own = approximate([k / q for k in ado(units)])
            if any(approximate([k / q for k in p]) > own + 1e-9 for p in permutations(units) if p[3] > p[4]):
                found.append(units)
        require(found == expected, "multiples of 1/%d: %s" % (q, found))
    print("multiples of 1/15: the ascending-descending order is optimal for all sets of five; multiples of 1/16: for all but 4, 5, 6, 7, 8")


def spaced_abilities(data):
    for entry in data["spaced"]:
        n = entry["n"]
        new = tuple(F(k, 20) for k in entry["better"])
        old = ado(new)
        u, v = reliability(old), reliability(new)
        require(sorted(new) == [F(k, 20) for k in range(1, n + 1)] and v > u, "abilities k/20, n = %d" % n)
        extra = ""
        if n == 7:
            best = max(approximate(p) for p in permutations([k / 20 for k in range(1, 8)]))
            require(best < v + F(1, 10 ** 12), "the order for n = 7 is the best one")
            extra = "; no order is better (floating point, all 5040 orders)"
        print("n = %d, abilities 1/20, ..., %d/20: ADO %.6f, order %s %.6f%s" % (n, n, u, " ".join(map(str, entry["better"])), v, extra))


def shape(data):
    """seven jurors for which some order is better than all 64 orders that first increase and then decrease"""
    units = data["shape"]["units"]
    order = tuple(F(k, units) for k in data["shape"]["order"])
    rising = sorted(order)
    unimodal = []
    for k in range(7):
        for first in combinations(rising[:-1], k):
            unimodal.append(first + (rising[-1],) + tuple(x for x in reversed(rising[:-1]) if x not in first))
    require(len(unimodal) == 64 and order not in unimodal, "orders of the shape increasing, then decreasing")
    best = max(unimodal, key=lambda p: approximate([float(x) for x in p]))
    require(all(approximate([float(x) for x in p]) < reliability(best) + F(1, 10 ** 12) for p in unimodal), "best order of this shape")
    u, v = reliability(best), reliability(order)
    require(v > u + F(1, 10 ** 6), "the example on the shape")
    print("abilities %s in units of 1/%d: best order of the shape increasing, then decreasing %s %.8f, order %s %.8f"
          % (" ".join(str(x * units) for x in rising), units, " ".join(str(x * units) for x in best), u, " ".join(str(x * units) for x in order), v))


if __name__ == "__main__":
    with open(os.path.join(HERE, "data.json")) as f:
        DATA = json.load(f)
    three_jurors()
    simulated_table(DATA)
    five_jurors(DATA)
    small_abilities(DATA)
    larger_juries(DATA)
    spaced_abilities(DATA)
    shape(DATA)
    small_denominators()
    print("CONFIRMED")
