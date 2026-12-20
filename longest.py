

"""
4. Longest substring without repeating characters
Return the length of the longest substring with no repeated characters.

longest("abcabcbb") => 3   ("abc")
longest("bbbbb")    => 1
longest("pwwkew")   => 3   ("wke")


"""

def longest(word):
    # Tiempo O(n): cada carácter se visita una sola vez (start nunca retrocede).
    # Espacio O(min(n, k)): last_seen guarda a lo sumo k caracteres distintos (k = alfabeto).
    last_seen = {}
    start = 0
    best = 0
    for i, ch in enumerate(word):
        if ch in last_seen and last_seen[ch] >= start:
            start = last_seen[ch] + 1
        last_seen[ch] = i
        current_idx = i - start + 1
        best = max(best, current_idx)
    return best



print(longest("abcabcbb")) #=> 3
print(longest("bbbbb"))    #=> 1
print(longest("pwwkew"))   #=> 3

