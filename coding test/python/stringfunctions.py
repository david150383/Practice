str1 = "Hello"
print(len(str1))  # 5

print("hello".upper())  # HELLO

print("HELLO".lower())  # hello

str1 = "JavaScript"

print(str1[0:4])   # Java
print(str1[4:5])   # S
print(str1[4:5])   # S
print(str1[-3:])   # ipt
print(str1[1:-2])  # avaScri

print("world" in "Hello world")  # True

print("apple".find("p"))  # 1
print("apple".index("p"))  # 1

#find() returns - 1 if not found.
#index() throws a ValueError if not found.

print("banana".rfind("a"))  # 5

print("Hello World".replace("World", "JS"))
# Hello JS

print("1-1-1".replace("-", ":"))
# 1:1:1

print("  hello  ".strip())
# hello

print("  hello".lstrip())  # hello
print("hello  ".rstrip())  # hello

print("Hello" + " " + "World")
# Hello World

print("Hello".join([" ", "World"]))
#  Hello World

print("red,green,blue".split(","))
# ['red', 'green', 'blue']

print("Hi " * 3)
# Hi Hi Hi

print("5".zfill(3))  # 005
print("5".ljust(3, "0"))  # 500

print("Hello"[1])  # e

print(ord("ABC"[0]))  # 65

print(chr(65))  # A

name = "Alex"
age = 25

print(f"My name is {name} and I am {age} years old.")
#My name is Alex and I am 25 years old.


# Reverse string
s = "hello"
print(s[::-1])

# Sort string
s = "zhax"
print("".join(sorted(s)))

# Remove spaces
s = "hello world"
print(s.replace(" ", ""))

# Count characters
s = "hello"
print(len(s))

# Count occurrences
s = "banana"
print(s.count("a"))

# Check palindrome
s = "madam"
print(s == s[::-1])

# Check anagram
s1 = "listen"
s2 = "silent"
print(sorted(s1) == sorted(s2))

# Remove duplicate characters (preserve order)
s = "programming"
print("".join(dict.fromkeys(s)))
