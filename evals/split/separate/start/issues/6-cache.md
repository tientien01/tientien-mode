# kit/cache.py: old values come back

`Cache(size, ttl, clock)`; `clock()` returns seconds.
- `get(key, default=None)` returns the value until `ttl` seconds after its last `put`; at
  exactly `ttl` it is gone. A read makes a key the most recently used, it does not make it live longer.
- `put(key, value)` stores or replaces and starts its time again. Over `size`, expired keys go
  first; when none is expired, the least recently used one goes.
- `len(cache)` counts live keys only. `key in cache` tells whether it is live and changes no order.
- `None` is a value like any other: `get` returns it, not the default.
- `stats()` returns `{"hits": n, "misses": n, "evicted": n}`; evicted counts live keys that had
  to go for size, not expired ones. `in` and `len` count as neither hit nor miss.
- A size below 1 or a ttl of 0 or less raises ValueError.
