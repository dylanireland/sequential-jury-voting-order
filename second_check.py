#!/usr/bin/env python3
"""Second program for the paper "The ascending-descending order of a sequential jury is not always the best one".

It shares no code with verify.py. Reliabilities are computed with the distribution functions and the threshold rule as
they are printed in the paper of Alpern and Chen, over all 2^n voting records and in both states. Then it tests the
statements of the paper that lead to the theorems.

  1. The reliabilities of Theorem 1.1 (a), of juries for Theorem 1.2, and for the abilities 1/20, ..., n/20.
  2. Lemma 2.1 (margin after a vote) and Lemma 2.2 (reliability as a mean of margins).
  3. Lemma 3.2 and the inequality in the proof of Theorem 1.2, for 4 to 12 informative jurors.
  4. Table 3: the derivatives of the limit walk at equal abilities, exactly, for 3, 5, 7, 9 and 11 jurors.

Python 3.8 or later, no packages, exact arithmetic. Run: python3 second_check.py   (the last line is CONFIRMED, or an error)
"""
import itertools
import json
import pathlib
import random
import sys
from fractions import Fraction

DATA = json.loads((pathlib.Path(__file__).resolve().parent / "data.json").read_text())
HALF = Fraction(1, 2)


def stop(text):
    print("ERROR:", text)
    sys.exit(1)


def distribution_a(a, s):
    return (s + 1) * (a * s - a + 2) / 4


def distribution_b(a, s):
    return (s + 1) * (a - a * s + 2) / 4


def honest_threshold(a, theta):
    if theta == HALF:
        return Fraction(0)
    if theta > HALF and a < 2 * theta - 1:
        return Fraction(-1)
    if theta < HALF and a < 1 - 2 * theta:
        return Fraction(1)
    return (1 - 2 * theta) / a


def by_records(order):
    """the reliability from the probabilities of all 2^n complete records"""
    level = {(): (Fraction(1), Fraction(1))}
    for a in order:
        following = {}
        for record, (in_a, in_b) in level.items():
            t = honest_threshold(a, in_a / (in_a + in_b))
            fa, fb = distribution_a(a, t), distribution_b(a, t)
            if fa + fb < 2:
                following[record + (1,)] = (in_a * (1 - fa), in_b * (1 - fb))
            if fa + fb > 0:
                following[record + (0,)] = (in_a * fa, in_b * fb)
        level = following
    right = sum(p for record, (p, q) in level.items() if 2 * sum(record) > len(order))
    right += sum(q for record, (p, q) in level.items() if 2 * sum(record) < len(order))
    return right / 2


def new_margins(a, m):
    """Lemma 2.1: probability of the vote A and the margins after the votes A and B, for |m| < a"""
    plus, minus = 2 + a * m - m * m, 2 - a * m - m * m
    return (a + m) * plus / (4 * a), (a + m) / plus, (m - a) / minus


def by_margins(order):
    """Lemma 2.2: one half of 1 + the mean of |margin| at the decision"""
    need = (len(order) + 1) // 2

    def mean(position, a_votes, b_votes, m):
        if need in (a_votes, b_votes):
            return abs(m)
        a = order[position]
        if abs(m) >= a and m != 0:
            return mean(position + 1, a_votes + (m > 0), b_votes + (m < 0), m)
        p, up, down = new_margins(a, m)
        return p * mean(position + 1, a_votes + 1, b_votes, up) + (1 - p) * mean(position + 1, a_votes, b_votes + 1, down)

    return (1 + mean(0, 0, 0, Fraction(0))) / 2


def ascending_descending(abilities):
    rising = sorted(abilities)
    middle = len(rising) // 2
    return rising[middle:] + list(reversed(rising[:middle]))


def compare(name, abilities, better, expected=None):
    old = ascending_descending(abilities)
    if sorted(better) != sorted(abilities) or len(set(abilities)) != len(abilities):
        stop(name + ": not a permutation of distinct abilities")
    values = [by_records(old), by_records(better)]
    if values != [by_margins(old), by_margins(better)]:
        stop(name + ": Lemma 2.2")
    if expected and values != expected:
        stop(name + ": values differ from data.json")
    if not values[1] > values[0]:
        stop(name + ": the ascending-descending order is not worse")
    print("%s: %.9f for the ascending-descending order, %.9f for the other one" % (name, values[0], values[1]))


def reliabilities():
    five = DATA["five"]
    compare("five jurors", [Fraction(x) for x in five["abilities"]], [Fraction(x) for x in five["better"]],
            [Fraction(five["reliability_ado"]), Fraction(five["reliability_better"])])
    for entry in DATA["larger"]:
        abilities = [Fraction(x) for x in entry["abilities"]]
        better, n = ascending_descending(abilities), len(abilities)
        top = better.index(max(abilities))
        better[top - 1], better[top] = better[top], better[top - 1]
        compare("%d jurors" % n, abilities, better)
    for entry in DATA["spaced"]:
        compare("abilities 1/20, ..., %d/20" % entry["n"], [Fraction(k, 20) for k in range(1, entry["n"] + 1)], [Fraction(k, 20) for k in entry["better"]])


