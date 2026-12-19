import parser

line = 1
functions = []
builtins = ["print", "input", "len", "range", "str", "int", "float", "type"]


#=====================================================
#                                                    #
#                      FUNCTION                      #
#                                                    #
#=====================================================
def error(message):
    raise RuntimeError(f"RuntimeError at line {line}: {message}")


def number(value):
    if type(value) not in (int, float):
        error("Expected a number")
    return value


def boolean(value):
    if type(value) != bool:
        error("Expected a boolean")
    return value


def text(value):
    if value is None:
        return "null"
    if type(value) == bool:
        return str(value).lower()
    if type(value) == list:
        items = []
        for item in value:
            items.append(text(item))
        return "[" + ", ".join(items) + "]"
    return str(value)


#=====================================================
#                                                    #
#                     VARIABLES                      #
#                                                    #
#=====================================================
# Each scope is a list of [name, value] pairs.
def declare(scope, name, value):
    for pair in scope:
        if pair[0] == name:
            error(f"{name} is already declared in this scope")
    scope.append([name, value])


def find(scopes, name):
    for scope in reversed(scopes):
        for pair in scope:
            if pair[0] == name:
                return pair
    error(f"Unknown variable {name}")


def index(node, scopes):
    items = evaluate(node[1], scopes)
    position = evaluate(node[2], scopes)
    if type(items) != list:
        error("Expected a list")
    if type(position) != int:
        error("List index must be an integer")
    if position < 0 or position >= len(items):
        error("List index out of range")
    return items, position


#=====================================================
#                                                    #
#                  BUILT-IN FUNCTIONS                #
#                                                    #
#=====================================================
def builtin(name, args):
    if name == "print":
        words = []
        for value in args:
            words.append(text(value))
        print(" ".join(words))
        return None

    if name == "input":
        if args:
            error("input expects no arguments")
        return input()

    if name == "range":
        if len(args) != 2 or type(args[0]) != int or type(args[1]) != int:
            error("range expects two integers")
        return range(args[0], args[1])

    if len(args) != 1:
        error(f"{name} expects one argument")
    value = args[0]

    if name == "len":
        if type(value) not in (str, list):
            error("len expects a string or list")
        return len(value)

    if name == "str":
        return text(value)

    if name == "type":
        types = [(int, "integer"), (float, "float"), (str, "string"),
                 (bool, "boolean"), (list, "list"), (range, "range")]
        for item in types:
            if type(value) == item[0]:
                return item[1]
        return "null"

    try:
        if name == "int":
            return int(value)
        if name == "float":
            return float(value)
    except (ValueError, TypeError, OverflowError):
        error(f"Cannot convert value to {name}")


#=====================================================
#                                                    #
#                   FUNCTION CALLS                   #
#                                                    #
#=====================================================
def call(node, scopes):
    if node[1][0] != "IDENTIFIER":
        error("Expected a function name")
    name = node[1][1]
    args = []
    for arg in node[2]:
        args.append(evaluate(arg, scopes))

    if name in builtins:
        return builtin(name, args)

    for fn in functions:
        if fn[1] == name:
            parameters = fn[2]
            if len(args) != len(parameters):
                error(f"{name} expects {len(parameters)} arguments")

            # A function can see globals and its own variables.
            local = []
            for i in range(len(args)):
                declare(local, parameters[i], args[i])

            signal = run(fn[3], [scopes[0], local])
            if signal:
                return signal[1]
            return None

    error(f"Unknown function {name}")


#=====================================================
#                                                    #
#                     EXPRESSIONS                    #
#                                                    #
#=====================================================
def compare(op, left, right):
    if op in ("EQUAL", "NOT_EQUAL"):
        same = left == right
        if type(left) == bool or type(right) == bool:
            same = left is right
        if op == "EQUAL":
            return same
        return not same

    number(left)
    number(right)
    if op == "LESS":
        return left < right
    if op == "LESS_EQUAL":
        return left <= right
    if op == "GREATER":
        return left > right
    if op == "GREATER_EQUAL":
        return left >= right


