# solve Two Sum when the array is sorted.
def two_sum(arr, target):
    left = 0
    right = len(arr)-1
    while left <= right:
        if arr[left]+arr[right] == target:
            return [left, right]
        elif arr[left]+arr[right] > target:
            right -= 1
        else:
            left += 1
    return []


print(two_sum([1, 2, 4, 6, 8, 9, 14], 10))

# Option 2 — HashMap for unsorted array


def two_sum_hash_map(arr, target):
    seen = {}

    for i in range(len(arr)):
        complement = target - arr[i]

        if complement in seen:
            return [seen[complement], i]

        seen[arr[i]] = i

    return []


print(two_sum_hash_map([3, 2, 4], 6))
