import os,sys,json
from rdkit import Chem, RDConfig
from rdkit.Chem import Descriptors, Crippen, QED, rdMolDescriptors as rd, Lipinski
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams
sys.path.append(os.path.join(RDConfig.RDContribDir,'SA_Score'))
try:
    import sascorer; HAVE_SA=True
except Exception as e:
    HAVE_SA=False; print('no SA',e)
cmp={'1':'COC(=O)c1c(N)cnn1C','2':'Cn1ncc2nc3CCCn3c(=O)c12'}
def cat(n):
    p=FilterCatalogParams(); p.AddCatalog(getattr(FilterCatalogParams.FilterCatalogs,n)); return FilterCatalog(p)
pains,brenk=cat('PAINS'),cat('BRENK')
out={}
for k,s in cmp.items():
    m=Chem.MolFromSmiles(s); mh=Chem.AddHs(m)
    mw=Descriptors.MolWt(m); logp=Crippen.MolLogP(m); mr=Crippen.MolMR(m)
    tpsa=rd.CalcTPSA(m); rb=rd.CalcNumRotatableBonds(m); fsp3=rd.CalcFractionCSP3(m)
    hba=sum(1 for a in m.GetAtoms() if a.GetSymbol() in 'NO'); hbd=rd.CalcNumHBD(m)
    arom=sum(1 for a in m.GetAtoms() if a.GetIsAromatic()); heavy=m.GetNumHeavyAtoms()
    esol=0.16-0.63*logp-0.0062*mw+0.066*rb-0.74*(arom/heavy)
    d=dict(formula=rd.CalcMolFormula(m),mw=mw,exact=Descriptors.ExactMolWt(m),logp=logp,mr=mr,tpsa=tpsa,rb=rb,fsp3=fsp3,hba=hba,hbd=hbd,
      heavy=heavy,atoms=mh.GetNumAtoms(),arom=arom,rings=rd.CalcNumRings(m),logS=esol,qed=QED.qed(m),
      pains=len(pains.GetMatches(m)),brenk=[e.GetDescription() for e in brenk.GetMatches(m)])
    if HAVE_SA: d['sa']=sascorer.calculateScore(m)
    out[k]=d
    print(k,json.dumps(d,indent=0))
json.dump(out,open('adme.json','w'))
# imine reference expectations
m=Chem.MolFromSmiles('COC(=O)c1c(/N=C/c2ccc(Cl)cc2)cnn1C'); print('imine',rd.CalcMolFormula(m),Descriptors.ExactMolWt(m)+1.007276)
