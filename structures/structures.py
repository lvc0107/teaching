"""Ejemplos de cada estructura de datos (built-in y collections) y de cada uno de sus métodos.

Ejecuta: python3 structures.py
Cada línea muestra:  expresión  ->  resultado
"""

import copy
import math
import string
import unicodedata
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_DOWN, ROUND_UP, getcontext, localcontext
from fractions import Fraction
from itertools import (
    accumulate,
    batched,
    chain,
    combinations,
    combinations_with_replacement,
    compress,
    count,
    cycle,
    dropwhile,
    filterfalse,
    groupby,
    islice,
    pairwise,
    permutations,
    product,
    repeat,
    starmap,
    takewhile,
    tee,
    zip_longest,
)
from collections import (
    ChainMap,
    Counter,
    OrderedDict,
    UserDict,
    UserList,
    UserString,
    defaultdict,
    deque,
    namedtuple,
)


def title(name):
    print(f"\n=== {name} ===")


def p(label, value):
    print(f"  {label:<48} -> {value!r}")


# ---------------------------------------------------------------- built-in
def demo_list():
    title("list")
    # Complejidad (n = len(lista), k = len del argumento). Formato: tiempo | espacio extra
    # append(x)            O(1) amortizado | O(1)
    # extend(it)           O(k)            | O(1)
    # insert(i, x)         O(n)            | O(1)   (desplaza los elementos a la derecha)
    # pop()                O(1)            | O(1)
    # pop(i) / pop(0)      O(n)            | O(1)   (desplaza elementos)
    # remove(x)            O(n)            | O(1)   (busca y desplaza)
    # index(x) / count(x)  O(n)            | O(1)
    # x in lista           O(n)            | O(1)
    # lista[i] / len()     O(1)            | O(1)
    # reverse()            O(n)            | O(1)
    # sort()               O(n log n)      | O(n)   (Timsort; mejor caso O(n) si ya está ordenada)
    # copy() / lista[:]    O(n)            | O(n)
    # clear()              O(n)            | O(1)
    # a + b                O(n + k)        | O(n + k)
    # a * m                O(n * m)        | O(n * m)
    # quitar todas las ocurrencias (comprensión)  O(n) | O(n)
    a = [3, 1, 2]
    a.append(4); p("append(4) sobre [3,1,2]", a)  # -> [3, 1, 2, 4]
    a = [1, 2]; a.extend([3, 4]); p("extend([3,4]) sobre [1,2]", a)  # -> [1, 2, 3, 4]
    a = [1, 3]; a.insert(1, 2); p("insert(1, 2) sobre [1,3]", a)  # -> [1, 2, 3]
    a = [1, 2, 3]; p("pop() sobre [1,2,3]", a.pop()); p("  lista después", a)  # -> 3 ; [1, 2]
    a = [1, 2, 3]; p("pop(0) sobre [1,2,3]", a.pop(0)); p("  lista después", a)  # -> 1 ; [2, 3]
    a = [1, 2, 3]; p("pop(1) sobre [1,2,3]", a.pop(1)); p("  lista después", a)  # -> 2 ; [1, 3]
    try:
        a = [1, 2, 3]; a.pop(4)
    except IndexError:
        p("pop(4) sobre [1,2,3]  IndexError", "IndexError")  # -> 'IndexError'
    a = [1, 2, 3, 2]; a.remove(2); p("remove(2) Remove first occurrence of value sobre [1,2,3,2]", a)  # -> [1, 3, 2]
    try:
        a = [1, 2, 3, 2]; a.remove(4)
    except ValueError:
        p("remove(4) sobre [1,2,3,2]  ValueError", "ValueError")  # -> 'ValueError'

    a = [1, 2, 3, 2, 4, 2]
    a = [x for x in a if x != 2]  # [1, 3, 4]
    p("remove all occurrences of 2 over [1, 2, 3, 2, 4, 2] in O(n)", a)  # -> [1, 3, 4]

    a = [1, 2, 3]; a.reverse(); p("reverse() sobre [1,2,3]", a)  # -> [3, 2, 1]
    a = [3, 1, 2]; a.sort(); p("sort() sobre [3,1,2]", a)  # -> [1, 2, 3]
    a = ["bb", "a", "ccc"]; a.sort(key=len, reverse=True); p("sort(key=len, reverse=True)", a)  # -> ['ccc', 'bb', 'a']
    a = ["bb", "a", "ccc"]; a.sort(key=len, reverse=False); p("sort(key=len, reverse=False)", a)  # -> ['a', 'bb', 'ccc']
    a = [1, 2, 2, 3]; p("count(2) sobre [1,2,2,3]", a.count(2))  # -> 2
    p("index(3) sobre [1,2,2,3]", a.index(3))  # -> 3
    b = a.copy(); b.append(9); p("copy() original)", a)  # -> [1, 2, 2, 3]
    b = a.copy(); b.append(9); p("copy() new instance modified", b)  # -> [1, 2, 2, 3, 9]
    a.clear(); p("clear()", a)  # -> []


