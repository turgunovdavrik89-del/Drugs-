import json, io, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch
from PIL import Image
from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D
plt.rcParams['font.family']=['Liberation Serif','DejaVu Serif']
A=json.load(open('adme.json'))

def mol_img(smi,w=600,h=450,notes=None,bw=True,lw=2.4,fs=0.7):
    m=Chem.MolFromSmiles(smi); rdDepictor.SetPreferCoordGen(True); rdDepictor.Compute2DCoords(m)
    d=rdMolDraw2D.MolDraw2DCairo(w,h); o=d.drawOptions()
    o.bondLineWidth=lw; o.baseFontSize=fs; o.padding=0.1; o.useBWAtomPalette() if bw else None
    o.clearBackground=False
    if notes:
        for i,t in notes.items(): m.GetAtomWithIdx(i).SetProp('atomNote',t)
        o.annotationFontScale=0.8
    d.DrawMolecule(m); d.FinishDrawing()
    return Image.open(io.BytesIO(d.GetDrawingText())).convert('RGBA'), m

# ---------- Scheme 1
im1,_=mol_img('COC(=O)c1c(N)cnn1C',620,460)
imL,_=mol_img('O=C1CCCN1',420,460)
im2,_=mol_img('Cn1ncc2nc3CCCn3c(=O)c12',700,460)
fig=plt.figure(figsize=(7.4,1.75),dpi=300); ax=fig.add_axes([0,0,1,1]); ax.axis('off'); ax.set_xlim(0,7.4); ax.set_ylim(0.05,1.8)
def put(im,x,y,w): 
    h=w*im.size[1]/im.size[0]; ax.imshow(im,extent=(x,x+w,y,y+h),zorder=2); 
put(im1,0.05,0.3,1.9); put(imL,2.2,0.3,1.15); put(im2,5.05,0.3,2.2)
ax.text(1.0,0.3,'1',ha='center',va='top',fontsize=11,fontweight='bold')
ax.text(2.78,0.3,'pyrrolidin-2-one',ha='center',va='top',fontsize=9.5)
ax.text(6.15,0.3,'2',ha='center',va='top',fontsize=11,fontweight='bold')
ax.text(2.07,1.0,'+',ha='center',va='center',fontsize=18)
ax.add_patch(FancyArrowPatch((3.55,1.0),(5.0,1.0),arrowstyle='-|>',mutation_scale=10,lw=1.4,color='k'))
ax.text(4.27,1.1,'(i)',ha='center',va='bottom',fontsize=10.5)
ax.text(4.27,0.9,'– MeOH',ha='center',va='top',fontsize=9.5)
fig.savefig('fig_scheme.png',transparent=False,facecolor='white'); plt.close(fig)


# ---------- Fig 2: numbering + shifts
notes={1:'1',2:'2',3:'3',4:'3a',5:'4',6:'4a',7:'5',8:'6',9:'7',10:'8',11:'9',13:'9a'}
imn,_=mol_img(smi:='Cn1ncc2nc3CCCn3c(=O)c12',760,520,notes=notes,lw=2.6,fs=0.75)
fig=plt.figure(figsize=(3.3,2.4),dpi=300); ax=fig.add_axes([0,0,1,1]); ax.axis('off'); ax.imshow(imn); 
fig.savefig('fig_num.png',facecolor='white'); plt.close(fig)
from PIL import ImageChops
_i=Image.open('fig_num.png').convert('RGB'); _bb=ImageChops.difference(_i,Image.new('RGB',_i.size,(255,255,255))).getbbox(); _i.crop((max(_bb[0]-20,0),max(_bb[1]-20,0),_bb[2]+20,_bb[3]+20)).save('fig_num.png')

# ---------- Fig 3: ADME radar + property windows
col2,col1='#0f9d8f','#e8892b'
axes_def=[('LIPO\n(WLOGP)',-2,7,-0.7,5.0,'logp'),('SIZE\n(MW)',100,600,150,500,'mw'),('POLAR\n(TPSA)',0,160,20,130,'tpsa'),
          ('INSOLU\n(–logS ESOL)',-1,8,-1,6,'nlogS'),('INSATU\n(Fsp³)',0,1,0.25,1.0,'fsp3'),('FLEX\n(RotB)',0,12,0,9,'rb')]
