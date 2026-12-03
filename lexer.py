import tokens



file = open("start-point.sp", "r")
source = file.read()
#print(source) #to see it works


name, symbol = tokens.PLUS


ps = 0
while len(source[ps]) > ps:
    if source[ps] == " ":
        ps += 1
        continue

    if source[ps] == symbol:
        print(name)
        ps += 1
        
        




    ps += 1