def demo_slices():
    title("slices [inicio:fin:paso]")
    # Complejidad: a[i:j:k] crea una lista nueva con m elementos -> O(m) tiempo | O(m) espacio.
    # a[:] copia todo: O(n) | O(n). Asignar a[i:j] = it: O(n + k). del a[i:j]: O(n).
    # Es una copia superficial: los elementos internos se comparten.
    a = [10, 20, 30, 40, 50]
    p("a = [10,20,30,40,50]; a[1:4] (desde el índice 1 hasta el índice 4 excluido)", a[1:4])  # -> [20, 30, 40]
    p("a[:2] (desde el inicio hasta el indice 2, excluido", a[:2])  # -> [10, 20]
    p("a[2:] (hasta el final desde el indice 2 incluido)", a[2:])  # -> [30, 40, 50]
    p("a[:] (copia superficial: shallow copy)", a[:])  # -> [10, 20, 30, 40, 50]
    # Copia superficial: crea un contenedor nuevo, pero sus elementos siguen
    # siendo los mismos objetos que en el original (solo se copia la "caja").
    #   b = a[:]  ->  b is a es False, así que b[0] = 99 no cambia a.
    # Con elementos inmutables (números, strings) no hay problema. Con elementos
    # mutables (listas, dicts) el interior se comparte:
    #   a = [[1, 2], [3, 4]]; b = a[:]
    #   b.append([5])     -> no afecta a a
    #   b[0].append(99)   -> SÍ afecta a a, porque a[0] is b[0]
    # Para una copia independiente usa copy.deepcopy (ver demo_copy()).
    # Otras formas de copia superficial: a.copy(), list(a), copy.copy(a).
    p("a[-2:] (últimos 2)", a[-2:])  # -> [40, 50]
    p("a[:-1] (todos menos el último)", a[:-1])  # -> [10, 20, 30, 40]
    p("a[1:-1] (sin primero ni último)", a[1:-1])  # -> [20, 30, 40]
    p("a[::2] (de 2 en 2)", a[::2])  # -> [10, 30, 50]
    p("a[1::2] (de 2 en 2 desde el índice 1)", a[1::2])  # -> [20, 40]
    p("a[::-1] (invertida)", a[::-1])  # -> [50, 40, 30, 20, 10]
    p("a[3:0:-1] (hacia atrás, sin el índice 0)", a[3:0:-1])  # -> [40, 30, 20]
    p("a[::-2] (hacia atrás de 2 en 2)", a[::-2])  # -> [50, 30, 10]
    p("a[1:100] (fuera de rango, sin error)", a[1:100])  # -> [20, 30, 40, 50]
    p("a[3:1] (inicio > fin -> vacío)", a[3:1])  # -> []
    p("a[10:] (vacío)", a[10:])  # -> []

    b = a[:]
    b[0] = 99
    p("a[:] es copia: original tras b[0] = 99", a)  # -> [10, 20, 30, 40, 50]

    b = [1, 2, 3, 4, 5]
    b[1:3] = [20, 30, 40]; p("asignar slice [1:3] = [20,30,40]", b)  # -> [1, 20, 30, 40, 4, 5]
    b = [1, 2, 3, 4, 5]
    b[1:3] = []; p("asignar slice vacío elimina", b)  # -> [1, 4, 5]
    b = [1, 2, 3, 4, 5]
    del b[::2]; p("del b[::2] (elimina posiciones pares)", b)  # -> [2, 4]
    b = [1, 2, 3, 4, 5]
    b[::2] = [0, 0, 0]; p("b[::2] = [0,0,0] (mismo tamaño con paso)", b)  # -> [0, 2, 0, 4, 0]
    b = [1, 2, 3]
    b[1:1] = ["x", "y"]; p("b[1:1] = [...] inserta sin reemplazar", b)  # -> [1, 'x', 'y', 2, 3]
    b = [1, 2, 3]
    b[len(b):] = [4, 5]; p("b[len(b):] = [...] equivale a extend", b)  # -> [1, 2, 3, 4, 5]

    s = "abcdefg"
    p("str: 'abcdefg'[2:5]", s[2:5])  # -> 'cde'
    p("str: 'abcdefg'[::-1] (invertir)", s[::-1])  # -> 'gfedcba'
    p("str: palíndromo 'oso' == 'oso'[::-1]", "oso" == "oso"[::-1])  # -> True
    p("tupla: (1,2,3,4)[1:3]", (1, 2, 3, 4)[1:3])  # -> (2, 3)
    p("range: range(10)[2:8:2]", range(10)[2:8:2])  # -> range(2, 8, 2)
    p("bytes: b'abcdef'[1:4]", b"abcdef"[1:4])  # -> b'bcd'

    sl = slice(1, 4)
    p("objeto slice(1, 4) reutilizable", (a[sl], s[sl]))  # -> ([20, 30, 40], 'bcd')
    p("slice(None, None, -1) equivale a [::-1]", a[slice(None, None, -1)])  # -> [50, 40, 30, 20, 10]
    p("slice.indices(5) normaliza límites", slice(1, 100).indices(5))  # -> (1, 5, 1)

    m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    p("matriz: primera columna [row[0] for row in m]", [row[0] for row in m])  # -> [1, 4, 7]
    p("matriz: primeras 2 filas m[:2]", m[:2])  # -> [[1, 2, 3], [4, 5, 6]]
    p("matriz: submatriz [row[:2] for row in m[:2]]", [row[:2] for row in m[:2]])  # -> [[1, 2], [4, 5]]

    n = [1, 2, 3, 4, 5, 6]
    k = 2
    p("rotar a la izquierda n[k:] + n[:k]", n[k:] + n[:k])  # -> [3, 4, 5, 6, 1, 2]
    p("rotar a la derecha n[-k:] + n[:-k]", n[-k:] + n[:-k])  # -> [5, 6, 1, 2, 3, 4]
    p("dividir en la mitad", (n[: len(n) // 2], n[len(n) // 2 :]))  # -> ([1, 2, 3], [4, 5, 6])
    p("agrupar de 2 en 2", [n[i : i + 2] for i in range(0, len(n), 2)])  # -> [[1, 2], [3, 4], [5, 6]]
    p("ventanas de tamaño 3", [n[i : i + 3] for i in range(len(n) - 2)])  # -> [[1, 2, 3], [2, 3, 4], [3, 4, 5], [4, 5, 6]]

    p("deque no admite slices (usa itertools.islice)", list(islice(deque(n), 1, 4)))  # -> [2, 3, 4]
    try:
        deque(n)[1:3]
    except TypeError as e:
        p("deque[1:3] lanza", type(e).__name__)  # -> 'TypeError'


def demo_tuple():
    title("tuple")
    # Complejidad (n = len(tupla)). Formato: tiempo | espacio extra
    # t[i] / len(t)        O(1)     | O(1)
    # count(x) / index(x)  O(n)     | O(1)
    # x in t               O(n)     | O(1)
    # t[i:j]               O(m)     | O(m)   (m = elementos del slice)
    # t + u                O(n + k) | O(n + k)
    # tuple(it)            O(n)     | O(n)
    # Desempaquetado       O(n)     | O(1)
    # Es inmutable: no hay append/remove; "modificar" implica crear otra, O(n).
    t = (1, 2, 2, 3)
    p("count(2) sobre (1,2,2,3)", t.count(2))  # -> 2
    p("index(3) sobre (1,2,2,3)", t.index(3))  # -> 3
    p("t[1:4]", t[1:4])  # -> (2, 2, 3)
    x, y = (10, 20); p("desempaquetado x, y = (10, 20)", (x, y))  # -> (10, 20)
    x, y = [10, 20]; p("desempaquetado x, y = [10, 20]", (x, y))  # -> [10, 20


def demo_dict():
    title("dict")
    # Complejidad (n = len(dict), k = len del argumento). Promedio; peor caso O(n) por colisiones.
    # Formato: tiempo | espacio extra
    # d[k] / get(k) / k in d   O(1)      | O(1)
    # d[k] = v / setdefault    O(1)      | O(1)
    # pop(k) / del d[k]        O(1)      | O(1)
    # popitem()                O(1)      | O(1)   (LIFO)
    # update(otro)             O(k)      | O(1)
    # keys()/values()/items()  O(1)      | O(1)   (son vistas, no copian)
    # list(d) / iterar         O(n)      | O(n) al convertir a lista, O(1) al iterar
    # copy()                   O(n)      | O(n)
    # clear()                  O(n)      | O(1)
    # fromkeys(it)             O(k)      | O(k)
    # d | otro                 O(n + k)  | O(n + k)
    d = {"a": 1, "b": 2}
    p("get('a')", d.get("a"))  # -> 1
    p("get('z', 0)", d.get("z", 0))  # -> 0
    p("keys()", list(d.keys()))  # -> ['a', 'b']
    p("values()", list(d.values()))  # -> [1, 2]
    p("items()", list(d.items()))  # -> [('a', 1), ('b', 2)]
    d2 = dict(d); d2.update({"b": 20, "c": 3}); p("update({'b':20,'c':3})", d2)  # -> {'a': 1, 'b': 20, 'c': 3}
    d2 = dict(d); p("setdefault('c', 3)", d2.setdefault("c", 3)); p("  dict después", d2)  # -> 3 ; {'a': 1, 'b': 2, 'c': 3}
    d2 = dict(d); p("pop('a')", d2.pop("a")); p("pop('z', None)", d2.pop("z", None))  # -> 1 ; None
    d2 = dict(d); p("popitem() (último insertado)", d2.popitem())  # -> ('b', 2)
    p("fromkeys(['x','y'], 0)", dict.fromkeys(["x", "y"], 0))  # -> {'x': 0, 'y': 0}
    c = d.copy(); c["a"] = 99; p("copy() y modificar la copia (original)", d)  # -> {'a': 1, 'b': 2}
    d2 = dict(d); d2.clear(); p("clear()", d2)  # -> {}


def demo_set():
    title("set")
    # Complejidad (n = len(a), k = len(b)). Promedio; peor caso por colisiones de hash: O(n) por op.
    # Formato: tiempo | espacio extra
    # add(x) / remove(x) / discard(x) / x in s   O(1)               | O(1)
    # pop()                                      O(1)               | O(1)
    # union(b) / a | b                           O(n + k)           | O(n + k)
    # intersection(b) / a & b                    O(min(n, k))       | O(min(n, k))
    #   (recorre el más chico y busca en el grande; peor caso O(n * k))
    # difference(b) / a - b                      O(n)               | O(n)
    # symmetric_difference(b) / a ^ b            O(n + k)           | O(n + k)
    # update(b)                                  O(k)               | O(1)
    # intersection_update(b)                     O(min(n, k))       | O(min(n, k)) temporal
    # difference_update(b)                       O(k)               | O(1)
    # symmetric_difference_update(b)             O(k)               | O(k)
    # issubset(b) / a <= b                       O(n)               | O(1)
    # issuperset(b) / a >= b                     O(k)               | O(1)
    # isdisjoint(b)                              O(min(n, k))       | O(1)
    # copy() / set(a)                            O(n)               | O(n)
    # clear()                                    O(n)               | O(1)
    # len(s)                                     O(1)               | O(1)
    a, b = {1, 2, 3}, {3, 4}
    s = {1, 2}; s.add(3); p("add(3) sobre {1,2}", s)  # -> {1, 2, 3}
    s = {1, 2, 3}; s.remove(2); p("remove(2) sobre {1,2,3}", s)  # -> {1, 3}
    try:
        s = {1, 2, 3}; s.remove(99); p("remove(99) sobre {1,2,3}", s)  # -> KeyError
    except KeyError:
        p("remove(99) sobre {1,2,3}  KeyError", "KeyError")  # -> 'KeyError'
    s = {1, 2, 3}; s.discard(99); p("discard(99) (sin error)", s)  # -> {1, 2, 3}
    s = {1}; p("pop() sobre {1}", s.pop())  # -> 1
    p("pop() sobre {1}", s)  # -> {}
    try:
        set().pop()  # KeyError: 'pop from an empty set'
    except KeyError:
        p("pop() sobre set()  KeyError", "KeyError")  # -> 'KeyError'
    p("union({3,4})", a.union(b))  # -> {1, 2, 3, 4}
    p("intersection({3,4})", a.intersection(b))  # -> {3}
    p("difference({3,4})", a.difference(b))  # -> {1, 2}
    p("symmetric_difference({3,4})", a.symmetric_difference(b))  # -> {1, 2, 4}
    # symmetric_difference: elementos que están en uno u otro set, pero NO en ambos
    # (unión menos intersección). El 3 está en a y b, por eso se excluye.
    #   a ^ b  ==  (a | b) - (a & b)  ==  (a - b) | (b - a)
    # - Es conmutativa: a ^ b == b ^ a (a - b no lo es).
    # - El operador ^ exige sets; el método acepta cualquier iterable (ej. una lista).
    # - symmetric_difference_update / ^= modifican el set en el lugar.
    # - Caso de uso: ver qué cambió entre dos conjuntos, ej. IDs que están en un
    #   sistema y no en el otro: {"t1","t2","t3"} ^ {"t2","t3","t4"} -> {'t1', 't4'}
    s = set(a); s.update({7}); p("update({7})", s)  # -> {1, 2, 3, 7}
    s = set(a); s.intersection_update(b); p("intersection_update({3,4})", s)  # -> {3}
    s = set(a); s.difference_update(b); p("difference_update({3,4})", s)  # -> {1, 2}
    s = set(a); s.symmetric_difference_update(b); p("symmetric_difference_update({3,4})", s)  # -> {1, 2, 4}
    p("issubset({1,2,3,4})", {1, 2}.issubset({1, 2, 3, 4}))  # -> True
    p("issuperset({1})", a.issuperset({1}))  # -> True
    p("isdisjoint({8,9})", a.isdisjoint({8, 9}))  # -> True
    c = a.copy(); c.add(9); p("copy() y modificar la copia (original)", a)  # -> {1, 2, 3}
    s = set(a); s.clear(); p("clear()", s)  # -> set()


def demo_frozenset():
    title("frozenset")
    # Misma complejidad que set para las operaciones de solo lectura (n = len(a), k = len(b)):
    # x in fs O(1) | union O(n + k) | intersection O(min(n, k)) | difference O(n)
    # symmetric_difference O(n + k) | issubset O(n) | issuperset O(k) | isdisjoint O(min(n, k))
    # Espacio de las operaciones que crean otro frozenset: igual que el resultado.
    # hash(fs): O(n) la primera vez. No tiene add/remove/update (es inmutable).
    a, b = frozenset({1, 2, 3}), frozenset({3, 4})
    p("union", set(a.union(b)))  # -> {1, 2, 3, 4}
    p("intersection", set(a.intersection(b)))  # -> {3}
    p("difference", set(a.difference(b)))  # -> {1, 2}
    p("symmetric_difference", set(a.symmetric_difference(b)))  # -> {1, 2, 4}
    p("issubset", frozenset({1}).issubset(a))  # -> True
    p("issuperset", a.issuperset({1, 2}))  # -> True
    p("isdisjoint", a.isdisjoint({8}))  # -> True
    p("copy() (mismo objeto, es inmutable)", a.copy() is a)  # -> True
    p("usado como clave de dict", {frozenset({1, 2}): "ok"}[frozenset({2, 1})])  # -> 'ok'


def demo_sorted():
    title("sorted() vs list.sort()")
    # Complejidad (n = elementos, Timsort):
    # sorted(it)    tiempo O(n log n) (mejor caso O(n) si ya está casi ordenado) | espacio O(n) (lista nueva)
    # lista.sort()  tiempo O(n log n)                                            | espacio O(n) auxiliar en el peor caso
    # key=...       añade O(n) llamadas a la función key y O(n) para guardar las claves
    # El orden estable permite ordenar por varios criterios en pasadas sucesivas.
    a = [3, 1, 2]
    p("sorted([3,1,2])", sorted(a))  # -> [1, 2, 3]
    p("  original intacta", a)  # -> [3, 1, 2]
    r = a.sort(); p("a.sort() devuelve", r); p("  a después", a)  # -> None ; [1, 2, 3]
    p("sorted(..., reverse=True)", sorted([3, 1, 2], reverse=True))  # -> [3, 2, 1]
    p("sorted('cab') (string)", sorted("cab"))  # -> ['a', 'b', 'c']
    p("sorted((3,1,2)) (tupla) devuelve lista", sorted((3, 1, 2)))  # -> [1, 2, 3]
    p("sorted({3,1,2}) (set)", sorted({3, 1, 2}))  # -> [1, 2, 3]
    p("sorted({'b':1,'a':2}) (ordena claves)", sorted({"b": 1, "a": 2}))  # -> ['a', 'b']
    p("sorted(d.items()) (por clave)", sorted({"b": 1, "a": 2}.items()))  # -> [('a', 2), ('b', 1)]
    p("sorted(d, key=d.get) (por valor)", sorted({"b": 1, "a": 2, "c": 0}, key=lambda k: {"b": 1, "a": 2, "c": 0}[k]))  # -> ['c', 'b', 'a']
    p("sorted(gen) (generador)", sorted(x * x for x in (3, -1, 2)))  # -> [1, 4, 9]
    p("key=len", sorted(["ccc", "a", "bb"], key=len))  # -> ['a', 'bb', 'ccc']
    p("key=str.lower (ignora mayúsculas)", sorted(["b", "A", "c"], key=str.lower))  # -> ['A', 'b', 'c']
    p("key=abs", sorted([-3, 1, -2], key=abs))  # -> [1, -2, -3]

    pares = [("a", 2), ("c", 3), ("b", 3), ("d", 1)]
    p("por 2º item asc", sorted(pares, key=lambda t: t[1]))  # -> [('d', 1), ('a', 2), ('c', 3), ('b', 3)]
    p("2º desc y 1º desc (reverse=True)", sorted(pares, key=lambda t: (t[1], t[0]), reverse=True))  # -> [('c', 3), ('b', 3), ('a', 2), ('d', 1)]
    p("2º desc y 1º asc (-t[1], t[0])", sorted(pares, key=lambda t: (-t[1], t[0])))  # -> [('b', 3), ('c', 3), ('a', 2), ('d', 1)]

    # Estabilidad: los iguales conservan su orden original
    p("estable: key=len en ['bb','aa','c','dd']", sorted(["bb", "aa", "c", "dd"], key=len))  # -> ['c', 'bb', 'aa', 'dd']

    # Ordenar en dos pasos aprovechando la estabilidad (útil con strings desc)
    palabras = ["pera", "uva", "kiwi", "fig"]
    por_alfa = sorted(palabras)
    p("len desc y alfabético asc (dos pasos)", sorted(por_alfa, key=len, reverse=True))  # -> ['kiwi', 'pera', 'fig', 'uva']

    p("sorted(counter.items(), key=...) top_k", sorted(Counter("abca").items(), key=lambda t: (-t[1], t[0])))  # -> [('a', 2), ('b', 1), ('c', 1)]
    p("sorted(list_of_lists) compara lexicográfico", sorted([[2, 1], [1, 5], [1, 2]]))  # -> [[1, 2], [1, 5], [2, 1]]
    p("sorted(reverse=True) es estable", sorted([("a", 1), ("b", 1)], key=lambda t: t[1], reverse=True))  # -> [('a', 1), ('b', 1)]
    p("min / max con key (alternativa sin ordenar)", (min(["bb", "a"], key=len), max(["bb", "a"], key=len)))  # -> ('a', 'bb')

    b = ["bb", "a", "ccc"]
    b.sort(key=len, reverse=True); p("list.sort(key=len, reverse=True) en el lugar", b)  # -> ['ccc', 'bb', 'a']
    try:
        sorted([1, "a"])
    except TypeError as e:
        p("tipos mezclados lanza TypeError", type(e).__name__)  # -> 'TypeError'


def demo_copy():
    title("copy vs deepcopy")
    # Complejidad (n = elementos del contenedor, N = total de objetos anidados):
    # b = a              O(1) | O(1)   (solo otra referencia)
    # copy.copy / .copy() O(n) | O(n)  (copia superficial: contenedor nuevo, elementos compartidos)
    # copy.deepcopy       O(N) | O(N)  (copia todo; usa un memo para referencias circulares)
    a = [[1, 2], [3, 4]]
    b = a
    b.append([5]); p("b = a comparte TODO: a después de b.append", a)  # -> [[1, 2], [3, 4], [5]]

    a = [[1, 2], [3, 4]]
    for label, c in (("a.copy()", a.copy()), ("list(a)", list(a)), ("a[:]", a[:]), ("copy.copy(a)", copy.copy(a))):
        c[0].append(99)
        p(f"{label} superficial: a tras c[0].append(99)", a)  # -> [[1, 2, 99], [3, 4]] (las 4 veces)
        a[0].remove(99)

    d = copy.deepcopy(a)
    d[0].append(99); d[1].append(77)
    p("deepcopy: copia modificada", d)  # -> [[1, 2, 99], [3, 4, 77]]
    p("deepcopy: original intacto", a)  # -> [[1, 2], [3, 4]]
    p("deepcopy: ¿mismos objetos internos?", a[0] is d[0])  # -> False

    s = a.copy(); s.append([9])
    p("copia superficial: agregar al contenedor no afecta", a)  # -> [[1, 2], [3, 4]]

    cfg = {"db": {"host": "x", "ports": [1, 2]}}
    sup, prof = cfg.copy(), copy.deepcopy(cfg)
    sup["db"]["host"] = "cambiado"
    p("dict anidado: superficial modifica el original", cfg)  # -> {'db': {'host': 'cambiado', 'ports': [1, 2]}}
    prof["db"]["ports"].append(3)
    p("dict anidado: deepcopy no lo modifica", cfg)  # -> {'db': {'host': 'cambiado', 'ports': [1, 2]}}

    ds = {"a": {1, 2}, "b": [1]}
    ds_sup, ds_prof = ds.copy(), copy.deepcopy(ds)
    ds_sup["a"].add(3)
    p("dict con set: copy() comparte el set interno", ds)  # -> {'a': {1, 2, 3}, 'b': [1]}
    ds_prof["a"].add(99)
    p("dict con set: deepcopy no lo modifica", ds)  # -> {'a': {1, 2, 3}, 'b': [1]}

    sc = {1, 2}; sc_copy = set(sc); sc_copy.add(3)
    p("set de inmutables: set(s) basta (original)", sc)  # -> {1, 2}
    fs = {frozenset({1}), (1, 2)}
    p("set de frozenset/tupla: elementos inmutables, copy() seguro", copy.copy(fs) == copy.deepcopy(fs))  # -> True

    mal = [[0] * 3] * 3
    mal[0][0] = 1
    p("trampa [[0]*3]*3 (filas repetidas)", mal)  # -> [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
    bien = [[0] * 3 for _ in range(3)]
    bien[0][0] = 1
    p("correcto [[0]*3 for _ in range(3)]", bien)  # -> [[1, 0, 0], [0, 0, 0], [0, 0, 0]]

    m = [[1, 2], [3, 4]]
    m2 = copy.deepcopy(m); m2[0][0] = 100
    p("matriz: deepcopy", (m, m2))  # -> ([[1, 2], [3, 4]], [[100, 2], [3, 4]])

    t = ([1], [2])
    t2 = copy.deepcopy(t); t2[0].append(9)
    p("tupla con listas: deepcopy independiente", (t, t2))  # -> (([1], [2]), ([1, 9], [2]))
    p("inmutables atómicos se reutilizan: deepcopy(5) is 5", copy.deepcopy(5) == 5)  # -> True

    c1 = [1, 2]; c1.append(c1)
    c2 = copy.deepcopy(c1)
    p("referencia circular soportada", (c2[2] is c2, c2[2] is c1))  # -> (True, False)

    class Punto:
        def __init__(self, x, tags):
            self.x, self.tags = x, tags

    p1 = Punto(1, ["a"])
    sup_obj, prof_obj = copy.copy(p1), copy.deepcopy(p1)
    sup_obj.tags.append("b")
    p("objeto: copy comparte atributos mutables", p1.tags)  # -> ['a', 'b']
    prof_obj.tags.append("c")
    p("objeto: deepcopy no los comparte", p1.tags)  # -> ['a', 'b']

    class Conexion:
        def __init__(self):
            self.recurso = "abierto"

        def __deepcopy__(self, memo):
            nueva = Conexion()
            nueva.recurso = "nuevo"
            return nueva

    p("__deepcopy__ personalizado", copy.deepcopy(Conexion()).recurso)  # -> 'nuevo'

    od = OrderedDict(a=[1])
    od2 = copy.deepcopy(od); od2["a"].append(2)
    p("OrderedDict/defaultdict/deque también se copian", (od, od2))  # -> (OrderedDict({'a': [1]}), OrderedDict({'a': [1, 2]}))
    p("deepcopy de deque", copy.deepcopy(deque([[1], [2]])))  # -> deque([[1], [2]])
    p("deepcopy de set de tuplas", copy.deepcopy({(1, 2), (3, 4)}) == {(1, 2), (3, 4)})  # -> True


def demo_range():
    title("range")
    # range guarda solo start/stop/step: crear range(n) es O(1) tiempo | O(1) espacio.
    # len(r), r[i], r.start/.stop/.step: O(1) | O(1)
    # x in r (con ints): O(1) | O(1)  (aritmética, no recorre)
    # r.index(x) / r.count(x): O(1) para ints | O(1)
    # list(r) / iterar completo: O(n) | O(n) al convertir a lista, O(1) al iterar
    # reversed(r) y slices r[i:j]: O(1) | O(1)  (devuelven otro range)
    r = range(2, 10, 2)
    p("list(range(2, 10, 2))", list(r))  # -> [2, 4, 6, 8]
    p("start, stop, step", (r.start, r.stop, r.step))  # -> (2, 10, 2)
    p("count(4)", r.count(4))  # -> 1
    p("index(6)", r.index(6))  # -> 2
    p("len / 'in' en O(1): 8 in r", 8 in r)  # -> True


def demo_str():
    title("str")
    # Complejidad (n = len(s), k = len del argumento). Los str son inmutables: casi todo crea un str nuevo.
    # Formato: tiempo | espacio extra
    # len(s) / s[i]                         O(1)      | O(1)
    # s[i:j]                                O(m)      | O(m)
    # upper/lower/title/capitalize/swapcase/casefold  O(n) | O(n)
    # strip/lstrip/rstrip                   O(n)      | O(n)
    # replace(a, b)                         O(n)      | O(n)
    # split()/splitlines()/partition()      O(n)      | O(n)
    # "sep".join(lista)                     O(total)  | O(total)   (mucho mejor que concatenar con + en bucle: O(n^2))
    # find/index/count/in/startswith/endswith  O(n * k) peor caso, típico O(n) | O(1)
    # isdigit/isalpha/isalnum/isspace/isupper/islower  O(n) | O(1)
    # zfill/center/ljust/rjust/expandtabs   O(n)      | O(n)
    # format / f-string                     O(longitud del resultado) | O(longitud del resultado)
    # encode(...)                           O(n)      | O(n)
    # s + t                                 O(n + k)  | O(n + k)
    # s * m                                 O(n * m)  | O(n * m)
    # s[::-1] / reversed                    O(n)      | O(n)
    # ==, <, >                              O(min(n, k)) | O(1)
    s = "  Hola Mundo  "
    t = "hola mundo"
    p("capitalize() 'hola mundo'", t.capitalize())  # -> 'Hola mundo'
    p("casefold() 'Straße'", "Straße".casefold())  # -> 'strasse'
    p("center(14, '*') 'hola'", "hola".center(14, "*"))  # -> '*****hola*****'
    p("count('o') 'hola mundo'", t.count("o"))  # -> 2
    p("encode() 'añ'", "añ".encode("utf-8"))  # -> b'a\xc3\xb1'
    p("endswith('ndo')", t.endswith("ndo"))  # -> True
    p("expandtabs(4) 'a\\tb'", "a\tb".expandtabs(4))  # -> 'a   b'
    p("find('mundo') / find('x')", (t.find("mundo"), t.find("x")))  # -> (5, -1)
    p("format() '{} tiene {}'", "{} tiene {}".format("Ana", 3))  # -> 'Ana tiene 3'
    p("format_map({'n': 'Ana'})", "{n}".format_map({"n": "Ana"}))  # -> 'Ana'
    p("index('m')", t.index("m"))  # -> 5
    p("isalnum() 'abc123'", "abc123".isalnum())  # -> True
    p("isalpha() 'abc'", "abc".isalpha())  # -> True
    p("isascii() 'abc'", "abc".isascii())  # -> True
    p("isdecimal() '123'", "123".isdecimal())  # -> True
    p("isdigit() '²'", "²".isdigit())  # -> True
    p("isidentifier() 'var_1'", "var_1".isidentifier())  # -> True
    p("islower() 'abc'", "abc".islower())  # -> True
    p("isnumeric() '½'", "½".isnumeric())  # -> True
    p("isprintable() 'abc'", "abc".isprintable())  # -> True
    p("isspace() '   '", "   ".isspace())  # -> True
    p("istitle() 'Hola Mundo'", "Hola Mundo".istitle())  # -> True
    p("isupper() 'ABC'", "ABC".isupper())  # -> True
    p("join() '-'.join(['a','b','c'])", "-".join(["a", "b", "c"]))  # -> 'a-b-c'
    p("ljust(6, '.') 'ab'", "ab".ljust(6, "."))  # -> 'ab....'
    p("lower() 'HOLA'", "HOLA".lower())  # -> 'hola'
    p("lstrip()", s.lstrip())  # -> 'Hola Mundo  '
    table = str.maketrans("ao", "01")
    p("maketrans + translate 'hola mundo'", t.translate(table))  # -> 'h1l0 mund1'
    p("partition(' ')", t.partition(" "))  # -> ('hola', ' ', 'mundo')
    p("removeprefix('hola ')", t.removeprefix("hola "))  # -> 'mundo'
    p("removesuffix(' mundo')", t.removesuffix(" mundo"))  # -> 'hola'
    p("replace('o', '0')", t.replace("o", "0"))  # -> 'h0la mund0'
    p("rfind('o')", t.rfind("o"))  # -> 9
    p("rindex('o')", t.rindex("o"))  # -> 9
    p("rjust(6, '.') 'ab'", "ab".rjust(6, "."))  # -> '....ab'
    p("rpartition('o')", t.rpartition("o"))  # -> ('hola mund', 'o', '')
    p("rsplit(' ', 1) 'a b c'", "a b c".rsplit(" ", 1))  # -> ['a b', 'c']
    p("rstrip()", s.rstrip())  # -> '  Hola Mundo'
    p("split() 'a b  c'", "a b  c".split())  # -> ['a', 'b', 'c']
    p("splitlines() 'a\\nb'", "a\nb".splitlines())  # -> ['a', 'b']
    p("startswith('hol')", t.startswith("hol"))  # -> True
    p("strip()", s.strip())  # -> 'Hola Mundo'
    p("swapcase() 'Hola'", "Hola".swapcase())  # -> 'hOLA'
    p("title() 'hola mundo'", t.title())  # -> 'Hola Mundo'
    p("upper() 'hola'", "hola".upper())  # -> 'HOLA'
    p("zfill(5) '42'", "42".zfill(5))  # -> '00042'


def demo_bytes():
    title("bytes")
    # Complejidad (n = len(b)). bytes es inmutable; igual que str, los métodos devuelven un bytes nuevo.
    # len(b) / b[i]                       O(1)     | O(1)
    # b[i:j], b + c, b * m                O(resultado) | O(resultado)
    # decode(...)                         O(n)     | O(n)
    # hex() / fromhex()                   O(n)     | O(n)
    # find/index/count/in/startswith/endswith  O(n * k) peor caso, típico O(n) | O(1)
    # split/join/replace/strip/upper/lower     O(n) | O(n)
    b = b"hola mundo"
    p("decode()", b.decode("utf-8"))  # -> 'hola mundo'
    p("hex()", b"\x01\xff".hex())  # -> '01ff'
    p("fromhex('01ff')", bytes.fromhex("01ff"))  # -> b'\x01\xff'
    p("capitalize()", b.capitalize())  # -> b'Hola mundo'
    p("center(14, b'*') b'hola'", b"hola".center(14, b"*"))  # -> b'*****hola*****'
    p("count(b'o')", b.count(b"o"))  # -> 2
    p("endswith(b'ndo')", b.endswith(b"ndo"))  # -> True
    p("expandtabs(4) b'a\\tb'", b"a\tb".expandtabs(4))  # -> b'a   b'
    p("find(b'mundo')", b.find(b"mundo"))  # -> 5
    p("index(b'm')", b.index(b"m"))  # -> 5
    p("isalnum() b'abc1'", b"abc1".isalnum())  # -> True
    p("isalpha() b'abc'", b"abc".isalpha())  # -> True
    p("isascii() b'abc'", b"abc".isascii())  # -> True
    p("isdigit() b'123'", b"123".isdigit())  # -> True
    p("islower() b'abc'", b"abc".islower())  # -> True
    p("isspace() b' '", b" ".isspace())  # -> True
    p("istitle() b'Hola Mundo'", b"Hola Mundo".istitle())  # -> True
    p("isupper() b'ABC'", b"ABC".isupper())  # -> True
    p("join() b'-'.join([b'a', b'b'])", b"-".join([b"a", b"b"]))  # -> b'a-b'
    p("ljust(6, b'.') b'ab'", b"ab".ljust(6, b"."))  # -> b'ab....'
    p("lower() b'HOLA'", b"HOLA".lower())  # -> b'hola'
    p("lstrip() b'  a'", b"  a".lstrip())  # -> b'a'
    p("maketrans + translate", b.translate(bytes.maketrans(b"o", b"0")))  # -> b'h0la mund0'
    p("partition(b' ')", b.partition(b" "))  # -> (b'hola', b' ', b'mundo')
    p("removeprefix(b'hola ')", b.removeprefix(b"hola "))  # -> b'mundo'
    p("removesuffix(b' mundo')", b.removesuffix(b" mundo"))  # -> b'hola'
    p("replace(b'o', b'0')", b.replace(b"o", b"0"))  # -> b'h0la mund0'
    p("rfind(b'o')", b.rfind(b"o"))  # -> 9
    p("rindex(b'o')", b.rindex(b"o"))  # -> 9
    p("rjust(6, b'.') b'ab'", b"ab".rjust(6, b"."))  # -> b'....ab'
    p("rpartition(b'o')", b.rpartition(b"o"))  # -> (b'hola mund', b'o', b'')
    p("rsplit(b' ', 1)", b"a b c".rsplit(b" ", 1))  # -> [b'a b', b'c']
    p("rstrip() b'a  '", b"a  ".rstrip())  # -> b'a'
    p("split()", b"a b  c".split())  # -> [b'a', b'b', b'c']
    p("splitlines() b'a\\nb'", b"a\nb".splitlines())  # -> [b'a', b'b']
    p("startswith(b'hol')", b.startswith(b"hol"))  # -> True
    p("strip() b'  a  '", b"  a  ".strip())  # -> b'a'
    p("swapcase() b'Hola'", b"Hola".swapcase())  # -> b'hOLA'
    p("title()", b.title())  # -> b'Hola Mundo'
    p("upper()", b"hola".upper())  # -> b'HOLA'
    p("zfill(5) b'42'", b"42".zfill(5))  # -> b'00042'


def demo_bytearray():
    title("bytearray (mutable; además de los métodos de bytes)")
    # Complejidad (n = len(ba)): lectura y búsqueda igual que bytes.
    # ba[i] = x                O(1)       | O(1)
    # append(x)                O(1) amortizado | O(1)
    # extend(it)               O(k)       | O(1)
    # pop()                    O(1)       | O(1)
    # pop(i) / insert(i, x) / remove(x)   O(n) | O(1)
    # reverse() / clear()      O(n)       | O(1)
    # copy() / bytes(ba)       O(n)       | O(n)
    a = bytearray(b"ab"); a.append(99); p("append(99)", a)  # -> bytearray(b'abc')
    a = bytearray(b"ab"); a.extend(b"cd"); p("extend(b'cd')", a)  # -> bytearray(b'abcd')
    a = bytearray(b"ac"); a.insert(1, ord("b")); p("insert(1, ord('b'))", a)  # -> bytearray(b'abc')
    a = bytearray(b"abc"); p("pop()", a.pop()); p("  después", a)  # -> 99 ; bytearray(b'ab')
    a = bytearray(b"abca"); a.remove(ord("a")); p("remove(ord('a'))", a)  # -> bytearray(b'bca')
    a = bytearray(b"abc"); a.reverse(); p("reverse()", a)  # -> bytearray(b'cba')
    a = bytearray(b"abc"); c = a.copy(); c.append(100); p("copy() (original)", a)  # -> bytearray(b'abc')
    a = bytearray(b"abc"); a.clear(); p("clear()", a)  # -> bytearray(b'')
    a = bytearray(b"abc"); a[0] = ord("z"); p("asignar por índice a[0] = ord('z')", a)  # -> bytearray(b'zbc')
    a = bytearray(b"abc")
    if hasattr(a, "resize"):
        a.resize(5); p("resize(5) (Python 3.14+)", a)  # -> bytearray(b'abc\x00\x00')
    if hasattr(a, "take_bytes"):
        a = bytearray(b"abcd"); p("take_bytes(2) (Python 3.14+)", a.take_bytes(2)); p("  después", a)  # -> b'ab' ; bytearray(b'cd')
    p("decode() / hex() / split() / upper() ...", bytearray(b"hola").upper())  # -> bytearray(b'HOLA')


# ------------------------------------------------------------- collections
def demo_counter():
    title("Counter")
    # Complejidad (n = elementos a contar, m = claves distintas). Formato: tiempo | espacio extra
    # Counter(iterable)        O(n)        | O(m)
    # c[x] (0 si no existe)    O(1)        | O(1)
    # update(it) / subtract    O(k)        | O(1)
    # most_common()            O(m log m)  | O(m)
    # most_common(k)           O(m log k)  | O(k)   (usa heapq.nlargest)
    # elements()               O(total de conteos) | O(1) (generador)
    # total()                  O(m)        | O(1)
    # c + d, c - d, c & d, c | d   O(m + m') | O(m + m')
    c = Counter("abracadabra")
    p("Counter('abracadabra')", dict(c))  # -> {'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1}
    p("most_common(2)", c.most_common(2))  # -> [('a', 5), ('b', 2)]
    p("elements() (ordenados)", sorted(Counter(a=2, b=1).elements()))  # -> ['a', 'a', 'b']
    d = Counter(a=3, b=1); d.subtract(Counter(a=1, b=2)); p("subtract(...)", dict(d))  # -> {'a': 2, 'b': -1}
    d = Counter(a=1); d.update("aab"); p("update('aab')", dict(d))  # -> {'a': 3, 'b': 1}
    p("total()", c.total())  # -> 11
    p("get('z', 0) / c['z'] (no existe)", (c.get("z", 0), c["z"]))  # -> (0, 0)
    p("keys() / values() / items()", (list(Counter(a=1).keys()), list(Counter(a=1).values()), list(Counter(a=1).items())))  # -> (['a'], [1], [('a', 1)])
    d = Counter(a=1, b=2); p("pop('a')", d.pop("a")); p("popitem()", d.popitem())  # -> 1 ; ('b', 2)
    d = Counter(a=1); p("setdefault('z', 5)", d.setdefault("z", 5))  # -> 5
    p("fromkeys: Counter.fromkeys no está soportado", "usa Counter(iterable)")  # -> 'usa Counter(iterable)'
    e = c.copy(); e["a"] = 0; p("copy() y modificar la copia (original a)", c["a"])  # -> 5
    d = Counter(a=1); d.clear(); p("clear()", dict(d))  # -> {}
    p("suma de Counters", dict(Counter(a=1) + Counter(a=2, b=1)))  # -> {'a': 3, 'b': 1}


def demo_defaultdict():
    title("defaultdict")
    # Igual que dict: acceso/inserción/borrado O(1) promedio | O(1) espacio extra.
    # d[k] con clave inexistente llama a default_factory y la inserta: O(1) + costo del factory.
    # Espacio total: O(n). copy() O(n).
    d = defaultdict(list)
    d["x"].append(1); d["x"].append(2); d["y"].append(3)
    p("defaultdict(list) agrupando", dict(d))  # -> {'x': [1, 2], 'y': [3]}
    p("default_factory", d.default_factory)  # -> <class 'list'>
    n = defaultdict(int)
    for ch in "hola": n[ch] += 1
    p("defaultdict(int) contando", dict(n))  # -> {'h': 1, 'o': 1, 'l': 1, 'a': 1}
    p("get('z') (no crea la clave)", d.get("z"))  # -> None
    p("d['z'] crea la clave con el default", d["z"])  # -> []
    p("keys() / values() / items()", (list(d.keys()), list(d.values()), list(d.items())))  # -> (['x', 'y', 'z'], [[1, 2], [3], []], [('x', [1, 2]), ('y', [3]), ('z', [])])
    e = defaultdict(int, a=1); e.update({"b": 2}); p("update", dict(e))  # -> {'a': 1, 'b': 2}
    e = defaultdict(int, a=1); p("pop('a')", e.pop("a")); e["k"] = 1; p("popitem()", e.popitem())  # -> 1 ; ('k', 1)
    e = defaultdict(int); p("setdefault('a', 9)", e.setdefault("a", 9))  # -> 9
    p("fromkeys(['a'], 0)", dict(defaultdict.fromkeys(["a"], 0)))  # -> {'a': 0}
    e = defaultdict(int, a=1); c = e.copy(); c["a"] = 5; p("copy() (original)", dict(e))  # -> {'a': 1}
    e.clear(); p("clear()", dict(e))  # -> {}


def demo_ordereddict():
    title("OrderedDict")
    # Complejidad (n = len). Formato: tiempo | espacio extra
    # get/set/in/pop(k)/del     O(1)  | O(1)
    # move_to_end(k, last)      O(1)  | O(1)   (lista doblemente enlazada)
    # popitem(last=True/False)  O(1)  | O(1)
    # iterar / keys / items     O(n)  | O(1)
    # copy()                    O(n)  | O(n)
    # Espacio total: O(n), algo más que dict por los enlaces de orden.
    # == entre OrderedDict: O(n) y sensible al orden.
    od = OrderedDict(a=1, b=2, c=3)
    od.move_to_end("a"); p("move_to_end('a')", list(od))  # -> ['b', 'c', 'a']
    od.move_to_end("a", last=False); p("move_to_end('a', last=False)", list(od))  # -> ['a', 'b', 'c']
    p("popitem() (último)", od.popitem())  # -> ('c', 3)
    p("popitem(last=False) (primero)", od.popitem(last=False))  # -> ('a', 1)
    p("get / keys / values / items", (od.get("b"), list(od.keys()), list(od.values()), list(od.items())))  # -> (2, ['b'], [2], [('b', 2)])
    od.update(z=26); p("update(z=26)", list(od))  # -> ['b', 'z']
    p("setdefault('q', 0)", od.setdefault("q", 0))  # -> 0
    p("pop('q')", od.pop("q"))  # -> 0
    p("fromkeys(['x','y'], 0)", list(OrderedDict.fromkeys(["x", "y"], 0)))  # -> ['x', 'y']
    c = od.copy(); c["new"] = 1; p("copy() (original)", list(od))  # -> ['b', 'z']
    p("igualdad considera el orden", OrderedDict(a=1, b=2) == OrderedDict(b=2, a=1))  # -> False
    od.clear(); p("clear()", list(od))  # -> []


def demo_deque():
    title("deque")
    # Complejidad (n = len(deque)). Formato: tiempo | espacio extra
    # append / appendleft         O(1) | O(1)
    # pop / popleft               O(1) | O(1)
    # extend / extendleft(it)     O(k) | O(1)
    # d[0] / d[-1]                O(1) | O(1)
    # d[i] en el medio            O(n) | O(1)   (bloques enlazados)
    # insert(i, x) / remove(x) / del d[i]   O(n) | O(1)
    # index(x) / count(x) / x in d          O(n) | O(1)
    # rotate(k)                   O(min(k, n)) | O(1)
    # reverse()                   O(n) | O(1)
    # copy() / clear()            O(n) | O(n) / O(1)
    # Con maxlen, append descarta del otro extremo: sigue siendo O(1).
    d = deque([1, 2, 3])
    d.append(4); p("append(4)", list(d))  # -> [1, 2, 3, 4]
    d.appendleft(0); p("appendleft(0)", list(d))  # -> [0, 1, 2, 3, 4]
    p("pop()", d.pop())  # -> 4
    p("popleft()", d.popleft())  # -> 0
    d.extend([7, 8]); p("extend([7,8])", list(d))  # -> [1, 2, 3, 7, 8]
    d.extendleft([9, 10]); p("extendleft([9,10]) (invierte el orden)", list(d))  # -> [10, 9, 1, 2, 3, 7, 8]
    d = deque([1, 2, 3, 4, 5]); d.rotate(2); p("rotate(2)", list(d))  # -> [4, 5, 1, 2, 3]
    d.rotate(-2); p("rotate(-2)", list(d))  # -> [1, 2, 3, 4, 5]
    d = deque([1, 2, 3]); d.insert(1, 99); p("insert(1, 99)", list(d))  # -> [1, 99, 2, 3]
    d.remove(99); p("remove(99)", list(d))  # -> [1, 2, 3]
    d.reverse(); p("reverse()", list(d))  # -> [3, 2, 1]
    p("count(1) / index(3)", (d.count(1), d.index(3)))  # -> (1, 0)
    c = d.copy(); c.append(0); p("copy() (original)", list(d))  # -> [3, 2, 1]
    m = deque(maxlen=2)
    for i in range(4): m.append(i)
    p("maxlen=2 tras append 0..3", (list(m), m.maxlen))  # -> ([2, 3], 2)
    d.clear(); p("clear()", list(d))  # -> []


def demo_namedtuple():
    title("namedtuple")
    # Complejidad (n = número de campos, normalmente pequeño y fijo):
    # crear Punto(...)                        O(n) | O(n)
    # acceso p.x / p[i]                       O(1) | O(1)
    # _replace(**kw), _asdict()               O(n) | O(n)
    # _make(iterable)                         O(n) | O(n)
    # _fields                                 O(1) | O(1)
    # Mismo costo que una tupla; ocupa menos memoria que un dict equivalente.
    P = namedtuple("P", ["x", "y"], defaults=[0])
    pt = P(1, 2)
    p("campos pt.x, pt.y", (pt.x, pt.y))  # -> (1, 2)
    p("_fields", P._fields)  # -> ('x', 'y')
    p("_field_defaults", P._field_defaults)  # -> {'y': 0}
    p("_asdict()", pt._asdict())  # -> {'x': 1, 'y': 2}
    p("_replace(x=10)", pt._replace(x=10))  # -> P(x=10, y=2)
    p("_make([5, 6])", P._make([5, 6]))  # -> P(x=5, y=6)
    p("count(1) / index(2)", (pt.count(1), pt.index(2)))  # -> (1, 1)
    p("desempaquetado", tuple(pt))  # -> (1, 2)


def demo_chainmap():
    title("ChainMap")
    # Complejidad (m = número de mapas encadenados, n = total de claves):
    # ChainMap(a, b, ...)        O(m) | O(m)   (no copia los dicts, solo los referencia)
    # cm[k] / k in cm            O(m) | O(1)   (busca mapa por mapa)
    # cm[k] = v / del cm[k]      O(1) | O(1)   (solo afecta al primer mapa)
    # new_child()                O(1) | O(1)
    # parents                    O(m) | O(m)
    # maps                       O(1) | O(1)
    # len(cm) / iterar / keys    O(n) | O(n)   (une las claves de todos los mapas)
    base, local = {"a": 1, "b": 2}, {"b": 20}
    cm = ChainMap(local, base)
    p("cm['b'] (gana el primero)", cm["b"])  # -> 20
    p("cm['a']", cm["a"])  # -> 1
    p("maps", cm.maps)  # -> [{'b': 20}, {'a': 1, 'b': 2}]
    child = cm.new_child({"c": 3}); p("new_child({'c':3}).maps", child.maps)  # -> [{'c': 3}, {'b': 20}, {'a': 1, 'b': 2}]
    p("parents.maps", child.parents.maps)  # -> [{'b': 20}, {'a': 1, 'b': 2}]
    p("get('z', 0)", cm.get("z", 0))  # -> 0
    p("keys / values / items", (sorted(cm.keys()), sorted(cm.values()), sorted(cm.items())))  # -> (['a', 'b'], [1, 20], [('a', 1), ('b', 20)])
    cm["n"] = 1; p("escribir afecta solo al primer mapa", local)  # -> {'b': 20, 'n': 1}
    cm.update(k=5); p("update(k=5)", local)  # -> {'b': 20, 'n': 1, 'k': 5}
    p("setdefault('s', 7)", cm.setdefault("s", 7))  # -> 7
    p("pop('n')", cm.pop("n"))  # -> 1
    p("popitem()", cm.popitem())  # -> ('s', 7)
    c = cm.copy(); p("copy() (copia solo el primer mapa)", type(c).__name__)  # -> 'ChainMap'
    cm.clear(); p("clear() (solo vacía el primer mapa)", (local, cm["a"]))  # -> ({}, 1)
    p("fromkeys(['a'], 0)", dict(ChainMap.fromkeys(["a"], 0)))  # -> {'a': 0}


def demo_userdict():
    title("UserDict")
    # Igual que dict, pero cada operación pasa por métodos Python (__getitem__, etc.):
    # mismas complejidades asintóticas (get/set/del O(1), copy O(n), iterar O(n)), con constantes mayores.
    # Espacio: O(n) por el dict interno `data`.

    class UpperKeys(UserDict):
        def __setitem__(self, key, value):
            super().__setitem__(key.upper(), value)

    d = UpperKeys()
    d["a"] = 1
    p("subclase que guarda claves en mayúscula", dict(d))  # -> {'A': 1}
    p("data (dict interno)", d.data)  # -> {'A': 1}
    p("get / keys / values / items", (d.get("A"), list(d.keys()), list(d.values()), list(d.items())))  # -> (1, ['A'], [1], [('A', 1)])
    d.update({"b": 2}); p("update({'b': 2})", dict(d))  # -> {'A': 1, 'B': 2}
    p("setdefault('c', 3)", d.setdefault("c", 3))  # -> 3
    p("pop('C')", d.pop("C"))  # -> 3
    p("popitem()", d.popitem())  # -> ('B', 2)
    p("copy()", dict(d.copy()))  # -> {'A': 1}
    p("fromkeys(['X'], 0)", dict(UserDict.fromkeys(["X"], 0)))  # -> {'X': 0}
    d.clear(); p("clear()", dict(d))  # -> {}


def demo_userlist():
    title("UserList")
    # Igual que list (append O(1) amortizado, insert/pop(i)/remove O(n), index/count/in O(n),
    # sort O(n log n), copy O(n)), con constantes mayores por envolver una list en `data`.
    # Espacio: O(n).

    class UniqueList(UserList):
        def append(self, item):
            if item not in self.data:
                super().append(item)

    u = UniqueList([1, 2])
    u.append(2); u.append(3)
    p("subclase que evita duplicados al append", u.data)  # -> [1, 2, 3]
    u.extend([4]); p("extend([4])", u.data)  # -> [1, 2, 3, 4]
    u.insert(0, 0); p("insert(0, 0)", u.data)  # -> [0, 1, 2, 3, 4]
    p("pop()", u.pop())  # -> 4
    u.remove(0); p("remove(0)", u.data)  # -> [1, 2, 3]
    u.reverse(); p("reverse()", u.data)  # -> [3, 2, 1]
    u.sort(); p("sort()", u.data)  # -> [1, 2, 3]
    p("count(1) / index(2)", (u.count(1), u.index(2)))  # -> (1, 1)
    p("copy()", u.copy().data)  # -> [1, 2, 3]
    u.clear(); p("clear()", u.data)  # -> []


def demo_userstring():
    title("UserString")
    # Igual que str: los métodos son O(n) tiempo | O(n) espacio y devuelven un nuevo UserString
    # (salvo format, que devuelve str). len O(1). Constantes mayores por envolver un str en `data`.

    class Shout(UserString):
        def shout(self):
            return self.data.upper() + "!"

    s = Shout("hola mundo")
    p("método propio shout()", s.shout())  # -> 'HOLA MUNDO!'
    p("data (str interno)", s.data)  # -> 'hola mundo'
    p("upper() / title() / capitalize()", (s.upper().data, s.title().data, s.capitalize().data))  # -> ('HOLA MUNDO', 'Hola Mundo', 'Hola mundo')
    p("split()", s.split())  # -> ['hola', 'mundo']
    p("replace('o', '0')", s.replace("o", "0").data)  # -> 'h0la mund0'
    p("find('mundo') / count('o')", (s.find("mundo"), s.count("o")))  # -> (5, 2)
    p("startswith / endswith", (s.startswith("hola"), s.endswith("x")))  # -> (True, False)
    p("strip / lstrip / rstrip", (Shout("  a ").strip().data, Shout("  a ").lstrip().data, Shout("  a ").rstrip().data))  # -> ('a', 'a ', '  a')
    p("join / format / encode", ("-".join(["a", "b"]), Shout("{}").format(1), s.encode()))  # -> ('a-b', '1', b'hola mundo')
    p("isalpha / isdigit / islower ...", (Shout("abc").isalpha(), Shout("12").isdigit(), s.islower()))  # -> (True, True, True)
    p("los demás métodos de str se comportan igual", "ver demo_str()")  # -> 'ver demo_str()'


# ---------------------------------------------------------------- itertools
def demo_itertools():
    title("itertools (devuelven iteradores: se usa list(...) para verlos)")
    # Complejidad (n = elementos de entrada, k = tamaño de cada grupo). Los iteradores son perezosos:
    # crearlos es O(1); el costo se paga al consumirlos. Formato: tiempo total | espacio extra
    # count/cycle/repeat            O(1) por elemento | O(1) (cycle guarda una copia: O(n))
    # accumulate/chain/compress/dropwhile/takewhile/filterfalse/starmap/pairwise  O(n) | O(1)
    # islice(it, a, b)              O(b) | O(1)
    # zip_longest                   O(n) | O(1)
    # groupby                       O(n) | O(1) (requiere datos ya ordenados por la clave)
    # batched(it, k)                O(n) | O(k)
    # tee(it, m)                    O(n) | O(n) (guarda lo consumido por un iterador y no por otro)
    # product(a, b)                 O(|a| * |b|) | O(|a| + |b|) (guarda los iterables)
    # permutations(n, k)            O(n! / (n-k)!) | O(n)
    # combinations(n, k)            O(C(n, k)) | O(n)
    # combinations_with_replacement O(C(n + k - 1, k)) | O(n)
    # list(...) de cualquiera       añade O(resultado) de espacio

    # Infinitos: siempre se limitan con islice
    p("islice(count(10, 2), 4)", list(islice(count(10, 2), 4)))  # -> [10, 12, 14, 16]
    p("islice(cycle('AB'), 5)", list(islice(cycle("AB"), 5)))  # -> ['A', 'B', 'A', 'B', 'A']
    p("repeat(7, 3)", list(repeat(7, 3)))  # -> [7, 7, 7]

    # Combinatoria
    p("product('AB', [1, 2])", list(product("AB", [1, 2])))  # -> [('A', 1), ('A', 2), ('B', 1), ('B', 2)]
    p("product([0, 1], repeat=2)", list(product([0, 1], repeat=2)))  # -> [(0, 0), (0, 1), (1, 0), (1, 1)]
    p("permutations('ABC', 2)", list(permutations("ABC", 2)))  # -> [('A', 'B'), ('A', 'C'), ('B', 'A'), ('B', 'C'), ('C', 'A'), ('C', 'B')]
    p("combinations('ABC', 2)", list(combinations("ABC", 2)))  # -> [('A', 'B'), ('A', 'C'), ('B', 'C')]
    p("combinations_with_replacement('AB', 2)", list(combinations_with_replacement("AB", 2)))  # -> [('A', 'A'), ('A', 'B'), ('B', 'B')]

    # Cortar y filtrar
    p("islice(range(10), 2, 8, 2)", list(islice(range(10), 2, 8, 2)))  # -> [2, 4, 6]
    p("takewhile(x < 3, [1, 2, 5, 1])", list(takewhile(lambda x: x < 3, [1, 2, 5, 1])))  # -> [1, 2]
    p("dropwhile(x < 3, [1, 2, 5, 1])", list(dropwhile(lambda x: x < 3, [1, 2, 5, 1])))  # -> [5, 1]
    p("filterfalse(x % 2, range(6)) (los pares)", list(filterfalse(lambda x: x % 2, range(6))))  # -> [0, 2, 4]
    p("compress('ABC', [1, 0, 1])", list(compress("ABC", [1, 0, 1])))  # -> ['A', 'C']

    # Combinar y transformar
    p("chain([1], [2, 3])", list(chain([1], [2, 3])))  # -> [1, 2, 3]
    p("chain.from_iterable([[1], [2, 3]]) (aplanar)", list(chain.from_iterable([[1], [2, 3]])))  # -> [1, 2, 3]
    p("zip_longest('AB', 'x', fillvalue='-')", list(zip_longest("AB", "x", fillvalue="-")))  # -> [('A', 'x'), ('B', '-')]
    p("accumulate([1, 2, 3]) (suma acumulada)", list(accumulate([1, 2, 3])))  # -> [1, 3, 6]
    p("accumulate([1, 2, 3], producto)", list(accumulate([1, 2, 3], lambda a, b: a * b)))  # -> [1, 2, 6]
    p("accumulate([3, 1, 4, 1, 5], max)", list(accumulate([3, 1, 4, 1, 5], max)))  # -> [3, 3, 4, 4, 5]
    p("starmap(pow, [(2, 3), (3, 2)])", list(starmap(pow, [(2, 3), (3, 2)])))  # -> [8, 9]
    p("pairwise('ABC')", list(pairwise("ABC")))  # -> [('A', 'B'), ('B', 'C')]
    p("batched('ABCDE', 2)", list(batched("ABCDE", 2)))  # -> [('A', 'B'), ('C', 'D'), ('E',)]

    # Agrupar y duplicar
    p("groupby('AABBBA') (solo consecutivos)", [(k, list(g)) for k, g in groupby("AABBBA")])  # -> [('A', ['A', 'A']), ('B', ['B', 'B', 'B']), ('A', ['A'])]
    p("groupby con datos ordenados antes", [(k, len(list(g))) for k, g in groupby(sorted("AABBBA"))])  # -> [('A', 3), ('B', 3)]
    t1, t2 = tee([1, 2, 3])
    p("tee([1, 2, 3]) (dos iteradores independientes)", (list(t1), list(t2)))  # -> ([1, 2, 3], [1, 2, 3])

    # Casos de uso con los ejercicios
    words = sorted(["eat", "tea", "tan", "nat"], key=sorted)
    p("anagramas con groupby", [list(g) for _, g in groupby(words, key=sorted)])  # -> [['eat', 'tea'], ['tan', 'nat']]
    p("two_sum por fuerza bruta con combinations", [c for c in combinations([2, 7, 11, 15], 2) if sum(c) == 9])  # -> [(2, 7)]
    p("diferencias entre consecutivos con pairwise", [b - a for a, b in pairwise([1, 4, 9])])  # -> [3, 5]
    p("merge_intervals: ¿se solapan? con pairwise", [a[1] >= b[0] for a, b in pairwise([[1, 3], [2, 6], [8, 10]])])  # -> [True, False]
    p("aplanar una matriz con chain.from_iterable", list(chain.from_iterable([[1, 2], [3, 4]])))  # -> [1, 2, 3, 4]
    p("máximo acumulado (running max)", list(accumulate([2, 1, 5, 3], max)))  # -> [2, 2, 5, 5]
    p("agrupar en lotes de 3 con batched", [list(b) for b in batched(range(7), 3)])  # -> [[0, 1, 2], [3, 4, 5], [6]]


# --------------------------------------------------------- ASCII y UTF-8
def demo_encoding():
    title("ASCII y UTF-8")
    # Complejidad (n = caracteres, b = bytes): ord/chr O(1) | O(1); encode/decode O(n) | O(b);
    # len(str) O(1) (cuenta caracteres), len(bytes) O(1); unicodedata.normalize O(n) | O(n);
    # cifrado César y conteo de letras: O(n) | O(n) y O(1)/O(alfabeto) respectivamente.

    # Códigos de carácter
    p("ord('A') / chr(65)", (ord("A"), chr(65)))  # -> (65, 'A')
    p("ord('ñ'), ord('€'), ord('😀') (code points)", (ord("ñ"), ord("€"), ord("😀")))  # -> (241, 8364, 128512)
    p("'A'.isascii() / 'ñ'.isascii()", ("A".isascii(), "ñ".isascii()))  # -> (True, False)
    p("ASCII usa 0-127: ord('~'), ord(' ')", (ord("~"), ord(" ")))  # -> (126, 32)

    # str -> bytes (encode)
    p("'hola'.encode('ascii')", "hola".encode("ascii"))  # -> b'hola'
    p("ASCII es subconjunto de UTF-8", "hola".encode("ascii") == "hola".encode("utf-8"))  # -> True
    p("'ñ'.encode('utf-8') (2 bytes)", "ñ".encode("utf-8"))  # -> b'\xc3\xb1'
    p("'€'.encode('utf-8') (3 bytes)", "€".encode("utf-8"))  # -> b'\xe2\x82\xac'
    p("'😀'.encode('utf-8') (4 bytes)", "😀".encode("utf-8"))  # -> b'\xf0\x9f\x98\x80'
    p("bytes por carácter en 'añ€😀'", [len(c.encode("utf-8")) for c in "añ€😀"])  # -> [1, 2, 3, 4]
    p("len(texto) vs len(bytes) de 'añ€😀'", (len("añ€😀"), len("añ€😀".encode("utf-8"))))  # -> (4, 10)
    p("list('añ'.encode('utf-8')) (valores de los bytes)", list("añ".encode("utf-8")))  # -> [97, 195, 177]
    p("'ñ'.encode().hex()", "ñ".encode().hex())  # -> 'c3b1'

    # Otras codificaciones
    p("'ñ'.encode('latin-1') (1 byte)", "ñ".encode("latin-1"))  # -> b'\xf1'
    p("'ñ'.encode('utf-16-le')", "ñ".encode("utf-16-le"))  # -> b'\xf1\x00'

    # Errores de codificación
    try:
        "ñ".encode("ascii")
    except UnicodeEncodeError as e:
        p("'ñ'.encode('ascii') lanza", type(e).__name__)  # -> 'UnicodeEncodeError'
    p("errors='ignore'", "añb".encode("ascii", errors="ignore"))  # -> b'ab'
    p("errors='replace'", "añb".encode("ascii", errors="replace"))  # -> b'a?b'
    p("errors='xmlcharrefreplace'", "añ".encode("ascii", errors="xmlcharrefreplace"))  # -> b'a&#241;'

    # bytes -> str (decode)
    p("b'\\xc3\\xb1'.decode('utf-8')", b"\xc3\xb1".decode("utf-8"))  # -> 'ñ'
    p("decodificar con la codificación equivocada (latin-1)", b"\xc3\xb1".decode("latin-1"))  # -> 'Ã±'
    try:
        b"\xff".decode("utf-8")
    except UnicodeDecodeError as e:
        p("b'\\xff'.decode('utf-8') lanza", type(e).__name__)  # -> 'UnicodeDecodeError'
    p("errors='replace' al decodificar", b"a\xffb".decode("utf-8", errors="replace"))  # -> 'a�b'
    p("errors='ignore' al decodificar", b"a\xffb".decode("utf-8", errors="ignore"))  # -> 'ab'

    # Casos de uso
    p("validar que un texto es solo ASCII", ("hola".isascii(), "canción".isascii()))  # -> (True, False)
    p("alfabeto con chr/ord", [chr(i) for i in range(ord("a"), ord("a") + 5)])  # -> ['a', 'b', 'c', 'd', 'e']
    p("posición de una letra: ord('c') - ord('a')", ord("c") - ord("a"))  # -> 2
    p("letra desde la posición: chr(ord('a') + 2)", chr(ord("a") + 2))  # -> 'c'
    p("minúscula a mayúscula con ord: chr(ord('a') - 32)", chr(ord("a") - 32))  # -> 'A'
    conteo = [0] * 26
    for ch in "hello":
        conteo[ord(ch) - ord("a")] += 1
    p("contar letras con lista de 26 (anagramas)", {chr(97 + i): n for i, n in enumerate(conteo) if n})  # -> {'e': 1, 'h': 1, 'l': 2, 'o': 1}
    p("cifrado César (+3) de 'abc'", "".join(chr((ord(c) - 97 + 3) % 26 + 97) for c in "abc"))  # -> 'def'
    p("string.ascii_lowercase", string.ascii_lowercase)  # -> 'abcdefghijklmnopqrstuvwxyz'
    p("string.digits", string.digits)  # -> '0123456789'
    p("límite de bytes: ¿'añ€😀' cabe en 8 bytes?", len("añ€😀".encode("utf-8")) <= 8)  # -> False
    p("truncar a 5 bytes sin cortar un carácter", "añ€😀".encode("utf-8")[:5].decode("utf-8", errors="ignore"))  # -> 'añ'

    # Normalización: un mismo texto puede tener dos representaciones
    compuesta, descompuesta = "\u00e9", "e\u0301"
    p("'é' compuesta vs 'e' + acento: ¿iguales? y longitudes", (compuesta == descompuesta, len(compuesta), len(descompuesta)))  # -> (False, 1, 2)
    p("normalize('NFC') las vuelve iguales", unicodedata.normalize("NFC", descompuesta) == compuesta)  # -> True
    p("quitar acentos de 'canción'", "".join(c for c in unicodedata.normalize("NFD", "canción") if not unicodedata.combining(c)))  # -> 'cancion'
    p("'ß'.upper() (puede cambiar la longitud)", "ß".upper())  # -> 'SS'


def demo_bool_none():
    title("bool / None")
    # Todas las operaciones sobre bool/None son O(1) tiempo | O(1) espacio,
    # salvo any/all/sum sobre un iterable: O(n) | O(1) (any/all cortan en cuanto saben el resultado).
    p("True + True", True + True)  # -> 2
    p("isinstance(True, int)", isinstance(True, int))  # -> True
    p("bool(0), bool(''), bool([]), bool(None)", [bool(0), bool(''), bool([]), bool(None)])  # -> [False, False, False, False]
    p("bool(-1), bool('0'), bool([0])", [bool(-1), bool('0'), bool([0])])  # -> [True, True, True]
    p("True and 'x'", True and 'x')  # -> 'x'
    p("0 or 'default'", 0 or 'default')  # -> 'default'
    p("not []", not [])  # -> True
    p("True & False, True | False, True ^ True", [True & False, True | False, True ^ True])  # -> [False, True, False]
    p("sum([True, False, True])  (contar Trues)", sum([True, False, True]))  # -> 2
    p("any([0, 0, 1]), all([1, 1, 0])", [any([0, 0, 1]), all([1, 1, 0])])  # -> [True, False]
    p("None is None", None is None)  # -> True
    p("None == 0", None == 0)  # -> False
    p("x = None; x or 5", (lambda x: x or 5)(None))  # -> 5


def demo_int():
    title("int")
    # Complejidad (d = número de dígitos/bits del int; los int son de precisión arbitraria):
    # a + b, a - b, comparaciones, &, |, ^, <<, >>, ~   O(d) | O(d)
    # a * b                                             O(d^1.58) (Karatsuba) | O(d)
    # a // b, a % b, divmod                             O(d^2) | O(d)
    # a ** n / pow(a, n, m)                             O(log n) multiplicaciones | O(d)
    # int(str) / str(int)                               O(d^2) | O(d)
    # bin / hex / oct / bit_length / bit_count          O(d) | O(d)
    # to_bytes / from_bytes                             O(d) | O(d)
    # math.gcd                                          O(d^2) | O(d)
    # math.isqrt                                        O(M(d)) | O(d)
    # math.factorial(n)                                 ~O(n * M(bits)) | O(n log n bits)
    # math.comb / math.perm                             depende de k | O(resultado)
    # Para ints pequeños (< 2^63) todo se comporta como O(1).
    p("7 / 2", 7 / 2)  # -> 3.5
    p("7 // 2, -7 // 2", [7 // 2, -7 // 2])  # -> [3, -4]
    p("7 % 3, -7 % 3", [7 % 3, -7 % 3])  # -> [1, 2]
    p("divmod(17, 5)", divmod(17, 5))  # -> (3, 2)
    p("2 ** 10, 2 ** -1", [2 ** 10, 2 ** -1])  # -> [1024, 0.5]
    p("pow(2, 10, 1000)  (módulo)", pow(2, 10, 1000))  # -> 24
    p("abs(-5)", abs(-5))  # -> 5
    p("2 ** 100  (sin overflow)", 2 ** 100)  # -> 1267650600228229401496703205376
    p("int('42'), int('ff', 16), int('101', 2)", [int('42'), int('ff', 16), int('101', 2)])  # -> [42, 255, 5]
    p("int(3.9), int(-3.9)  (trunca)", [int(3.9), int(-3.9)])  # -> [3, -3]
    p("bin(10), hex(255), oct(8)", [bin(10), hex(255), oct(8)])  # -> ['0b1010', '0xff', '0o10']
    p("5 & 3, 5 | 3, 5 ^ 3", [5 & 3, 5 | 3, 5 ^ 3])  # -> [1, 7, 6]
    p("~5, 1 << 4, 256 >> 2", [~5, 1 << 4, 256 >> 2])  # -> [-6, 16, 64]
    p("(10).bit_length()", (10).bit_length())  # -> 4
    p("(10).bit_count()", (10).bit_count())  # -> 2
    p("(255).to_bytes(2, 'big')", (255).to_bytes(2, 'big'))  # -> b'\x00\xff'
    p("int.from_bytes(b'\\x01\\x00', 'big')", int.from_bytes(b'\x01\x00', 'big'))  # -> 256
    p("math.gcd(12, 18), math.lcm(4, 6)", [math.gcd(12, 18), math.lcm(4, 6)])  # -> [6, 12]
    p("math.isqrt(17), math.factorial(5)", [math.isqrt(17), math.factorial(5)])  # -> [4, 120]
    p("math.comb(5, 2), math.perm(5, 2)", [math.comb(5, 2), math.perm(5, 2)])  # -> [10, 20]
    p("1_000_000", 1_000_000)  # -> 1000000
    p("x % 2 == 0 (par)", 10 % 2 == 0)  # -> True


def demo_float():
    title("float")
    # float es de precisión fija (64 bits): operaciones aritméticas, round, math.* (sqrt, log, floor,
    # ceil, trunc, hypot, isclose, isnan, isinf), as_integer_ratio, hex, is_integer: O(1) | O(1).
    # math.fsum(lista) O(n) | O(n) (suma exacta con parciales); sum(lista) O(n) | O(1).
    # Formateo f'{x:.2f}' O(1) | O(1).
    p("0.1 + 0.2", 0.1 + 0.2)  # -> 0.30000000000000004
    p("0.1 + 0.2 == 0.3", 0.1 + 0.2 == 0.3)  # -> False
    p("math.isclose(0.1 + 0.2, 0.3)", math.isclose(0.1 + 0.2, 0.3))  # -> True
    p("round(2.5), round(3.5)  (banker's)", [round(2.5), round(3.5)])  # -> [2, 4]
    p("round(2.675, 2)", round(2.675, 2))  # -> 2.67
    p("round(1234.567, -2)", round(1234.567, -2))  # -> 1200.0
    p("math.floor(-2.5), math.ceil(-2.5), math.trunc(-2.5)", [math.floor(-2.5), math.ceil(-2.5), math.trunc(-2.5)])  # -> [-3, -2, -2]
    p("float('inf'), float('-inf')", [float('inf'), float('-inf')])  # -> [inf, -inf]
    p("float('nan') == float('nan')", float('nan') == float('nan'))  # -> False
    p("math.isnan(float('nan')), math.isinf(float('inf'))", [math.isnan(float('nan')), math.isinf(float('inf'))])  # -> [True, True]
    p("(0.5).is_integer(), (2.0).is_integer()", [(0.5).is_integer(), (2.0).is_integer()])  # -> [False, True]
    p("(0.75).as_integer_ratio()", (0.75).as_integer_ratio())  # -> (3, 4)
    p("(255.0).hex()", (255.0).hex())  # -> '0x1.fe00000000000p+7'
    p("math.sqrt(16), math.pow(2, 3)", [math.sqrt(16), math.pow(2, 3)])  # -> [4.0, 8.0]
    p("math.log(math.e), math.log10(1000), math.log2(8)", [math.log(math.e), math.log10(1000), math.log2(8)])  # -> [1.0, 3.0, 3.0]
    p("math.fsum([0.1] * 10), sum([0.1] * 10)", [math.fsum([0.1] * 10), sum([0.1] * 10)])  # -> [1.0, 1.0]
    p("math.hypot(3, 4)", math.hypot(3, 4))  # -> 5.0
    p("math.pi", math.pi)  # -> 3.141592653589793
    p("1e3, 1.5e-3", [1e3, 1.5e-3])  # -> [1000.0, 0.0015]
    p("f'{3.14159:.2f}', f'{1234567.891:,.1f}', f'{0.256:.1%}'", [f'{3.14159:.2f}', f'{1234567.891:,.1f}', f'{0.256:.1%}'])  # -> ['3.14', '1,234,567.9', '25.6%']
    p("1e16 + 1 == 1e16", 1e16 + 1 == 1e16)  # -> True
    p("0.1 + 0.2 - 0.3  (error)", 0.1 + 0.2 - 0.3)  # -> 5.551115123125783e-17


def demo_decimal():
    title("Decimal")
    # Complejidad (p = precisión en dígitos, por defecto 28; d = dígitos del operando):
    # +, -, comparaciones            O(d) | O(d)
    # *                              O(d^2) (schoolbook) o mejor con libmpdec | O(d)
    # /, //, %                       O(p^2) | O(p)
    # quantize / normalize / round   O(d) | O(d)
    # sqrt                           O(p^2) | O(p)
    # as_tuple / str / float / int   O(d) | O(d)
    # localcontext / getcontext      O(1) | O(1)
    # Con la precisión por defecto, cada operación es prácticamente O(1) pero con una constante mayor que float.
    p("Decimal('0.1') + Decimal('0.2')", Decimal('0.1') + Decimal('0.2'))  # -> Decimal('0.3')
    p("Decimal('0.1') + Decimal('0.2') == Decimal('0.3')", Decimal('0.1') + Decimal('0.2') == Decimal('0.3'))  # -> True
    p("Decimal(0.1)  (¡desde float!)", Decimal(0.1))  # -> Decimal('0.1000000000000000055511151231257827021181583404541015625')
    p("Decimal('1.10') * 3", Decimal('1.10') * 3)  # -> Decimal('3.30')
    p("Decimal(1) / Decimal(3)", Decimal(1) / Decimal(3))  # -> Decimal('0.3333333333333333333333333333')
    p("Decimal('10') // 3, Decimal('10') % 3", [Decimal('10') // 3, Decimal('10') % 3])  # -> [Decimal('3'), Decimal('1')]
    p("Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_UP)", Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_UP))  # -> Decimal('3')
    p("Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_EVEN)", Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_EVEN))  # -> Decimal('2')
    p("Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_UP)", Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_UP))  # -> Decimal('2.68')
    p("Decimal('2.679').quantize(Decimal('0.01'), ROUND_DOWN)", Decimal('2.679').quantize(Decimal('0.01'), ROUND_DOWN))  # -> Decimal('2.67')
    p("Decimal('2.671').quantize(Decimal('0.01'), ROUND_UP)", Decimal('2.671').quantize(Decimal('0.01'), ROUND_UP))  # -> Decimal('2.68')
    p("Decimal('1.2300').normalize()", Decimal('1.2300').normalize())  # -> Decimal('1.23')
    p("Decimal('-3.7').copy_abs(), abs(Decimal('-3.7'))", [Decimal('-3.7').copy_abs(), abs(Decimal('-3.7'))])  # -> [Decimal('3.7'), Decimal('3.7')]
    p("Decimal('3.14').as_tuple()", Decimal('3.14').as_tuple())  # -> DecimalTuple(sign=0, digits=(3, 1, 4), exponent=-2)
    p("Decimal('3.14').sqrt()", Decimal('3.14').sqrt())  # -> Decimal('1.772004514666935040199112510')
    p("Decimal('100') * Decimal('0.029') + Decimal('0.30')", Decimal('100') * Decimal('0.029') + Decimal('0.30'))  # -> Decimal('3.200')
    p("Decimal('1.5') < Decimal('1.50'), Decimal('1.5') == Decimal('1.50')", [Decimal('1.5') < Decimal('1.50'), Decimal('1.5') == Decimal('1.50')])  # -> [False, True]
    p("str(Decimal('1.50')), float(Decimal('1.50')), int(Decimal('1.99'))", [str(Decimal('1.50')), float(Decimal('1.50')), int(Decimal('1.99'))])  # -> ['1.50', 1.5, 1]
    p("getcontext().prec", getcontext().prec)  # -> 28
    with localcontext() as ctx:
        ctx.prec = 5
        p("prec=5: Decimal(1) / Decimal(3)", Decimal(1) / Decimal(3))  # -> Decimal('0.33333')
    p("sum(Decimal('0.1') for _ in range(10))", sum(Decimal('0.1') for _ in range(10)))  # -> Decimal('1.0')
    p("Decimal('1.5') + 1  (con int OK)", Decimal('1.5') + 1)  # -> Decimal('2.5')
    try:
        Decimal('1.5') + 0.5
    except TypeError as e:
        p("Decimal('1.5') + 0.5  (con float falla)", type(e).__name__)  # -> 'TypeError'


def demo_fraction_complex():
    title("Fraction / complex")
    # complex: +, -, *, /, abs, conjugate, real, imag      O(1) | O(1)
    # Fraction (d = dígitos del numerador y denominador; cada operación normaliza con gcd):
    # +, -, *, /, comparaciones                            O(d^2) | O(d)
    # limit_denominator(n)                                 O(log n) iteraciones | O(d)
    # numerator / denominator / float(Fraction)            O(1) / O(d)
    p("Fraction(1, 3) + Fraction(1, 6)", Fraction(1, 3) + Fraction(1, 6))  # -> Fraction(1, 2)
    p("Fraction('0.75'), Fraction(6, 8)", [Fraction('0.75'), Fraction(6, 8)])  # -> [Fraction(3, 4), Fraction(3, 4)]
    p("Fraction(7, 2).numerator, .denominator", [Fraction(7, 2).numerator, Fraction(7, 2).denominator])  # -> [7, 2]
    p("Fraction(1, 3).limit_denominator(2)", Fraction(1, 3).limit_denominator(2))  # -> Fraction(1, 2)
    p("float(Fraction(1, 4))", float(Fraction(1, 4)))  # -> 0.25
    p("complex(3, 4), abs(3 + 4j)", [complex(3, 4), abs(3 + 4j)])  # -> [(3+4j), 5.0]
    p("(1 + 2j) * (3 - 1j)", (1 + 2j) * (3 - 1j))  # -> (5+5j)
    p("(3 + 4j).real, .imag, .conjugate()", [(3 + 4j).real, (3 + 4j).imag, (3 + 4j).conjugate()])  # -> [3.0, 4.0, (3-4j)]


def demo_numeric_builtins():
    title("funciones numéricas built-in")
    # n = elementos del iterable. Formato: tiempo | espacio extra
    # min(iterable) / max(iterable) / sum(iterable)   O(n) | O(1)
    # min/max(a, b, c) con argumentos sueltos         O(argumentos) | O(1)
    # round, abs, divmod, pow, int(), float(), isinstance, hash de un número   O(1) | O(1)
    # int('...') / float('...') sobre una cadena      O(longitud de la cadena) | O(1)
    # key=len en max/min                              O(n) llamadas a key | O(1)
    p("min(3, 1, 2), max([4, 9, 2])", [min(3, 1, 2), max([4, 9, 2])])  # -> [1, 9]
    p("sum([1, 2, 3], 10)", sum([1, 2, 3], 10))  # -> 16
    p("max(['aa', 'b'], key=len)", max(['aa', 'b'], key=len))  # -> 'aa'
    p("round(7.5), round(-7.5)", [round(7.5), round(-7.5)])  # -> [8, -8]
    p("int('  12 '), float('1e2')", [int('  12 '), float('1e2')])  # -> [12, 100.0]
    p("isinstance(1, (int, float))", isinstance(1, (int, float)))  # -> True
    p("1 == 1.0, mismo tipo?", [1 == 1.0, type(1) is type(1.0)])  # -> [True, False]
    p("hash(1) == hash(1.0)", hash(1) == hash(1.0))  # -> True
    p("type(1 + 1.0), type(True + 1)", [type(1 + 1.0).__name__, type(True + 1).__name__])  # -> ['float', 'int']
    p("1 < 2 < 3", 1 < 2 < 3)  # -> True
    try:
        int('abc')
    except ValueError as e:
        p("int('abc')", type(e).__name__)  # -> 'ValueError'


if __name__ == "__main__":
    demo_bool_none()
    demo_int()
    demo_float()
    demo_decimal()
    demo_fraction_complex()
    demo_numeric_builtins()
    demo_itertools()
    demo_encoding()
    #demo_list()
    #demo_slices()
    #demo_tuple()
    #demo_dict()
    demo_set()
    #demo_sorted()
    #demo_copy()
    #demo_frozenset()
    #demo_range()
    #demo_str()
    #demo_bytes()
    #demo_bytearray()
    #demo_counter()
    #demo_defaultdict()
    #demo_ordereddict()
    #demo_deque()
    #demo_namedtuple()
    #demo_chainmap()
    #demo_userdict()
    #demo_userlist()
    #demo_userstring()
