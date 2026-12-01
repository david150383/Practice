/* Problem Statement: Login Session Time Calculation

Given an array of timestamps representing user login and logout events.

Assumptions:

The first timestamp represents a login event.
Events alternate between login and logout.
Each pair of timestamps represents one completed login session.

Requirements:

Determine whether the user is currently logged in or logged out.
Calculate the longest login session duration.
Calculate the total time spent logged in across all completed sessions.
Handle an odd number of timestamps, which indicates that the user is currently logged in.

Example:

Input: [10, 20, 40, 80, 90, 100, 123, 140]

Output: Login Status: Logged Out Longest Login Duration: 40 Total Login Duration: 77 */

let times = [10, 20, 40, 80, 90, 100, 123, 140];

let login = times.length % 2 !== 0;

console.log(login ? "You are logged in" : "You are logged out");

let longtime = 0;
let totaltime = 0;

for (let i = 0; i < times.length - 1; i += 2) {
  let timespent = times[i + 1] - times[i];

  totaltime += timespent;

  if (longtime < timespent) {
    longtime = timespent;
  }
}

console.log("Longest login time:", longtime);
console.log("Total login time:", totaltime);
