import sys
 
from parse import tokenize, parse_tokens
from router import route_all
 
 
 
def countStats(branches):
     
    wl = 0
    vias = 0
    for branch in branches:
        for i in range(1, len(branch)):
            if branch[i][2] != branch[i-1][2]:
                vias += 1
            else:
                wl += 1
    
    return wl, vias



def format_Output(name, branches):
    lines = [f"NET {name}"]
    if branches is None:
        branches = []
    for branch in branches:
        lines.append("BRANCH")
        for x, y, l in branch:
            lines.append(f"{x} {y} {l}")
    lines.append("END")
    wl, vias = countStats(branches)
    lines.append(f"WL {wl} VIAS {vias}")
    return "\n".join(lines)



def route(path):
    W, H, via_cost, blocked, nets = parse_tokens(tokenize(path))

    answer = route_all(nets, W, H, blocked, via_cost)
    if answer is None:
        print("routing failed", file=sys.stderr)
        sys.exit(1)

    result, order, ripups = answer
    print(f"order: {order}  ripups: {ripups}", file=sys.stderr)

    out = []
    for name, pins in nets:
        out.append(format_Output(name, result[name]))
    print("\n".join(out))


def main():
    if len(sys.argv) < 3:
        print("usage: python3 run.py route FILE | draw FILE ROUTES", file=sys.stderr)
        sys.exit(1)

    command = sys.argv[1]

    if command == "route":
        route(sys.argv[2])
        
    elif command == "draw":
        if len(sys.argv) < 4:
            print("usage: python3 run.py draw FILE ROUTES", file=sys.stderr)
            sys.exit(1)
        from draw import draw
        print(draw(sys.argv[2], sys.argv[3]))
    else:
        print(f"unknown command: {command}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
