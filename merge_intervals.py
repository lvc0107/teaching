"""

5. Merge intervals
Given a list of [start, end] intervals, merge all the overlapping ones.

merge([[1,3],[2,6],[8,10],[15,18]]) => [[1,6],[8,10],[15,18]]
merge([[1,4],[4,5]])                => [[1,5]]
"""

def merge(list_of_intervals):
    # Tiempo O(n log n): dominado por sorted; el recorrido posterior es O(n).
    # Espacio O(n): la lista result (más lo que use sorted internamente).

    result = []
    for start, end in sorted(list_of_intervals):
        if result and start <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([start, end])

    return result


if __name__ == "__main__":
    print(merge([[1, 3], [2, 6], [8, 10], [15, 18]]))  # => [[1,6],[8,10],[15,18]]
    print(merge([[1, 4], [4, 5]]))  # => [[1,5]]
    print(merge([[1, 10], [2, 3]]))  # => [[1,10]]
    print(merge([]))  # => []
