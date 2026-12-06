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
def reduce_(M,rows,cols):
    M=[r[:] for r in M]; hs={}; gs={}
    for i in rows:
        m=min(M[i][j] for j in cols)
        if m==INF: return None
        hs[i]=m
        if m:
            for j in cols: M[i][j]-=m
    for j in cols:
        m=min(M[i][j] for i in rows)
        if m==INF: return None
        gs[j]=m
        if m:
            for i in rows: M[i][j]-=m
    return M,hs,gs
def deltas(M,rows,cols):
    out=[]
    for i in rows:
        for j in cols:
            if M[i][j]==0:
                rmax=min([M[i][k] for k in cols if k!=j],default=INF)
                cmin=min([M[k][j] for k in rows if k!=i],default=INF)
                out.append([i,j,INF if (rmax==INF or cmin==INF) else rmax+cmin,rmax,cmin])
    return out
def closes(arcs,i,j):
    succ={a:b for a,b in arcs}
    if i in succ or j in succ.values(): return 'dup'
    cur=j; steps=1
    while cur in succ:
        cur=succ[cur]; steps+=1
        if cur==i: return 'cycle' if steps<n else 'full'
    return None

nodes=[]
class N:
    def __init__(s,**kw): s.__dict__.update(kw)

def build(state):
    return [r[:] for r in state['M']]

def newnode(M,rows,cols,bound,arcs,parent,arc,kind):
    r=reduce_(M,rows,cols)
    nd=N(id=len(nodes),M=M,rows=list(rows),cols=list(cols),bound=bound,arcs=list(arcs),parent=parent,arc=arc,kind=kind,children=[])
    nodes.append(nd)
    if r is None:
        nd.status='infeasible'; nd.bound=INF; return nd
    M2,hs,gs=r
    nd.M=M2; nd.hs=hs; nd.gs=gs; nd.red=sum(hs.values())+sum(gs.values()); nd.bound=bound+nd.red
    nd.status='open'
    return nd

def leaf_tour(nd):
    arcs=list(nd.arcs)
    for i in nd.rows:
        fin=[j for j in nd.cols if nd.M[i][j]<INF]
        if len(fin)!=1: return None
        arcs.append((i,fin[0]))
    succ={}
    for a,b in arcs:
        if a in succ or b in succ.values(): return None
        succ[a]=b
    if len(succ)!=n: return None
    cur=0; cnt=0
    while cur in succ and cnt<n: cur=succ[cur]; cnt+=1
    if cur!=0 or cnt!=n: return None
    return arcs, sum(D[a][b] for a,b in arcs)

best=[INF,None]
def solve(nd):
    if nd.status=='infeasible': return
    if nd.bound>=best[0]:
        nd.status='pruned'; return
    if len(nd.rows)<=1:
        t=leaf_tour(nd)
        if t is None: nd.status='infeasible'; return
        nd.status='tour'; nd.tour=t
        if t[1]<best[0]: best[0]=t[1]; best[1]=t[0]
        return
    ds=deltas(nd.M,nd.rows,nd.cols)
    if not ds: nd.status='infeasible'; return
    nd.ds=ds
    mx=max(d[2] for d in ds)
    cand=sorted([d for d in ds if d[2]==mx], key=lambda d:(0 if closes(nd.arcs,d[0],d[1]) is None else 1, d[0],d[1]))
    i,j=cand[0][:2]
    nd.choice=(i,j,mx,len(cand))
    nd.status='split'
    # include
    M2=[r[:] for r in nd.M]; M2[j][i]=INF
    inc=newnode(M2,[r for r in nd.rows if r!=i],[c for c in nd.cols if c!=j],nd.bound,list(nd.arcs)+[(i,j)],nd,(i,j),'inc')
    nd.children.append(inc)
    if inc.status!='infeasible' and closes(nd.arcs,i,j)!='full':
        solve(inc)
    elif closes(nd.arcs,i,j)=='full' and len(nd.rows)==2:
        pass
    # exclude
    if nd.bound < best[0]:
        M3=[r[:] for r in nd.M]; M3[i][j]=INF
        exc=newnode(M3,nd.rows,nd.cols,nd.bound,nd.arcs,nd,(i,j),'exc')
        nd.children.append(exc)
        solve(exc)

root=newnode([[D[i][j] for j in range(n)] for i in range(n)],range(n),range(n),0,[],None,None,'root')
solve(root)
print('BEST',best[0],[(a+1,b+1) for a,b in best[1]])
print('nodes',len(nodes))
from collections import Counter
print(Counter(nd.status for nd in nodes))
def dump(nd,depth=0):
    print('  '*depth, nd.id, nd.kind, nd.arc and (nd.arc[0]+1,nd.arc[1]+1), 'bound',nd.bound if nd.bound<INF else 'inf', nd.status, (nd.tour[1] if nd.status=='tour' else ''))
    for c in nd.children: dump(c,depth+1)
dump(root)
