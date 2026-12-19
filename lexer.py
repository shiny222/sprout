import tokens

file = open("start-point.sp", "r")
source = file.read()
file.close()

result = []
ps = 0
line = 1
line_start = 0
buffer = ""
escapes = {'"': '"', '\\': '\\', 'n': '\n', 't': '\t', 'r': '\r'}


#=====================================================
#                                                    #
#                                                    #
#                      FUNCTION                      #
#                                                    #
#                                                    #
#=====================================================
def peek(ps):
    if ps + 1 < len(source):
        return source[ps + 1]
    return None


def isop(buffer):
    return buffer in tokens.OPERATORS


def classify(buffer):
    if buffer[0].isdigit():
        if "." in buffer and buffer.count(".") < 2 and buffer.replace(".", "").isdigit() and buffer[-1].isdigit():
            return "FLOAT"
        elif buffer.isdigit():
            return "DIGIT"
    elif buffer.isidentifier():
        if buffer not in tokens.KEYWORDS:
            return "IDENTIFIER"
        else:
            return tokens.KEYWORDS[buffer]
    elif isop(buffer):
        return tokens.OPERATORS[buffer]
    elif buffer in tokens.PUNCTUATION:
        return tokens.PUNCTUATION[buffer]
    elif len(buffer) >= 2 and buffer[0] == '"' and buffer[-1] == '"':
        return "STRING"
    return "UNKNOWN"


def error(message, line, column):
    raise SyntaxError(f"Line {line}, column {column}: {message}")


#====================================================#
#                                                    #
#                                                    #
#                     COMMENTS                       #
#                                                    #
#                                                    #
#====================================================#
while len(source) > ps:
    column = ps - line_start + 1

    if source[ps].isspace():
        if source[ps] == '\n':
            line += 1
            line_start = ps + 1
        ps += 1
        continue

    if source[ps] == '#':
        while ps < len(source) and source[ps] != '\n':
            ps += 1
        continue

    if source[ps] == '/' and peek(ps) == '*':
        start_line = line
        ps += 2
        while ps < len(source):
            if source[ps] == '*' and peek(ps) == '/':
                ps += 2
                break
            if source[ps] == '\n':
                line += 1
                line_start = ps + 1
            ps += 1
        else:
            error("Unclosed block comment", start_line, column)
        continue

#=====================================================
#                                                    #
#                                                    #
#                      MAIN LOOP                     #
#                                                    #
#                                                    #
#=====================================================

    buffer += source[ps]

    if buffer[0] == '"':
        while ps + 1 < len(source):
            ps += 1
            if source[ps] == '"':
                buffer += source[ps]
                break
            if source[ps] == '\n':
                error("Unclosed string", line, column)
            if source[ps] == '\\':
                if peek(ps) not in escapes:
                    error("Invalid escape", line, ps - line_start + 1)
                ps += 1
                buffer += escapes[source[ps]]
            else:
                buffer += source[ps]
        else:
            error("Unclosed string", line, column)

    elif ps + 1 < len(source) and source[ps] + peek(ps) in tokens.OPERATORS:
        ps += 1
        buffer += source[ps]

    elif buffer[0].isdigit():
        bedot = 0
        while ps + 1 < len(source):
            if peek(ps) == "." and bedot == 0 and peek(ps + 1) and source[ps + 2].isdigit():
                bedot += 1
                ps += 1
                buffer += source[ps]
            elif peek(ps).isdigit():
                ps += 1
                buffer += source[ps]
            else:
                break

    elif classify(buffer) == "IDENTIFIER":
        while ps + 1 < len(source) and (buffer + peek(ps)).isidentifier():
            ps += 1
            buffer += source[ps]

    kind = classify(buffer)
    if kind == "UNKNOWN":
        error("Unexpected character " + buffer, line, column)
    result.append((kind, buffer, line, column))
    buffer = ""
    ps += 1

result.append((tokens.EOF, "", line, ps - line_start + 1))
if __name__ == "__main__":
    print(result)
