def firstNonRepeatedChar(mystr):
    hashmap = {}
    for char in mystr:
        hashmap[char] = hashmap.get(char, 0) + 1

    for char in mystr:
        if hashmap[char] == 1:
            return char


print(firstNonRepeatedChar("a green apple"))
