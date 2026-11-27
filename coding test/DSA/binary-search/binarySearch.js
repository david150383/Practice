/*
Input: nums = [-1, 0, 3, 5, 9, 12];
target = 9;

Output: 4;
*/

function search(nums, target) {
  let low = 0;
  let high = nums.length - 1;
  while (low <= high) {
    let mid = Math.floor((low + high) / 2);
    if (nums[mid] === target) {
      return mid;
    } else if (nums[mid] > target) {
      high = mid - 1;
    } else {
      low = mid + 1;
    }
  }
}
console.log(search([-1, 0, 3, 5, 9, 12], 9));
