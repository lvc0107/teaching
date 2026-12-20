"""
Más difíciles (30+ min)

8. LRU Cache (diseño de clase)
Implement a class LRUCache(capacity)
with get(key) (returns -1 if missing) and put(key, value). When capacity is exceeded,
evict the least recently used key. Both operations must be O(1).

cache = LRUCache(2)
cache.put(1, 1); cache.put(2, 2)
cache.get(1)    => 1
cache.put(3, 3)            # evicts key 2
cache.get(2)    => -1
"""

from collections import OrderedDict

class LRUCache:
    # get: O(1) | put: O(1) (lookup, move_to_end y popitem son O(1) en OrderedDict).
    # Espacio total: O(capacity).
    def __init__(self, capacity):
        self.capacity = capacity
        # OrderedDict es un dict que recuerda el orden de inserción.
        # Aquí el orden representa el uso: el primero es el menos reciente
        # y el último es el más reciente. Sus operaciones son O(1).
        self.store = OrderedDict()

    def get(self, key):
        if key not in self.store:
            return -1
        # move_to_end(key) mueve la clave al final (la marca como la más reciente).
        self.store.move_to_end(key)
        return self.store[key]

    def put(self, key, value):
        if key in self.store:
            self.store.move_to_end(key)
        self.store[key] = value
        if len(self.store) > self.capacity:
            # popitem(last=False) elimina el primer elemento, es decir,
            # el menos recientemente usado.
            self.store.popitem(last=False)


if __name__ == "__main__":
    # 1. Ejemplo del enunciado
    c = LRUCache(2)
    c.put(1, 1); c.put(2, 2)
    print(c.get(1))   # 1
    c.put(3, 3)       # expulsa la clave 2
    print(c.get(2))   # -1
    print(c.get(3))   # 3
    print(c.get(1))   # 1

    # 2. get actualiza el uso reciente
    c = LRUCache(2)
    c.put(1, 1); c.put(2, 2)
    c.get(1)          # ahora la menos usada es 2
    c.put(3, 3)
    print(c.get(2))   # -1
    print(c.get(1))   # 1

    # 3. Reescribir una clave existente no expulsa nada
    c = LRUCache(2)
    c.put(1, 1); c.put(2, 2)
    c.put(1, 10)      # actualiza el valor y marca 1 como reciente
    print(c.get(1))   # 10
    print(c.get(2))   # 2

    # 4. Reescribir marca la clave como reciente
    c = LRUCache(2)
    c.put(1, 1); c.put(2, 2)
    c.put(1, 100)
    c.put(3, 3)       # expulsa 2
    print(c.get(2))   # -1
    print(c.get(1))   # 100

    # 5. Capacidad 1
    c = LRUCache(1)
    c.put(1, 1)
    c.put(2, 2)       # expulsa 1
    print(c.get(1))   # -1
    print(c.get(2))   # 2

    # 6. Clave inexistente
    print(LRUCache(2).get(99))  # -1

    # 7. Instancias independientes
    a = LRUCache(2); b = LRUCache(2)
    a.put(1, 1)
    print(b.get(1))   # -1

    # 8. Secuencia larga
    c = LRUCache(3)
    for k in (1, 2, 3):
        c.put(k, k)
    c.get(1)          # orden de uso: 2, 3, 1
    c.put(4, 4)       # expulsa 2
    c.get(3)          # orden de uso: 1, 4, 3
    c.put(5, 5)       # expulsa 1
    print([c.get(k) for k in (1, 2, 3, 4, 5)])  # [-1, -1, 3, 4, 5]

