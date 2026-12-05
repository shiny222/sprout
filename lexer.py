import tokens



file = open("start-point.sp", "r")
source = file.read()
#print(source) #to see it works



result = []
ps = 0
buffer = ""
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
        elif buffer.isdigit() :
            return "DIGIT"
    elif buffer.isidentifier():
        if buffer not in tokens.KEYWORDS:
             return "IDENTIFIER" 
        else:
             return tokens.KEYWORDS[buffer]
    elif isop(buffer):
            return tokens.OPERATORS[buffer]
    elif buffer.isspace():
            return "SPACE"
    elif len(buffer) >= 2 and buffer[0] == "\"" and buffer[-1] == "\"":
         return "STRING"
    return "UNKNOWN"


#====================================================#
#                                                    #
#                                                    #
#                                                    # 
#                                                    # 
#                                                    #
#====================================================#
while len(source) > ps:
    if source[ps].isspace():
        ps += 1
        continue

    buffer += source[ps]

    if buffer[0] == '"':
        while ps + 1 < len(source):
            ps += 1
            buffer += source[ps]
            if source[ps] == '"':
                break

    elif ps + 1 < len(source) and source[ps]+peek(ps) in tokens.OPERATORS:
             ps += 1
             buffer += source[ps]
            
    elif buffer[0].isdigit():
        bedot = 0
        while ps + 1 < len(source):
            if source[ps + 1] == "." and bedot == 0 and peek(ps+1)and source[ps + 2].isdigit():
                bedot += 1
                ps += 1
                buffer += source[ps]
            elif source[ps + 1].isdigit():    
                ps += 1
                buffer += source[ps]
            else:
                break

    elif classify(buffer) == "IDENTIFIER":#being keyword is handeld in calssify
        while ps + 1 < len(source) and (buffer + peek(ps)).isidentifier():
            ps += 1
            buffer += source[ps]

            

    #makes token            
    result.append((classify(buffer), buffer)) 
    #reset buffer
    buffer = ""
    ps += 1












print(result)
