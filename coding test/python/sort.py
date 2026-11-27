numbers = [5, 3, 6, 8, 1, 2, 4]
numbers.sort()
print(numbers)

numbers1 = [5, 3, 6, 8, 1, 2, 4]
numbers1.sort(reverse=True)
print(numbers1)

arr = [1, 20, 3, 100, 5]
print(sorted(arr))
print(sorted(arr, reverse=True))


string = "zhax"
sortedString = "".join(sorted(string))
print(sortedString)


people = [
    {"firstName": "John", "lastName": "Smith"},
    {"firstName": "Alice", "lastName": "Johnson"},
    {"firstName": "Bob", "lastName": "Brown"},
]

people.sort(key=lambda x: x["lastName"])

print(people)
