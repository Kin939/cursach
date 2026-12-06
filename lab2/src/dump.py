import os
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'bnb2.py')).read().split('root=newnode(')[0])
import json
root=newnode([[D[i][j] for j in range(n)] for i in range(n)],range(n),range(n),0,[],None,None,'root')
solve(root)
def f(x): return None if x==INF else int(x)
out=[]
def walk(nd):
    rec={'id':nd.id,'kind':nd.kind,'arc':nd.arc,'bound':f(nd.bound),'status':nd.status,
         'rows':[r+1 for r in nd.rows],'cols':[c+1 for c in nd.cols],
         'arcs':[[a+1,b+1] for a,b in nd.arcs],
         'children':[]}
    if nd.status not in ('infeasible',):
        rec['matrix']=[[ 'X' if nd.M[r][c]==INF else int(nd.M[r][c]) for c in nd.cols] for r in nd.rows]
        rec['hs']=[f(nd.hs.get(r,0)) for r in nd.rows]; rec['gs']=[f(nd.gs.get(c,0)) for c in nd.cols]
        rec['red']=f(nd.red)
    if hasattr(nd,'ds') and nd.ds:
        rec['deltas']=[[a+1,b+1,f(d),f(r),f(c)] for a,b,d,r,c in nd.ds]
    if hasattr(nd,'choice') and nd.choice:
        rec['choice']=[nd.choice[0]+1,nd.choice[1]+1,f(nd.choice[2]),nd.choice[3]]
    if nd.status=='tour':
        rec['tour']=[[a+1,b+1] for a,b in nd.tour[0]]; rec['len']=nd.tour[1]
    out.append(rec)
    for c in nd.children:
        rec['children'].append(c.id)
        walk(c)
walk(root)
print('BEST',best[0],[(a+1,b+1) for a,b in best[1]])
json.dump(out,open(os.path.join(HERE,'tree.json'),'w'),ensure_ascii=False,indent=1)
for r in out:
    print(r['id'],r['kind'],r['arc'] and (r['arc'][0]+1,r['arc'][1]+1),'q=',r['bound'],r['status'],
          'rows',r['rows'],'cols',r['cols'],'choice',r.get('choice'),'len',r.get('len'))
