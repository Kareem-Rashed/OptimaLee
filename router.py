import heapq


MOVES = [
    (0, 1, 0),    # N
    (1, 0, 0),    # E
    (0, -1, 0),   # S
    (-1, 0, 0),   # W
    (0, 0, 1),    # Up
    (0, 0, -1),   # Down
]

def is_valid(x, y, l, move, W, H, blocked, forbidden_vias=None):
    
    dx, dy, dl = move
    nx = x+dx
    ny = y+dy
    nl = l +dl
    
    NewP = (nx, ny, nl)
    
    if(NewP in blocked): return False
    
    if((l%2) and (dy)): return False
    
    if((not(l%2)) and (dx)): return False
    
    if((nx<0) or (ny < 0 ) or (nx >= W) or (ny >= H) or (nl<1) or (nl>3)): return False
    
    if dl and forbidden_vias is not None:         #For DR3
        viaL = min(l,nl)
        via = (x, y, viaL)
        if via in forbidden_vias: return False
    
    
    return True

    
    
    
def dijkstra(tree_points, W, H, blocked, via_cost):

    labels = {}
    
    heap = []
    
    for point in tree_points:
        labels[point] = 0
        heapq.heappush(heap, (0, point))
        
    while(heap):
        (cost, point) = heapq.heappop(heap)
        
        if(cost>labels[point]):
            continue
        
        for move in MOVES:
            if(not(is_valid(*point, move, W, H, blocked, None))):
                continue
            
            
            x, y, l = point
            dx, dy, dl = move
            neighbour = (x + dx, y + dy, l + dl)
            
            
            if(move == MOVES[4]) or (move == MOVES[5]):
                newcost = cost + via_cost
            else:
                newcost = cost + 1

            if neighbour not in labels or newcost < labels[neighbour]:
                labels[neighbour] = newcost
                heapq.heappush(heap, (newcost, neighbour))
                
    return labels

            
            

def traceback(labels, target, W, H, blocked, via_cost):
    
    path = [target]
    current = target
    
    if target not in labels: return None
    
    while (labels[current]!= 0):
        for move in MOVES:
            if(not(is_valid(*current, move, W, H, blocked, None))):
                continue
            
            
            x, y, l = current
            dx, dy, dl = move
            neighbour = (x + dx, y + dy, l + dl)
            
            
            if(move == MOVES[4]) or (move == MOVES[5]):
                newcost = via_cost
            else:
                newcost =  1

            if neighbour in labels and labels[neighbour] + newcost == labels[current]:
                current = neighbour
                path.append(neighbour)
                break      
            
    path.reverse()
    return path




def Route_Net(pins, W, H, blocked, via_cost):
    
    pinsT = [(x, y, 1) for (x, y) in pins]
    
    numpin = len(pinsT)
    
    newblocked = None
    
    tree = {pinsT[0]}
    branches = []
    
    for k in range(1, numpin):
        target = pinsT[k]

        newblocked = set(blocked)
        for j in range(k + 1, numpin):
            newblocked.add(pinsT[j])

        labels = dijkstra(tree, W, H, newblocked, via_cost)
        branch = traceback(labels, target, W, H, newblocked, via_cost)
        if branch is None:
            return None
        branches.append(branch)
        tree.update(branch)

    return branches
    
    
print(Route_Net([(0, 0), (4, 0), (2, 2)], 5, 3, set(), 2))