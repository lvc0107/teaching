"""
Given a string, return the index of the first character that appears exactly once, or -1 if none exists.

first_unique("leetcode")     => 0
first_unique("loveleetcode") => 2
first_unique("aabb")         => -1
2. First unique character
"""

from collections import Counter
def first_unique(s):
    counter = Counter(s)
    for idx, char in enumerate(s):
        if counter[char] == 1:
            return idx
    return -1


print(first_unique("leetcode"))     #=> 0
print(first_unique("loveleetcode")) #=> 2
print(first_unique("aabb"))         #=> -1