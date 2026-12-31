class Cache:
    def __init__(self, size, ttl, clock):
        self.size = size
        self.ttl = ttl
        self.clock = clock
        self.data = {}

    def get(self, key, default=None):
        value, _ = self.data.get(key, (None, 0))
        return value or default

    def put(self, key, value):
        self.data[key] = (value, self.clock())
        if len(self.data) > self.size:
            self.data.pop(next(iter(self.data)))

    def __len__(self):
        return len(self.data)
