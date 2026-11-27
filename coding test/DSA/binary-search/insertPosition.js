/*
Input: nums = [1, 3, 5, 6]
target = 5
Output: 2

Input: nums = [1, 3, 5, 6]
target = 2
Output: 1
*/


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

// Example 1
console.log(searchInsert([1, 3, 5, 6], 5));
// Output: 2

// Example 2
console.log(searchInsert([1, 3, 5, 6], 2));
// Output: 1

// Example 3
console.log(searchInsert([1, 3, 5, 6], 7));
// Output: 4

// Example 4
console.log(searchInsert([1, 3, 5, 6], 0));
// Output: 0
