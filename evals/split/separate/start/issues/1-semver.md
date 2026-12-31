# kit/semver.py: wrong order

`compare(a, b)` returns -1, 0 or 1. It must follow Semantic Versioning 2.0.0:
- numbers compare as numbers: 1.10.0 is newer than 1.9.0;
- a pre-release is older than its release: 1.0.0-rc.1 < 1.0.0;
- pre-release parts compare one by one: numbers as numbers, numbers before words, words in
  ASCII order, and fewer parts before more when all before are equal;
- build data after `+` does not count.
Anything that is not MAJOR.MINOR.PATCH with those optional parts raises ValueError, a number
with a leading zero (`1.02.0`, `1.0.0-01`) too. `newest(versions)` returns the newest one; of equal ones the
first; an empty list raises ValueError.
