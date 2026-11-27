Absolutely\! Below are all 5 Beginner Binary Search problems with JavaScript solutions in one place, including examples and time/space complexity.

# Binary Search – Complete JavaScript Solutions

## 1. Binary Search – LeetCode 704

Problem: Find the target element in a sorted array. Return its index, or `-1` if it doesn't exist.

javascript

```javascript

function search(nums, target) {
    let low = 0;
    let high = nums.length - 1;

    while (low <= high) {
        let mid = Math.floor((low + high) / 2);

        if (nums[mid] === target) {
            return mid;
        }
        else if (nums[mid] < target) {
            low = mid + 1;
        }
        else {
            high = mid - 1;
        }
    }

    return -1;
}

console.log(search([-1, 0, 3, 5, 9, 12], 9));
// Output: 4
```

- Time: $O(\log n)$
- Space: $O(1)$

## 2. Search Insert Position – LeetCode 35

Problem: Find the target index or the position where it should be inserted.

javascript

```javascript

function searchInsert(nums, target) {
    let low = 0;
    let high = nums.length - 1;

    while (low <= high) {
        let mid = Math.floor((low + high) / 2);

        if (nums[mid] === target) {
            return mid;
        }
        else if (nums[mid] < target) {
            low = mid + 1;
        }
        else {
            high = mid - 1;
        }
    }

    return low;
}

console.log(searchInsert([1, 3, 5, 6], 5));
// Output: 2

console.log(searchInsert([1, 3, 5, 6], 2));
// Output: 1

console.log(searchInsert([1, 3, 5, 6], 7));
// Output: 4
```

- Time: $O(\log n)$
- Space: $O(1)$

Important: Return `low` instead of `-1` when the target isn't found.

## 3. Find First and Last Position – LeetCode 34

Problem: Find the starting and ending positions of a target in a sorted array containing duplicates.

javascript

```javascript

function searchRange(nums, target) {

    function findFirst() {
        let low = 0;
        let high = nums.length - 1;
        let result = -1;

        while (low <= high) {
            let mid = Math.floor((low + high) / 2);

            if (nums[mid] === target) {
                result = mid;
                high = mid - 1;
            }
            else if (nums[mid] < target) {
                low = mid + 1;
            }
            else {
                high = mid - 1;
            }
        }

        return result;
    }

    function findLast() {
        let low = 0;
        let high = nums.length - 1;
        let result = -1;

        while (low <= high) {
            let mid = Math.floor((low + high) / 2);

            if (nums[mid] === target) {
                result = mid;
                low = mid + 1;
            }
            else if (nums[mid] < target) {
                low = mid + 1;
            }
            else {
                high = mid - 1;
            }
        }

        return result;
    }

    return [findFirst(), findLast()];
}

console.log(searchRange([5, 7, 7, 8, 8, 10], 8));
// Output: [3, 4]

console.log(searchRange([5, 7, 7, 8, 8, 10], 6));
// Output: [-1, -1]
```

Important concept:

- First occurrence: When target is found, continue searching left.
- Last occurrence: When target is found, continue searching right.

- Time: $O(\log n)$
- Space: $O(1)$ auxiliary space.

## 4. Sqrt(x) – LeetCode 69

Problem: Find the square root of a number and return its integer part. Do not use `Math.sqrt()`.

javascript

```javascript

function mySqrt(x) {
    let low = 0;
    let high = x;
    let result = 0;

    while (low <= high) {
        let mid = Math.floor((low + high) / 2);

        if (mid * mid === x) {
            return mid;
        }
        else if (mid * mid < x) {
            result = mid;
            low = mid + 1;
        }
        else {
            high = mid - 1;
        }
    }

    return result;
}

console.log(mySqrt(8));
// Output: 2

console.log(mySqrt(16));
// Output: 4

console.log(mySqrt(25));
// Output: 5
```

Important concept:

We are searching for the largest integer whose square is less than or equal to `x`.

- Time: $O(\log x)$
- Space: $O(1)$

## 5. Valid Perfect Square – LeetCode 367

Problem: Determine whether a number is a perfect square without using `Math.sqrt()`.

javascript

```javascript

function isPerfectSquare(num) {
    if (num < 1) return false;

    let low = 1;
    let high = num;

    while (low <= high) {
        let mid = Math.floor((low + high) / 2);
        let square = mid * mid;

        if (square === num) {
            return true;
        }
        else if (square < num) {
            low = mid + 1;
        }
        else {
            high = mid - 1;
        }
    }

    return false;
}

console.log(isPerfectSquare(16));
// Output: true

console.log(isPerfectSquare(14));
// Output: false

console.log(isPerfectSquare(25));
// Output: true
```

- Time: $O(\log n)$
- Space: $O(1)$

## 6. Quick revision – All 5 patterns

| Problem | Important concept |
| --- | --- |
| 704 | Standard Binary Search |
| 35 | Return insertion index (`low`) |
| 34 | First and last occurrence |
| 69 | Binary Search on answer |
| 367 | Check perfect square |

## 7. Important Binary Search templates

These are the three patterns worth remembering.

Pattern 1 – Standard search

javascript

```javascript
if (nums[mid] < target) {
    low = mid + 1;
} else {
    high = mid - 1;
}
```

Pattern 2 – Find first occurrence

javascript

```javascript
if (nums[mid] === target) {
    result = mid;
    high = mid - 1;
}
```

Pattern 3 – Find last occurrence

javascript

```javascript
if (nums[mid] === target) {
    result = mid;
    low = mid + 1;
}
```

## 8. Recommended next problems

Once you understand these five, move to:

1. LeetCode 153 – Find Minimum in Rotated Sorted Array.
2. LeetCode 33 – Search in Rotated Sorted Array.
3. LeetCode 162 – Find Peak Element.
4. LeetCode 540 – Single Element in a Sorted Array.
5. LeetCode 875 – Koko Eating Bananas.

One important interview tip: Don't just memorize the code. For every problem, understand why `low` moves right, why `high` moves left, and when you should continue searching after finding the target. That is the key to solving new Binary Search problems independently.