"""

. Valid parentheses
Given a string containing only ()[]{}, determine whether it's valid: every bracket is closed by the same type and in the correct order.

valid("()[]{}") => True
valid("(]")     => False
valid("([)]")    => False
valid("{[]}")    => True
"""

def valid(words):
    # Tiempo O(n): un solo recorrido; append/pop del stack son O(1)
    # (pairs tiene 3 claves, así que `in` sobre values()/keys() es O(1) en la práctica).
    # Espacio O(n): en el peor caso el stack guarda todas las aperturas ("((((...").
    stack = []
    pairs = {')': '(', ']': '[', '}': '{'}
    for char in words:
        #apilamos aperturas
        if char in pairs.values():
            stack.append(char)
        elif char in pairs.keys():
            #analizamos cierres
            #si hay un cierre peroya no quedan aperturas es invalidao
            # la ultima apertura en el stack debe ser la que corresponde al cierre actual
            if not stack or stack[-1] != pairs[char]:
                return False
            stack.pop()

    #debe estar vacia.. sino signifia que quedo algun par sin cerrar
    return not stack


print(valid("()[]{}"))  # => True
print(valid("(]"))      # => False
print(valid("([)]"))    # => False
print(valid("{[]}"))    # => True