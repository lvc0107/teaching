
"""
3. Group anagrams
Given a list of words, group together the words that are
anagrams of each other (any order of groups).

group_anagrams(["eat","tea","tan","ate","nat","bat"])
=> [["eat","tea","ate"], ["tan","nat"], ["bat"]]

"""



def group_anagrams(words):
    anagrams = {}
    for word in words:
        key = tuple(sorted(word))
        if key not in anagrams:
            anagrams[key] = []
        anagrams[key].append(word)
    return list(anagrams.values())


print(group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"]))
