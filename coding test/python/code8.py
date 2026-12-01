"""
transpose a 2D array(matrix) in JavaScript. This means converting rows into columns.
input[[1, 2, 3], [4, 5, 6], [7, 8, 9]]
Output[[1, 4, 7], [2, 5, 8], [3, 6, 9]]

input[[1, 2, 3], [4, 5, 6]]
output[[1, 4], [2, 5], [3, 6]]
"""


def getMatrix(arr):
    rows = len(arr)
    cols = len(arr[0])

    result = [[0] * rows for _ in range(cols)]

    for index, a in enumerate(arr):
        for i, b in enumerate(a):
            result[i][index] = b

    return result


print(getMatrix([
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
]))

# [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
