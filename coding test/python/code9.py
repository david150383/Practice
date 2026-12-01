
times = [10, 20, 40, 80, 90, 100, 123, 140]

login = len(times) % 2 != 0

if login:
    print("You are logged in")
else:
    print("You are logged out")

longtime = 0
totaltime = 0

for i in range(0, len(times) - 1, 2):
    timespent = times[i + 1] - times[i]

    totaltime += timespent

    if longtime < timespent:
        longtime = timespent

print("Longest login time:", longtime)
print("Total login time:", totaltime)
