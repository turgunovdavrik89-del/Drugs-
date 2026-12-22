import os,sys,json
from rdkit import Chem, RDConfig
from rdkit.Chem import Descriptors, Crippen, QED, rdMolDescriptors as rd
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams
sys.path.append(os.path.join(RDConfig.RDContribDir,'SA_Score')); import sascorer
cmp={'1':'COC(=O)c1c(N)cnn1C','2':'COC(=O)c1c(/N=C/c2ccc(Cl)cc2)cnn1C','3':'Cn1ncc2nc3CCCn3c(=O)c12'}
def cat(n):
    p=FilterCatalogParams(); p.AddCatalog(getattr(FilterCatalogParams.FilterCatalogs,n)); return FilterCatalog(p)
pains,brenk=cat('PAINS'),cat('BRENK'); out={}
for k,s in cmp.items():
    m=Chem.MolFromSmiles(s); mh=Chem.AddHs(m)
    mw=Descriptors.MolWt(m); logp=Crippen.MolLogP(m); mr=Crippen.MolMR(m); tpsa=rd.CalcTPSA(m)
    rb=rd.CalcNumRotatableBonds(m); fsp3=rd.CalcFractionCSP3(m)
    hba=sum(1 for a in m.GetAtoms() if a.GetSymbol() in 'NO'); hbd=rd.CalcNumHBD(m)
    arom=sum(1 for a in m.GetAtoms() if a.GetIsAromatic()); heavy=m.GetNumHeavyAtoms()
    esol=0.16-0.63*logp-0.0062*mw+0.066*rb-0.74*(arom/heavy)
    nC=sum(1 for a in m.GetAtoms() if a.GetSymbol()=='C'); nHet=sum(1 for a in m.GetAtoms() if a.GetSymbol() not in ('C','H'))
    atoms=mh.GetNumAtoms(); rings=rd.CalcNumRings(m)
    viol=dict(
      lipinski=sum([mw>500,logp>5,hba>10,hbd>5]),
      ghose=sum([not 160<=mw<=480, not -0.4<=logp<=5.6, not 40<=mr<=130, not 20<=atoms<=70]),
      veber=sum([rb>10,tpsa>140]),
      egan=sum([logp>5.88,tpsa>131.6]),
      muegge=sum([not 200<=mw<=600, not -2<=logp<=5, tpsa>150, rings>7, nC<=4, nHet<=1, rb>15, hba>10, hbd>5]))
    ghose_why=[w for w,c in (('MW',not 160<=mw<=480),('WLOGP',not -0.4<=logp<=5.6),('MR',not 40<=mr<=130),('atoms',not 20<=atoms<=70)) if c]
    out[k]=dict(formula=rd.CalcMolFormula(m),mw=mw,logp=logp,mr=mr,tpsa=tpsa,rb=rb,fsp3=fsp3,hba=hba,hbd=hbd,heavy=heavy,atoms=atoms,rings=rings,
      logS=esol,qed=QED.qed(m),sa=sascorer.calculateScore(m),pains=len(pains.GetMatches(m)),
      brenk=[e.GetDescription() for e in brenk.GetMatches(m)],viol=viol,ghose_why=ghose_why)
    print(k,json.dumps({a:b for a,b in out[k].items()}))
json.dump(out,open('adme3.json','w'),indent=1)
