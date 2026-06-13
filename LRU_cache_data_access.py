import random
import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

    def delete(self, key):
        if key in self.cache:
            del self.cache[key]

    def keys(self):
        return list(self.cache.keys())

    def clear(self):
        self.cache.clear()


CACHE_SIZE = 1000
lru_cache = LRUCache(CACHE_SIZE)


def range_sum_no_cache(array, left, right):
    return sum(array[left : right + 1])


def update_no_cache(array, index, value):
    array[index] = value


def range_sum_with_cache(array, left, right):
    key = (left, right)
    cached_value = lru_cache.get(key)
    if cached_value != -1:
        return cached_value

    range_sum = sum(array[left : right + 1])
    lru_cache.put(key, range_sum)
    return range_sum


def update_with_cache(array, index, value):
    array[index] = value

    keys_to_delete = []
    for left, right in lru_cache.keys():
        if left <= index <= right:
            keys_to_delete.append((left, right))

    for key in keys_to_delete:
        lru_cache.delete(key)


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


def run_without_cache(array, queries):
    start_time = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(array, query[1], query[2])
        else:
            update_no_cache(array, query[1], query[2])
    return time.perf_counter() - start_time


def run_with_cache(array, queries):
    lru_cache.clear()
    start_time = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(array, query[1], query[2])
        else:
            update_with_cache(array, query[1], query[2])
    return time.perf_counter() - start_time


if __name__ == "__main__":
    random.seed(42)

    n = 100_000
    q = 50_000

    initial_array = [random.randint(1, 1000) for _ in range(n)]
    queries = make_queries(n, q)

    array_no_cache = initial_array.copy()
    array_with_cache = initial_array.copy()

    time_no_cache = run_without_cache(array_no_cache, queries)
    time_with_cache = run_with_cache(array_with_cache, queries)

    speed_up = time_no_cache / time_with_cache if time_with_cache > 0 else float("inf")

    print(f"Без кешу : {time_no_cache:6.2f} c")
    print(f"LRU-кеш  : {time_with_cache:6.2f} c  (прискорення x{speed_up:.2f})")
