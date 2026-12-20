"""

6. Top K frequent words
Given a list of words and an integer k,
return the k most frequent words, sorted by frequency (descending).
Ties are broken alphabetically.

top_k(["i","love","code","i","love","python"], 2) => ["i","love"]
"""
from collections import Counter
def top_k(words, k):
    # Tiempo O(n + m log m): Counter es O(n); sorted de las m palabras únicas es O(m log m).
    # (Con heapq.nsmallest sería O(n + m log k), mejor cuando k << m.)
    # Espacio O(m): el Counter y la lista ordenada.
    counts = Counter(words)
    # t es (palabra, frecuencia). sorted ordena de menor a mayor, así que
    # -t[1] (frecuencia negada) deja las más frecuentes primero (descendente).
    # En empates se compara t[0], la palabra, en orden alfabético ascendente.
    # No se usa reverse=True porque invertiría también el desempate.
    result = sorted(counts.items(), key=lambda t: (-t[1], t[0]))
    return [word for word, _ in result][:k]

if __name__ == "__main__":
    print(top_k(["i", "love", "code", "i", "love", "python"], 2))  # => ["i","love"]

    # Desempate alfabético: code y python tienen la misma frecuencia
    print(top_k(["i", "love", "code", "i", "love", "python"], 3))  # => ["i","love","code"]

    # Frecuencias distintas
    print(top_k(["a", "a", "a", "b", "b", "c"], 2))  # => ["a","b"]

    # Todas empatadas: solo cuenta el orden alfabético
    print(top_k(["b", "a", "c"], 2))  # => ["a","b"]

    # k mayor que la cantidad de palabras distintas
    print(top_k(["x", "y", "x"], 5))  # => ["x","y"]

    # Lista vacía o k = 0
    print(top_k([], 3))  # => []
    print(top_k(["a", "b"], 0))  # => []

    # Caso de uso: palabras más comunes de un texto
    text = "the cat and the dog and the bird"
    print(top_k(text.split(), 2))  # => ["the","and"]

    # Caso de uso: productos más vendidos
    sales = ["pen", "book", "pen", "lamp", "book", "pen"]
    print(top_k(sales, 2))  # => ["pen","book"]

    # Mayúsculas y minúsculas son palabras distintas; normalizar antes si hace falta
    print(top_k("Go go GO go".split(), 1))  # => ["go"]
    print(top_k([w.lower() for w in "Go go GO go".split()], 1))  # => ["go"]
