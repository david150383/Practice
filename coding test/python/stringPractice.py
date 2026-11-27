

import re
from functools import reduce

#4. Count Vowels in a String
def countVowels(string):
    return len(re.findall(r'[aeiou]', string, re.IGNORECASE))


print(countVowels("rashid"))  # 2

# 5. Find First Non-Repeating Character
def firstUniqueChar(str):
    char_map = {}
    for char in str:
        char_map[char] = char_map.get(char, 0) + 1
    for char in str:
        if char_map.get(char, 0) == 1:
            return char
    return None


print(firstUniqueChar("asdasdbtb"))



# 6. Find the Longest Word in a Sentence
def longestWord(str):
    return reduce(
        lambda acc, cur: acc if len(acc) > len(cur) else cur,
        str.split(" "),
        ""
    )


print(longestWord("My name is rashid khan"))


# 7. Capitalize First Letter of Each Word
def capitalizeWords(sentence):
    return " ".join(list(map(lambda x: x[0].upper() + x[1:], sentence.split(" "))))


print(capitalizeWords("My name is rashid khan"))


#8. Check if String Contains Only Digits
def isNumeric(string):
    return bool(re.fullmatch(r'\d+', string))


print(isNumeric("32342343s"))
print(isNumeric("32342343"))


#9. Implement indexOf() Manually
def customIndexOf(str, search):
    for i in range(len(str) - len(search) + 1):
        if str[i:len(search) + i] == search:
            return i
    return -1


print(customIndexOf("rashid", "hi"))

#10. Find All Substrings of a String
def getSubstrings(str):
    result = []
    for i in range(len(str)):
        for j in range(i+1, len(str)+1):
            result.append(str[i:j])
    return result


print(getSubstrings("rashid"))

#11. String Compression(e.g., "aaabb" → "a3b2")
def compressString(string):
    compress = ""
    count = 1
    for i in range(len(string)-1):
        if string[i] == string[i+1]:
            count += 1
        else:
            compress += string[i]+str(count)
            count = 1
    return compress


print(compressString("aaabcc"))
