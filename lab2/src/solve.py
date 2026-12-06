import itertools
INF=float('inf')
D = [
 [INF,10,4,3,2,2,3,4,5,2],
 [5,INF,4,4,2,1,1,5,2,2],
 [1,6,INF,3,8,5,6,2,1,5],
 [3,3,7,INF,3,4,7,4,3,3],
 [3,4,6,3,INF,2,4,1,5,1],
 [2,2,4,7,4,INF,2,5,5,2],
 [6,5,4,5,4,7,INF,5,8,4],
 [7,3,6,4,3,5,3,INF,2,1],
 [4,4,6,4,6,5,3,3,INF,4],
 [4,6,5,2,3,6,6,7,8,INF],
]
n=len(D)
# brute force all tours
tours=[]
for perm in itertools.permutations(range(1,n)):
    p=(0,)+perm
    L=sum(D[p[k]][p[(k+1)%n]] for k in range(n))
    tours.append((L,p))
tours.sort()
print('best tours:',tours[0][0])
opt=[t for t in tours if t[0]==tours[0][0]]
print('count optimal:',len(opt))
for L,p in opt: print('  ',L,[x+1 for x in p])
print('next best:',sorted(set(t[0] for t in tours))[:4])
