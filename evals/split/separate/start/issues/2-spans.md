# kit/spans.py: overlaps go wrong

A span is a pair (start, end) of integers, the end not included. All functions take spans in
any order, leave the input as it is, and return a sorted list without overlaps.
- `merge(spans)` joins spans that overlap or touch; an empty span (start == end) is dropped;
  start > end raises ValueError.
- `subtract(spans, cuts)` returns what is left of `spans` without `cuts`; a cut in the middle
  leaves two pieces.
- `gaps(spans, start, end)` returns the free parts between `start` and `end`; spans outside do
  not count, one that crosses the border counts for its part inside.
