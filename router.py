import heapq
import random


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



def add_forbidens(branches, forbidden):
    for branch in branches:
        for i in range(1, len(branch)):
            ax, ay, az = branch[i]
            bx, by, bz = branch[i-1]
            if (az != bz):
                cut = min(az, bz)
                for dx in range(-1, 2):
                    for dy in range(-1,2):
                        forbidden.add((ax + dx, by + dy, cut)) #ax = bx, ay= by
            
            
        
    
    
    
def dijkstra(tree_points, W, H, blocked, via_cost, forbidden_Vias):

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
            if(not(is_valid(*point, move, W, H, blocked, forbidden_Vias))):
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

            
            

def traceback(labels, target, W, H, blocked, via_cost, forbidden_Vias):
    
    path = [target]
    current = target
    
    if target not in labels: return None
    
    while (labels[current]!= 0):
        for move in MOVES:
            if(not(is_valid(*current, move, W, H, blocked, forbidden_Vias))):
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




def Route_Net(pins, W, H, blocked, via_cost, forbidden_Vias):
    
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

        labels = dijkstra(tree, W, H, newblocked, via_cost, forbidden_Vias)
        branch = traceback(labels, target, W, H, newblocked, via_cost, forbidden_Vias)
        if branch is None:
            return None
        branches.append(branch)
        tree.update(branch)

    return branches
    
    
    
def route_all(nets, W, H, blocked, via_cost):
    
    random.seed(0)
      
    pins_of = dict(nets)

    ripups = 0
    order = []
    for name, pins in nets:
        order.append(name)  
        
    seen = set()
  
    
    for attempt in range(300):
        used = set()
        forbidden = set()
        result = {}
        failed = None
        
        
        key = tuple(order)
        
        if key in seen: random.shuffle(order)
        
        seen.add(tuple(order))
        
        for name in order:
            other_pins = set()
            for other, pins in pins_of.items():
                if(other!=name):
                    for (x, y) in pins:
                        other_pins.add((x, y, 1))
            
            net_blocked = blocked | used | other_pins
            
            branches = Route_Net(pins_of[name], W, H, net_blocked, via_cost, forbidden)
            
            if branches is None:
                failed = name
                break
            
            result[name] = branches 
            
            for branch in branches:
                used.update(branch)       
                
            add_forbidens(branches, forbidden)
            
        if failed is None:
            return result, order, ripups
        
        order.remove(failed)
        order.insert(0, failed)
        
        ripups+=1
    
    return None
    