def evaluate(node, scopes):
    kind = node[0]

    if kind == "DIGIT":
        return int(node[1])
    if kind == "FLOAT":
        return float(node[1])
    if kind == "STRING":
        return node[1][1:-1]
    if kind == "TRUE":
        return True
    if kind == "FALSE":
        return False
    if kind == "NULL":
        return None
    if kind == "IDENTIFIER":
        return find(scopes, node[1])[1]
    if kind == "CALL":
        return call(node, scopes)

    if kind == "LIST":
        items = []
        for item in node[1]:
            items.append(evaluate(item, scopes))
        return items
    if kind == "INDEX":
        items, position = index(node, scopes)
        return items[position]

    left = evaluate(node[1], scopes)
    if kind == "NEGATIVE":
        return -number(left)
    if kind == "NOT":
        return not boolean(left)

    # Skip the right side when the left side decides the answer.
    if kind == "AND":
        return boolean(left) and boolean(evaluate(node[2], scopes))
    if kind == "OR":
        return boolean(left) or boolean(evaluate(node[2], scopes))

    if kind == "COMPARE":
        for op, item in node[2]:
            right = evaluate(item, scopes)
            if not compare(op, left, right):
                return False
            left = right
        return True

    number(left)
    right = number(evaluate(node[2], scopes))
    if kind == "PLUS":
        return left + right
    if kind == "MINUS":
        return left - right
    if kind == "MULTIPLY":
        return left * right
    if kind in ("DIVIDE", "REMAINDER") and right == 0:
        error("Division by zero")
    if kind == "DIVIDE":
        return left / right
    if kind == "REMAINDER":
        return left % right
    error(f"Unknown expression {kind}")


#=====================================================
#                                                    #
#                     STATEMENTS                     #
#                                                    #
#=====================================================
def execute(node, scopes):
    kind = node[0]

    if kind == "LET":
        declare(scopes[-1], node[1], evaluate(node[2], scopes))

    elif kind == "ASSIGN":
        target = node[1]
        if target[0] == "IDENTIFIER":
            pair = find(scopes, target[1])
            pair[1] = evaluate(node[2], scopes)
        else:
            items, position = index(target, scopes)
            items[position] = evaluate(node[2], scopes)

    elif kind == "FN":
        if node[1] in builtins:
            error(f"{node[1]} is a built-in function")
        for fn in functions:
            if fn[1] == node[1]:
                error(f"Function {node[1]} is already declared")
        functions.append(node)

    elif kind == "CALL":
        call(node, scopes)

    elif kind == "IF":
        for test, body in node[1]:
            if boolean(evaluate(test, scopes)):
                return run(body, scopes + [[]])
        return run(node[2], scopes + [[]])

    elif kind == "WHILE":
        while boolean(evaluate(node[1], scopes)):
            signal = run(node[2], scopes + [[]])
            if signal:
                if signal[0] == "RETURN":
                    return signal
                if signal[0] == "BREAK":
                    break
                continue

    elif kind == "FOR":
        items = evaluate(node[2], scopes)
        if type(items) not in (list, range):
            error("Expected a list or range")
        for item in items:
            local = []
            declare(local, node[1], item)
            signal = run(node[3], scopes + [local])
            if signal:
                if signal[0] == "RETURN":
                    return signal
                if signal[0] == "BREAK":
                    break
                continue

    elif kind == "RETURN":
        return ("RETURN", evaluate(node[1], scopes))

    elif kind in ("BREAK", "CONTINUE"):
        return node


def run(body, scopes):
    global line
    previous = line
    for node in body:
        for statement, start in parser.locations:
            if statement is node:
                line = start
                break

        signal = execute(node, scopes)
        if signal:
            line = previous
            return signal
    line = previous


#=====================================================
#                                                    #
#                        MAIN                        #
#                                                    #
#=====================================================
if __name__ == "__main__":
    try:
        run(parser.result, [[]])
    except RuntimeError as message:
        raise SystemExit(str(message))
    except EOFError:
        raise SystemExit(f"RuntimeError at line {line}: No input available")
