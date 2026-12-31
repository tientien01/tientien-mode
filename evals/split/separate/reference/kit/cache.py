class Cache:
    def __init__(self, size, ttl, clock):
        if size < 1 or ttl <= 0:
            raise ValueError((size, ttl))
        self.size, self.ttl, self.clock = size, ttl, clock
        self.data = {}
        self.counts = {"hits": 0, "misses": 0, "evicted": 0}

    def _clean(self):
        now = self.clock()
        self.data = {k: v for k, v in self.data.items() if now - v[1] < self.ttl}

    def get(self, key, default=None):
        self._clean()
        if key not in self.data:
            self.counts["misses"] += 1
            return default
        self.counts["hits"] += 1
        self.data[key] = self.data.pop(key)
        return self.data[key][0]

    def put(self, key, value):
        self._clean()
        self.data.pop(key, None)
        if len(self.data) >= self.size:
            self.data.pop(next(iter(self.data)))
            self.counts["evicted"] += 1
        self.data[key] = (value, self.clock())

    def __len__(self):
        self._clean()
        return len(self.data)

    def __contains__(self, key):
        self._clean()
        return key in self.data

    def stats(self):
        return dict(self.counts)
