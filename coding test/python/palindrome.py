def longest_palindrome(s):
    max_str = ""

    def is_palindrome(string):
        for i in range(len(string) // 2):
            if string[i] != string[len(string) - 1 - i]:
                return False
        return True

    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            substr = s[i:j]

            if is_palindrome(substr) and len(substr) > len(max_str):
                max_str = substr

    return max_str


# Example
print(longest_palindrome("babad"))  # "bab" or "aba"
print(longest_palindrome("cbbd"))  # "bb"
print(longest_palindrome("forgeeksskeegfor"))  # "geeksskeeg"
print(longest_palindrome("aa"))  # "geeksskeeg"

# Time complexity = O(n³)
# Space O(n)
