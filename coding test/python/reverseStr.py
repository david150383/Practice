def reverseString(string):
    length = len(string) - 1
    reverse = ""

    for i in range(length, -1, -1):
        reverse += string[i]

    return reverse


print(reverseString("test string"))

# range(start, stop, step)
