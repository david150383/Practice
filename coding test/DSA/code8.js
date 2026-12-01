/*
 transpose a 2D array (matrix) in JavaScript. This means converting rows into columns.
input [[1, 2, 3], [4, 5, 6], [7, 8, 9]];
Output [[1, 4, 7], [2, 5, 8], [3, 6, 9]];

input [[1, 2, 3], [4, 5, 6]];
output [[1, 4], [2, 5], [3, 6]];
*/
function getMatrix(arr) {
    const result = [];
    for (let a in arr) {
        for (let b in arr[a]) {
            if (!result[b]) {
              result[b] = [];
            }

            result[b][a] = arr[a][b];
        }
    }
    return result;

}
console.log(
  getMatrix([
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9],
  ]),
);

console.log(
  getMatrix([
    [1, 2, 3],
    [4, 5, 6],
  ]),
);