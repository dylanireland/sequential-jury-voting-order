# The best voting order of a jury that votes in public

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.10748](https://hexagonmath.org/2612.10748).

A jury votes one member after the other, and everybody hears the earlier votes. Some members judge better than
others. Who should speak first? S. Alpern and B. Chen studied this question in a simple model [1]. They found the
best order for three jurors and conjectured a rule for all juries of odd size. The paper in this repository,
[paper.tex](paper.tex), shows that the rule is wrong for five jurors and for every larger odd number.

## The model

One of two alternatives A and B is right, each with probability 1/2. Every juror gets a private hint, a number
between -1 and 1. High numbers speak for A, low numbers for B, and the more able the juror is, the more one can
trust the hint. The ability is a number between 0 and 1. With ability a, a juror who votes alone is right with
probability 1/2 + a/4.

Everybody votes for the alternative that looks more likely after the own hint and all earlier votes. The majority
decides. The reliability of an order is the probability that the majority is right.

Take the abilities 1/4, 1/2 and 3/4. The reliability depends on the order:

| First | Second | Third | Reliability |
| --- | --- | --- | --- |
| 1/2 | 3/4 | 1/4 | 0.7083 |
| 3/4 | 1/2 | 1/4 | 0.6985 |
| 1/4 | 3/4 | 1/2 | 0.6984 |
| 3/4 | 1/4 | 1/2 | 0.6875 |
| 1/4 | 1/2 | 3/4 | 0.6698 |
| 1/2 | 1/4 | 3/4 | 0.6250 |

If the best juror votes first, the others tend to copy this vote, and their own hints are lost. If the best juror
votes last, the decision has often been made before.

## The conjecture

Alpern and Chen proved that for three jurors the order in the first row is always the best one: the middle juror
first, then the best one, then the weakest one. For larger juries they proposed the ascending-descending order.
The better half of the jury, with the middle juror, votes first, from the middle one up to the best one. Then the
others vote, from the strongest to the weakest. They conjectured that no order is more reliable.

## The answer

Take five jurors with the abilities 1/5, 1/4, 3/10, 7/20, 2/5.

| Order | Reliability |
| --- | --- |
| ascending-descending: 3/10, 7/20, 2/5, 1/4, 1/5 | 0.634534... |
| better: 1/4, 7/20, 2/5, 3/10, 1/5 | 0.634609... |

So it is better if the middle juror and the next weaker one change places. For seven jurors there are simpler
examples, such as the abilities 1/20, 2/20, ..., 7/20. The paper proves that the rule fails for some jury of
every odd size from five on.

The rule is still good advice. In a computer search the best order was never better by more than 0.0003 for five
jurors and by more than 0.0011 for seven. In random juries of five the rule failed about once in 600 cases, and
in random juries of seven about once in 18.

## The idea of the proof

After every vote, let the margin be the probability of A minus the probability of B. Only the margin matters for
the next juror. If all abilities are small, the margin follows a simple rule: halve it, then add or subtract a
number that is proportional to the ability of the juror. The chances of adding and subtracting are proportional
to the size of the result. The reliability grows with the average size of the margin at the end. With this rule
one can compare two orders by hand.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about 20 seconds. The last line has to be
CONFIRMED. The program starts from the model and computes with fractions, so nothing is rounded, except where it
compares thousands of orders. With `python3 verify.py tables` it also prints the tables of the paper.

    python3 second_check.py

This takes about ten seconds and shares no code with the first program. It uses the formulas in the paper of
Alpern and Chen, goes through all possible records of votes, and gets the same values. It also tests the steps of
the proof. The exact fractions are in [data.json](data.json). Both programs run on GitHub after every change.

## Earlier work

- S. Alpern and B. Chen [1] proved the result for three jurors and made the conjecture. They tested it with
  simulations for one jury of five and for 500 random juries of seven.
- In another model, where the hints are cards drawn from a deck, S. Alpern, B. Chen, V. Lee and C. Pan [2] studied
  the same question. For five jurors other orders are better on average there, see the theses of C. Pan [3] and
  V. Lee [4].

How the work was made is stated in the Acknowledgments of the paper.

## What stays open

For five jurors only two orders ever came out best in a million random juries: the ascending-descending order and
the one in the table above. Is one of them always the best? And can the difference become large for large juries?

## References

1. S. Alpern and B. Chen, [Optimizing voting order on sequential juries: a median voter theorem and
   beyond](https://doi.org/10.1007/s00355-021-01370-7), *Social Choice and Welfare* 58 (2022), 527-565.
   [arXiv:2006.14045](https://arxiv.org/abs/2006.14045v2).
2. S. Alpern, B. Chen, V. Lee and C. Pan, [Optimizing voting order on sequential juries: a sealed card
   model](https://doi.org/10.2139/ssrn.3761745), preprint, 2021.
3. C. Pan, [Optimal voting order under sequential voting schemes](https://doi.org/10.82444/warw.33836572), Ph.D.
   thesis, University of Warwick, 2021.
4. V. Lee, [Three essays on sequential learning in search-pursuit games and jury voting
   problems](https://doi.org/10.82444/warw.33822985), Ph.D. thesis, University of Warwick, 2021.

The paper has the full list of references.

## License and citation

Programs and data: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
