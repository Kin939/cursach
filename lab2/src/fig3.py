import json, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.lines import Line2D
plt.rcParams['font.family']='DejaVu Serif'

HERE=os.path.dirname(os.path.abspath(__file__))
nodes=json.load(open(os.path.join(HERE,'tree.json')))
by_id={n['id']:n for n in nodes}

# manual layout: (x, y)
pos={
 0:(0,0), 1:(1,0), 2:(2,0), 3:(3,0), 4:(4,0), 5:(5,0), 6:(6,0), 7:(7,0), 8:(8,0), 9:(9,0),
 23:(1,1.15), 22:(2,1.15), 21:(3,1.15), 20:(4,1.15), 19:(5,1.15), 13:(7,1.15), 12:(8,1.15),
 14:(6,-1.0), 15:(7,-1.0), 16:(8,-1.0), 17:(9,-1.0), 18:(10,-1.0),
 10:(9,-2.6), 11:(10,-2.6),
}
fig,ax=plt.subplots(figsize=(9.9,4.6))
ax.set_xlim(-0.55,11.05); ax.set_ylim(-3.5,1.75); ax.axis('off')
R=0.24

LPOS={(8,10):(8.62,-1.95,'right'),(8,9):(8.42,0.10,'center')}
for n in nodes:
    i=n['id']
    for c in n['children']:
        ch=by_id[c]; kind=ch['kind']
        x1,y1=pos[i]; x2,y2=pos[c]
        col='#b03030' if kind=='exc' else '#111111'
        ls=(0,(2.6,1.8)) if kind=='exc' else '-'
        ax.plot([x1,x2],[y1,y2],color=col,lw=0.95,ls=ls,zorder=1)
        lab=f"({ch['arc'][0]+1},{ch['arc'][1]+1})"
        if (i,c) in LPOS:
            lx,ly,ha_=LPOS[(i,c)]
            ax.text(lx,ly,lab,fontsize=7.9,ha=ha_,va='center',color=col,
                    bbox=dict(fc='white',ec='none',pad=0.6),zorder=2)
        elif abs(y1-y2)<1e-9:
            dy=0.33 if ch['status']=='tour' else 0.10
            ax.text((x1+x2)/2,y1+dy,lab,fontsize=7.9,ha='center',va='bottom',color=col,zorder=2)
        else:
            off=0.16 if x2>x1 else -0.16
            ax.text((x1+x2)/2+off,(y1+y2)/2,lab,fontsize=7.9,ha='center',va='center',color=col,
                    bbox=dict(fc='white',ec='none',pad=0.6),zorder=2)

for n in nodes:
    i=n['id']; x,y=pos[i]; st=n['status']
    if st=='tour':
        w,h=1.02,0.46
        ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.02,rounding_size=0.08',
                                    fc='#ffffff',ec='#111111',lw=1.5,zorder=3))
        ax.text(x,y,f"l = {n['len']}",fontsize=7.9,ha='center',va='center',zorder=4,fontweight='bold')
    else:
        if st=='pruned': fc,ec,tc='#ececec','#8a8a8a','#606060'
        elif st=='infeasible': fc,ec,tc='#f7f7f7','#bdbdbd','#a0a0a0'
        else: fc,ec,tc='#ffffff','#111111','#000000'
        ax.add_patch(Circle((x,y),R,fc=fc,ec=ec,lw=1.15,zorder=3))
        txt='∞' if st=='infeasible' else f"{n['bound']}"
        ax.text(x,y,txt,fontsize=8.6,ha='center',va='center',zorder=4,color=tc)
        if st in ('pruned','infeasible'):
            ax.plot([x-R*0.62,x+R*0.62],[y-R*0.62,y+R*0.62],color='#bdbdbd',lw=0.8,zorder=4)
            ax.plot([x-R*0.62,x+R*0.62],[y+R*0.62,y-R*0.62],color='#bdbdbd',lw=0.8,zorder=4)
    ax.text(x,y-R-0.135,f"Q{i}",fontsize=6.6,ha='center',va='center',color='#555555',zorder=4)

ax.text(-0.5,1.45,'q̂ — оценка снизу; Q₀ — исходная (приведённая) матрица',fontsize=7.0,ha='left',va='center',color='#333333')
# annotations
ax.annotate('замыкается подцикл\n7→3→9→7',xy=(9,0),xytext=(9.62,0.55),fontsize=7.0,ha='center',
            arrowprops=dict(arrowstyle='-',lw=0.5,color='#999999'),color='#777777')
ax.text(10.0,-3.12,'первая допустимая\nоценка сверху',fontsize=7.0,ha='center',va='top',color='#333333')
ax.text(10.0,-1.45,'оптимальный контур',fontsize=7.0,ha='center',va='top',color='#333333')

handles=[Line2D([0],[0],color='#111',lw=1.0,label='дуга включается в контур'),
         Line2D([0],[0],color='#b03030',lw=1.0,ls=(0,(2.6,1.8)),label='дуга запрещается'),
         Line2D([0],[0],marker='o',color='w',markerfacecolor='white',markeredgecolor='k',markersize=6,label='подзадача и её оценка q̂'),
         Line2D([0],[0],marker='o',color='w',markerfacecolor='#ececec',markeredgecolor='#8a8a8a',markersize=6,label='ветвь отсечена (q̂ ≥ 21)'),
         Line2D([0],[0],marker='s',color='w',markerfacecolor='white',markeredgecolor='k',markersize=7,label='найденный гамильтонов контур')]
ax.legend(handles=handles, loc='lower left', bbox_to_anchor=(-0.02,-0.02), ncol=3, fontsize=7.0, frameon=False)
plt.tight_layout()
plt.savefig(os.path.join(HERE,'tree.png'),dpi=300,bbox_inches='tight',facecolor='white')
print('saved')
