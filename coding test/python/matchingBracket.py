def isPared(string):
    brackets = {
        ")": "(",
        "}": "{",
        "]": "["
    }
    stack = []
    for char in string:
        if char in brackets.values():
            stack.append(char)
        elif brackets.get(char, 0) != 0:
            if len(stack) < 1:
                return False
            lastOpen = stack.pop()
            if lastOpen != brackets.get(char, 0):
                return False
    return len(stack) == 0


print(isPared("{2+3}*4)"))
#Time Complexity: O(n)
#Space Complexity: O(n)