for k in A: A[k]['nlogS']=-A[k]['logS']
n=len(axes_def); ang=np.linspace(0,2*np.pi,n,endpoint=False)+np.pi/2
def r(v,a,b): return min(max((v-a)/(b-a),0),1.0)
fig=plt.figure(figsize=(7.4,3.5),dpi=300)
ax=fig.add_axes([0.08,0.17,0.34,0.62],polar=True)
ax.set_theta_offset(0); ax.set_ylim(0,1); ax.set_thetalim(0,2*np.pi); ax.set_yticks([]); ax.set_xticks(ang); ax.set_xticklabels([d[0] for d in axes_def],fontsize=9.6); ax.set_thetalim(0,2*np.pi)
ax.spines['polar'].set_color('#cbd5e1'); ax.grid(color='#e2e8f0',lw=0.7)
rin=[r(d[3],d[1],d[2]) for d in axes_def]; rout=[r(d[4],d[1],d[2]) for d in axes_def]
th=np.append(ang,ang[0])
ax.fill(th,np.append(rout,rout[0]),color='#fbcfe8',alpha=.65,zorder=1,lw=0)
ax.fill(th,np.append(rin,rin[0]),color='white',zorder=2,lw=0)
ax.plot(th,np.append(rout,rout[0]),color='#f472b6',lw=.8,zorder=3); ax.plot(th,np.append(rin,rin[0]),color='#f472b6',lw=.8,zorder=3)
for key,c,lab in (('1',col1,'1'),('2',col2,'2')):
    vals=[r(A[key][d[5]],d[1],d[2]) for d in axes_def]; v=np.append(vals,vals[0])
    ax.plot(th,v,color=c,lw=2,zorder=5,label=f'Compound {lab}'); ax.fill(th,v,color=c,alpha=.22,zorder=4)
ax.legend(loc='upper center',bbox_to_anchor=(0.5,-0.16),ncol=2,frameon=False,fontsize=9.6)
fig.text(0.25,0.955,'Bioavailability radar (pink = optimal range)',fontsize=10.4,ha='center')
fig.text(0.015,0.94,'(a)',fontsize=12,fontweight='bold')
# panel b
bx=fig.add_axes([0.62,0.12,0.30,0.72]); 
rows=[('MW, Da',150,500,0,600,'mw',1),('WLOGP',-0.7,5.0,-2,7,'logp',1),('TPSA, Å²',20,130,0,160,'tpsa',1),
      ('H-bond donors',0,5,0,8,'hbd',1),('H-bond acceptors',0,10,0,14,'hba',1),('Rotatable bonds',0,9,0,12,'rb',1)]
for i,(lab,lo,hi,a,b,key,_) in enumerate(rows):
    y=len(rows)-1-i
    bx.barh(y,1,left=0,height=.5,color='#f1f5f9'); 
    bx.barh(y,(hi-lo)/(b-a),left=(lo-a)/(b-a),height=.5,color='#fbcfe8')
    for k,c,dy in (('1',col1,.12),('2',col2,-.12)):
        bx.plot([(A[k][key]-a)/(b-a)],[y+dy],'o',ms=5.5,color=c,mec='white',mew=.7,zorder=5)
    bx.text(-0.04,y,lab,ha='right',va='center',fontsize=9.6)
    bx.text(1.02,y,f'{lo:g}–{hi:g}'.replace('-','−'),ha='left',va='center',fontsize=8.6,color='#64748b')
bx.set_xlim(-0.03,1); bx.set_ylim(-.6,len(rows)-.4); bx.axis('off')
fig.text(0.77,0.955,'Property values vs. drug-like windows',fontsize=10.4,ha='center')
fig.text(0.50,0.94,'(b)',fontsize=12,fontweight='bold')
fig.savefig('fig_adme.png',facecolor='white'); plt.close(fig)
print('ok')
