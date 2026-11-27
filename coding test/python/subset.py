def powerSet(arr):
    result = [[]]
    for value in arr:
        currentLength = len(result)
        for i in range(currentLength):
            result.append(result[i] + [value])
    return result

print(powerSet([1, 2, 3]))
