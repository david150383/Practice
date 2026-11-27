def fibonacci(n):
    arr = [0, 1]

    for i in range(2, n):
        arr.append(arr[i - 1] + arr[i - 2])

    return arr[:n]


print(fibonacci(10))  # [0,1,1,2,3,5,8,13,21,34]

#Time Complexity: O(n)
#Space Complexity: O(n)