def lemma_margins(rng):
    for _ in range(2000):
        a = Fraction(rng.randint(1, 60), 60)
        m = a * Fraction(rng.randint(-59, 59), 60)
        theta = (1 + m) / 2
        t = honest_threshold(a, theta)
        in_a, in_b = theta * (1 - distribution_a(a, t)), (1 - theta) * (1 - distribution_b(a, t))
        out_a, out_b = theta - in_a, 1 - theta - in_b
        if (in_a + in_b, (in_a - in_b) / (in_a + in_b), (out_a - out_b) / (out_a + out_b)) != new_margins(a, m):
            stop("Lemma 2.1")
    print("Lemma 2.1: right for 2000 random pairs (ability, margin)")


def walk_mean(steps):
    """mean of |L| after all steps of the walk L -> L/2 +- b, probabilities |L/2 +- b|/(2b); requires |L| <= 2b in every step"""
    points = [(Fraction(1), Fraction(0))]
    for b in steps:
        following = []
        for p, last in points:
            if abs(last) > 2 * b:
                stop("a juror follows although all abilities are nearly equal")
            for sign in (1, -1):
                value = last / 2 + sign * b
                following.append((p * sign * value / (2 * b), value))
        points = following
    return sum(p * abs(value) for p, value in points)


def lemma_walk(rng):
    for k in range(4, 13):
        if k <= 9:
            for _ in range(5):
                steps = [1 - Fraction(rng.randint(0, 99), 100 * 2 ** k) for _ in range(k)]
                closed = steps[-1] + sum(Fraction(3, 4) ** (k - 2 - j) * steps[j] ** 2 for j in range(k - 1)) / (4 * steps[-1])
                if walk_mean(steps) != closed:
                    stop("Lemma 3.2, k = %d" % k)
        # the proof of Theorem 1.2: x < y are the two largest abilities, q the rest of the sum
        x, y = 1 - Fraction(1, 10 ** 4), Fraction(1)
        q = sum(Fraction(3, 4) ** (k - 2 - j) * (1 - Fraction(k - j, 10 ** 4)) ** 2 for j in range(k - 2))
        gain = (x + (y * y + q) / (4 * x)) - (y + (x * x + q) / (4 * y))
        if gain != (y - x) * ((x * x + x * y + y * y + q) / (4 * x * y) - 1) or not gain > 0:
            stop("proof of Theorem 1.2, k = %d" % k)
        if abs(gain / (y - x) - (HALF - Fraction(3, 4) ** (k - 1))) > Fraction(1, 100):
            stop("limit in the proof of Theorem 1.2, k = %d" % k)
    print("Lemma 3.2 and the gain in the proof of Theorem 1.2: right for k = 4, ..., 12")


class Dual:
    """value and gradient, exact"""
    __slots__ = ("v", "d")

    def __init__(self, v, d):
        self.v, self.d = v, d

    def __add__(self, o):
        return Dual(self.v + o.v, [x + y for x, y in zip(self.d, o.d)])

    def __mul__(self, o):
        return Dual(self.v * o.v, [x * o.v + self.v * y for x, y in zip(self.d, o.d)])

    def scaled(self, c):
        return Dual(self.v * c, [x * c for x in self.d])

    def over(self, o):
        return Dual(self.v / o.v, [(x * o.v - self.v * y) / (o.v * o.v) for x, y in zip(self.d, o.d)])


def gradient(n):
    """derivatives of the mean of |L| at the decision with respect to the abilities at the n positions, at (1, ..., 1)"""
    unit = lambda i: [Fraction(int(i == j)) for j in range(n)]
    steps = [Dual(Fraction(1), unit(i)) for i in range(n)]
    need = (n + 1) // 2

    def mean(position, a_votes, b_votes, last):
        if a_votes == need:
            return last
        if b_votes == need:
            return last.scaled(Fraction(-1))
        b = steps[position]
        up, down = last.scaled(HALF) + b, last.scaled(HALF) + b.scaled(Fraction(-1))
        p, q = up.over(b.scaled(Fraction(2))), down.over(b.scaled(Fraction(-2)))
        return p * mean(position + 1, a_votes + 1, b_votes, up) + q * mean(position + 1, a_votes, b_votes + 1, down)

    return mean(1, 1, 0, steps[0])            # the first vote may be taken as A


def table_three():
    for n in (3, 5, 7, 9, 11):
        result = gradient(n)
        if sum(result.d) != result.v:
            stop("Euler's identity for a homogeneous function")
        ranking = sorted(range(1, n + 1), key=lambda i: -result.d[i - 1])
        shown = ["%.4f" % float(x) for x in result.d]
        entry = DATA["equal"][str(n)]
        if ranking != entry["ranking"] or shown != entry["derivatives"]:
            stop("Table 3, n = %d: %s %s" % (n, ranking, shown))
        middle = (n + 1) // 2
        wanted = list(range(middle, 0, -1)) + list(range(middle + 1, n + 1))
        if (ranking == wanted) != (n <= 5):
            stop("Table 3, n = %d" % n)
        print("nearly equal abilities, n = %d: positions from the ablest juror to the weakest %s%s" % (n, ranking, "" if ranking == wanted else "  (not the ascending-descending order)"))


if __name__ == "__main__":
    generator = random.Random(2026)
    reliabilities()
    lemma_margins(generator)
    lemma_walk(generator)
    table_three()
    print("CONFIRMED")
