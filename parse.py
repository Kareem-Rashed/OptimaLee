

def tokenize(path):
    with open(path, "r") as file:
        content = file.read()

    lines = content.splitlines()
    tokens = []

    for line in lines:
        cleaned = line.split("#")[0]
        tokens.extend(cleaned.split())

    return tokens



def parse_tokens(tokens):
    W = H = via_cost = None    
    blocked = set()
    nets = []
    i=0
    while (i<len(tokens)):
        name = tokens[i]
        if(name==".grid"):
            W = int(tokens[i+1])
            H = int(tokens[i+2])
            i+=3

        elif(name == ".via_cost"):
            via_cost = int(tokens[i+1])
            i+=2

        elif(name == ".block"):
            L = tokens[i+1]
            x1 = int(tokens[i+2])
            y1 = int(tokens[i+3])
            x2 = int(tokens[i+4])
            y2 = int(tokens[i+5])

            if L == "*":
                layers = [1, 2, 3]
            else:
                layers = [int(L)]

            for l in layers:
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    for y in range(min(y1, y2), max(y1, y2) + 1):
                        blocked.add((x, y, l))
            
            i += 6
            
        elif(name == ".net"):
            net_name = tokens[i+1]
            i+=2
            pins = []
            while i < len(tokens) and not tokens[i].startswith("."):
                pins.append((int(tokens[i]), int(tokens[i+1])))                
                i+=2
            nets.append((net_name,pins))
            
        else:
            raise ValueError(f"unknown token {name} at position {i}")
            
    return W, H, via_cost, blocked, nets
            
            

def parse_file(path):
    return parse_tokens(tokenize(path))

