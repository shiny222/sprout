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
    if buffer.isdigit():
        return "DIGIT"

    elif buffer.isalpha():
        return "CHAR"

    elif isop(buffer):
            return tokens.OPERATORS[buffer]

    elif buffer.isspace():
            return "SPACE"
    
    return "UNKNOWN"


#=====================================================
#                                                    #
#                                                    #
#                                                    # 
#                                                    # 
#                                                    #
#=====================================================
while len(source) > ps:
    if source[ps].isspace():
        ps += 1
        continue

    buffer += source[ps]

    if ps + 1 < len(source) and source[ps]+peek(ps) in tokens.OPERATORS:
             ps += 1
             buffer += source[ps]
            
    
    while ps + 1 < len(source) and classify(source[ps]) == classify(source[ps+1]) and classify(buffer) in ("DIGIT", "CHAR"):
        ps += 1
        buffer += source[ps]

    
    result.append((classify(buffer), buffer)) 
    buffer = ""
    ps += 1












print(result)
