

"""
1. Two Sum
Given a list of integers nums and a target,
return the indices of the two numbers that add up to target.
Exactly one solution exists, and you can't use the same element twice.
"""

def two_sum(list_of_numms, target):
    dict_of_complements = {}
    for idx, num in enumerate(list_of_numms):
        """
        0 2
        1 7
        2 11
        3 15 
        """
        complement = target - num
        if complement not in dict_of_complements:
            dict_of_complements[num] = idx
        else:
            return [dict_of_complements[complement], idx]
    return []



print(two_sum([2, 7, 11, 15], 9)) #=> [0, 1]
print(two_sum([3, 2, 4], 6))      #=> [1, 2]