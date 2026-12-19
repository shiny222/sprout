import lexer

source = []
pos = 0
locations = []

# The lexer skips whitespace. Keep one separator between nonempty lines.
lines = lexer.source.split("\n")
for token in lexer.result:
    if source and token[2] > source[-1][2] and token[0] != "EOF":
        line = source[-1][2]
        source.append(("NEWLINE", "", line, len(lines[line - 1]) + 1))
    source.append(token)


#=====================================================
#                                                    #
#                                                    #
#                      FUNCTION                      #
#                                                    #
#                                                    #
#=====================================================
def peek():
    return source[pos]


def advance():
    global pos
    token = peek()
    if token[0] != "EOF":
        pos += 1
    return token


def kind():
    return peek()[0]


def error(message):
    token = peek()
    raise SyntaxError(f"Line {token[2]}, column {token[3]}: {message}")


def expect(wanted):
    if kind() != wanted:
        error(f"Expected {wanted}, got {kind()}")
    return advance()


#=====================================================
#                                                    #
#                                                    #
#                  VALUES AND CALLS                  #
#                                                    #
#                                                    #
#=====================================================
def values(end):
    items = []
    if kind() != end:
        items.append(expression())
        while kind() == "COMMA":
            advance()
            items.append(expression())
    expect(end)
    return items


def value():
    if kind() in ("DIGIT", "FLOAT", "STRING", "TRUE", "FALSE", "NULL", "IDENTIFIER"):
        token = advance()
        result = (token[0], token[1])

    elif kind() == "LEFT_PAREN":
        advance()
        result = expression()
        expect("RIGHT_PAREN")

    elif kind() == "LEFT_BRACKET":
        advance()
        result = ("LIST", values("RIGHT_BRACKET"))

    else:
        error(f"Expected a value, got {kind()}")

    while kind() in ("LEFT_PAREN", "LEFT_BRACKET"):
        if kind() == "LEFT_PAREN":
            advance()
            result = ("CALL", result, values("RIGHT_PAREN"))
        else:
            advance()
            index = expression()
            expect("RIGHT_BRACKET")
            result = ("INDEX", result, index)

    return result


#=====================================================
#                                                    #
#                                                    #
#                    EXPRESSIONS                     #
#                                                    #
#                                                    #
#=====================================================
# Each function reads the stronger operators first.
def negative():
    if kind() == "MINUS":
        advance()
        return ("NEGATIVE", negative())
    return value()


def multiply():
    left = negative()
    while kind() in ("MULTIPLY", "DIVIDE", "REMAINDER"):
        op = advance()
        right = negative()
        left = (op[0], left, right)
    return left


def add():
    left = multiply()
    while kind() in ("PLUS", "MINUS"):
        op = advance()
        right = multiply()
        left = (op[0], left, right)
    return left


def compare():
    first = add()
    comparisons = []
    while kind() in ("LESS", "LESS_EQUAL", "GREATER", "GREATER_EQUAL", "EQUAL", "NOT_EQUAL"):
        op = advance()
        comparisons.append((op[0], add()))

    # Keep the middle value of a chain only once.
    if comparisons:
        return ("COMPARE", first, comparisons)
    return first


def logical_not():
    if kind() == "NOT":
        advance()
        return ("NOT", logical_not())
    return compare()


def logical_and():
    left = logical_not()
    while kind() == "AND":
        advance()
        left = ("AND", left, logical_not())
    return left


def expression():
    left = logical_and()
    while kind() == "OR":
        advance()
        left = ("OR", left, logical_and())
    return left


#=====================================================
#                                                    #
#                                                    #
#                     STATEMENTS                     #
#                                                    #
#                                                    #
#=====================================================
def declaration():
    expect("LET")
    name = expect("IDENTIFIER")
    expect("ASSIGN")
    return ("LET", name[1], expression())


def assignment_or_call():
    target = value()
    if kind() == "ASSIGN":
        if target[0] not in ("IDENTIFIER", "INDEX"):
            error("Expected a variable or list index before =")
        advance()
        return ("ASSIGN", target, expression())

    if target[0] == "CALL":
        return target
    error("Expected an assignment or a function call")


def function():
    expect("FN")
    name = expect("IDENTIFIER")
    expect("LEFT_PAREN")
    parameters = []
    if kind() != "RIGHT_PAREN":
        parameters.append(expect("IDENTIFIER")[1])
        while kind() == "COMMA":
            advance()
            parameters.append(expect("IDENTIFIER")[1])
    expect("RIGHT_PAREN")
    body = block(True, False)
    return ("FN", name[1], parameters, body)


def condition(in_function, in_loop):
    branches = []
    otherwise = []
    while True:
        expect("IF")
        test = expression()
        body = block(in_function, in_loop)
        branches.append((test, body))

        # An else belongs to this if even after a line break.
        if kind() == "NEWLINE" and source[pos + 1][0] == "ELSE":
            advance()
        if kind() != "ELSE":
            break
        advance()
        if kind() != "IF":
            otherwise = block(in_function, in_loop)
            break

    return ("IF", branches, otherwise)


def statement(in_function, in_loop, top_level):
    if kind() == "LET":
        return declaration()

    if kind() == "IDENTIFIER":
        return assignment_or_call()

    if kind() == "FN":
        if not top_level:
            error("Functions must be declared at the top level")
        return function()

    if kind() == "IF":
        return condition(in_function, in_loop)

    if kind() == "WHILE":
        advance()
        test = expression()
        body = block(in_function, True)
        return ("WHILE", test, body)

    if kind() == "FOR":
        advance()
        name = expect("IDENTIFIER")
        expect("IN")
        items = expression()
        body = block(in_function, True)
        return ("FOR", name[1], items, body)

    if kind() in ("BREAK", "CONTINUE"):
        if not in_loop:
            error(f"{peek()[1]} must be inside a loop")
        return (advance()[0],)

    if kind() == "RETURN":
        if not in_function:
            error("return must be inside a function")
        advance()
        return ("RETURN", expression())

    error(f"Unexpected {kind()} at the start of a statement")


#=====================================================
#                                                    #
#                                                    #
#                       BLOCKS                       #
#                                                    #
#                                                    #
#=====================================================
def block(in_function, in_loop):
    expect("LEFT_BRACE")
    body = statements(in_function, in_loop, False)
    expect("RIGHT_BRACE")
    return body


def statements(in_function, in_loop, top_level):
    body = []
    while kind() != "EOF":
        if kind() == "NEWLINE":
            advance()
            continue
        if not top_level and kind() == "RIGHT_BRACE":
            break

        line = peek()[2]
        node = statement(in_function, in_loop, top_level)
        locations.append((node, line))
        body.append(node)
        if kind() not in ("NEWLINE", "RIGHT_BRACE", "EOF"):
            error("Expected a new line after the statement")
    return body


#=====================================================
#                                                    #
#                                                    #
#                        MAIN                        #
#                                                    #
#                                                    #
#=====================================================
result = statements(False, False, True)
expect("EOF")
if __name__ == "__main__":
    print(result)
