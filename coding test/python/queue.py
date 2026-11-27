def queue2(arr, number):
    arr.append(0)  # Increase list size by 1

    for i in range(len(arr) - 2, -1, -1):
        if arr[i] > number:
            arr[i + 1] = arr[i]
        else:
            break

    arr[i + 1] = number

    return arr


print(queue2([1, 4, 6, 7], 2))
