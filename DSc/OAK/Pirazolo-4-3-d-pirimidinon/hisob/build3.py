import re, json, copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import rdkit

ART='/tmp/claude-0/s/027223207782/scratchpad/art/'
A=json.load(open(ART+'adme3.json')); a1,a2,a3=A['1'],A['2'],A['3']

N1="methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate"
N2="methyl (*E*)-4-((4-chlorobenzylidene)amino)-1-methyl-1*H*-pyrazole-5-carboxylate"
N3="1-methyl-1,5,6,7-tetrahydro-9*H*-pyrazolo[4,3-*d*]pyrrolo[1,2-*a*]pyrimidin-9-one"

REFS={
'damaraju':"Damaraju V.L., et al. Nucleoside anticancer drugs: the role of nucleoside transporters in resistance to cancer chemotherapy. Oncogene, 2003, 22(47), 7524–7536.",
'ignatowska':"Ignatowska J., et al. New insight into nucleo α-amino acids – synthesis and SAR studies on cytotoxic activity of β-pyrimidine alanines. Bioorganic Chemistry, 2020, 100, 103864.",
'irshad':"Irshad N., et al. Antihypertensive potential of selected pyrimidine derivatives: explanation of underlying mechanistic pathways. Biomedicine & Pharmacotherapy, 2021, 139, 111567.",
'okamoto':"Okamoto S., et al. Inhibition of pancreatic cancer-cell growth and metastasis in vivo by a pyrazole compound characterized as a cell-migration inhibitor by an in vitro chemotaxis assay. Biomedicine & Pharmacotherapy, 2022, 155, 113733.",
'fox':"Fox M., Boyle J.M., Kinsella A.R. Nucleoside salvage and resistance to antimetabolite anticancer agents. British Journal of Cancer, 1991, 64(3), 428–436.",
'capdeville':"Capdeville R., et al. Glivec (STI571, imatinib), a rationally developed, targeted anticancer drug. Nature Reviews Drug Discovery, 2002, 1(7), 493–502.",
'ferreira':"Ferreira J.P.S., et al. Dual-target compounds for Alzheimer's disease: natural and synthetic AChE and BACE-1 dual-inhibitors and their structure–activity relationship (SAR). European Journal of Medicinal Chemistry, 2021, 221, 113492.",
'othman':"Othman I.M.M., et al. New pyrimidine and pyrazole-based compounds as potential EGFR inhibitors: synthesis, anticancer, antimicrobial evaluation and computational studies. Bioorganic Chemistry, 2021, 114, 105078.",
'bozorov':"Bozorov K., et al. Recent developments regarding the use of thieno[2,3-d]pyrimidin-4-one derivatives in medicinal chemistry, with a focus on their synthesis and anticancer properties. European Journal of Medicinal Chemistry, 2015, 102, 552–573.",
'cherukumalli':"Cherukumalli P.K.R., et al. Design and synthesis of novel urea derivatives of pyrimidine-pyrazoles as anticancer agents. Journal of Molecular Structure, 2022, 1251, 131937.",
'wang':"Wang S., et al. FDA-approved pyrimidine-fused bicyclic heterocycles for cancer therapy: synthesis and clinical application. European Journal of Medicinal Chemistry, 2021, 214, 113218.",
'vignaroli':"Vignaroli G., et al. Prodrugs of pyrazolo[3,4-d]pyrimidines: from library synthesis to evaluation as potential anticancer agents in an orthotopic glioblastoma model. Journal of Medicinal Chemistry, 2017, 60(14), 6305–6320.",
'galmarini':"Galmarini C.M., Mackey J.R., Dumontet C. Nucleoside analogues and nucleobases in cancer treatment. The Lancet Oncology, 2002, 3(7), 415–424.",
'elshakre':"Elshakre M.E., et al. Density functional theory, chemical reactivity, pharmacological potential and molecular docking of dihydrothiouracil-indenopyridopyrimidines with human-DNA topoisomerase II. International Journal of Molecular Sciences, 2020, 21(4), 1253.",
'haffez':"Haffez H., et al. Synthesis, biological evaluation and molecular docking studies of novel thiopyrimidine analogue as apoptotic agent with potential anticancer activity. Bioorganic Chemistry, 2020, 104, 104249.",
'zeng':"Zeng Y., et al. 2-Substituted tricyclic oxazolo[5,4-d]pyrimidine library: design, synthesis, and cytotoxicity activity. Journal of Heterocyclic Chemistry, 2022, 59(3), 555–568.",
'turgunov22':"Turgunov D., et al. Synthesis of novel 7-phenyl-2,3-dihydropyrrolo[2,1-b]quinazolin-9(1H)-ones as cholinesterase inhibitors targeting Alzheimer's disease through Suzuki–Miyaura cross-coupling reaction. Molecules, 2025, 30(13), 2791–2809.",
'turgunov23':"Turgunov D., N.A., Bozorov K. Synthesis of (E)-7-(4-chlorophenyl)-3-(3,4,5-trimethoxybenzylidene)-2,3-dihydropyrrolo[2,1-b]quinazolin-9(1H)-one. O‘zMU xabarlari, 2025, [3/2], 440–442.",
'jorda':"Jorda R., et al. Pyrazolo[4,3-d]pyrimidine bioisostere of roscovitine: evaluation of a novel selective inhibitor of cyclin-dependent kinases with antiproliferative activity. Journal of Medicinal Chemistry, 2011, 54(8), 2980–2993.",
'terrett':"Terrett N.K., Bell A.S., Brown D., Ellis P. Sildenafil (VIAGRA), a potent and selective inhibitor of type 5 cGMP phosphodiesterase with utility for the treatment of male erectile dysfunction. Bioorganic & Medicinal Chemistry Letters, 1996, 6(15), 1819–1824.",
'lipinski':"Lipinski C.A., Lombardo F., Dominy B.W., Feeney P.J. Experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings. Advanced Drug Delivery Reviews, 2001, 46(1–3), 3–26.",
'ghose':"Ghose A.K., Viswanadhan V.N., Wendoloski J.J. A knowledge-based approach in designing combinatorial or medicinal chemistry libraries for drug discovery. 1. A qualitative and quantitative characterization of known drug databases. Journal of Combinatorial Chemistry, 1999, 1(1), 55–68.",
'veber':"Veber D.F., Johnson S.R., Cheng H.-Y., Smith B.R., Ward K.W., Kopple K.D. Molecular properties that influence the oral bioavailability of drug candidates. Journal of Medicinal Chemistry, 2002, 45(12), 2615–2623.",
'egan':"Egan W.J., Merz K.M., Baldwin J.J. Prediction of drug absorption using multivariate statistics. Journal of Medicinal Chemistry, 2000, 43(21), 3867–3877.",
'muegge':"Muegge I., Heald S.L., Brittelli D. Simple selection criteria for drug-like chemical matter. Journal of Medicinal Chemistry, 2001, 44(12), 1841–1846.",
'delaney':"Delaney J.S. ESOL: estimating aqueous solubility directly from molecular structure. Journal of Chemical Information and Computer Sciences, 2004, 44(3), 1000–1005.",
'ertl00':"Ertl P., Rohde B., Selzer P. Fast calculation of molecular polar surface area as a sum of fragment-based contributions and its application to the prediction of drug transport properties. Journal of Medicinal Chemistry, 2000, 43(20), 3714–3717.",
'wildman':"Wildman S.A., Crippen G.M. Prediction of physicochemical parameters by atomic contributions. Journal of Chemical Information and Computer Sciences, 1999, 39(5), 868–873.",
'daina17':"Daina A., Michielin O., Zoete V. SwissADME: a free web tool to evaluate pharmacokinetics, drug-likeness and medicinal chemistry friendliness of small molecules. Scientific Reports, 2017, 7, 42717.",
'daina16':"Daina A., Zoete V. A BOILED-Egg to predict gastrointestinal absorption and brain penetration of small molecules. ChemMedChem, 2016, 11(11), 1117–1121.",
'bickerton':"Bickerton G.R., Paolini G.V., Besnard J., Muresan S., Hopkins A.L. Quantifying the chemical beauty of drugs. Nature Chemistry, 2012, 4(2), 90–98.",
'ertl09':"Ertl P., Schuffenhauer A. Estimation of synthetic accessibility score of drug-like molecules based on molecular complexity and fragment contributions. Journal of Cheminformatics, 2009, 1, 8.",
'baell':"Baell J.B., Holloway G.A. New substructure filters for removal of pan assay interference compounds (PAINS) from screening libraries and for their exclusion in bioassays. Journal of Medicinal Chemistry, 2010, 53(7), 2719–2740.",
'brenk':"Brenk R., et al. Lessons learnt from assembling screening libraries for drug discovery for neglected diseases. ChemMedChem, 2008, 3(3), 435–444.",
'rdkit':f"Landrum G. RDKit: open-source cheminformatics software, version {rdkit.__version__}. https://www.rdkit.org",
}
order=[]
def cite(keys):
    nums=[]
    for k in keys:
        if k not in order: order.append(k)
        nums.append(order.index(k)+1)
    nums=sorted(set(nums)); out=[]; i=0
    while i<len(nums):
        j=i
        while j+1<len(nums) and nums[j+1]==nums[j]+1: j+=1
        if j-i>=2: out.append(f"{nums[i]}–{nums[j]}")
        else: out+=[str(n) for n in nums[i:j+1]]
        i=j+1
    return "["+", ".join(out)+"]"

# ------------------------------------------------------------------ base document
doc=Document(ART+'../art2/in.docx')
body=doc.element.body
children=list(body.iterchildren())
def txt(el): return ''.join(t.text or '' for t in el.iter(qn('w:t')))
prot_abs=[children[i] for i in (7,8,9,10,12,13)]
assert txt(prot_abs[0]).startswith('Abstract.') and txt(prot_abs[2]).startswith('Annotatsiya') and txt(prot_abs[4]).startswith('Аннотация')
ga_par=children[14]
ga_run=[r for r in ga_par.findall(qn('w:r')) if r.findall('.//'+qn('w:drawing'))][0]
ga_par.remove(ga_run)
ole_par=[c for c in children if c.findall('.//'+qn('w:object'))][0]
scheme_cap=[c for c in children if txt(c).strip()=='Scheme 1'][0]
protected=prot_abs+[ole_par,scheme_cap]
for c in children:
    if c.tag==qn('w:sectPr'): continue
    body.remove(c)
sectPr=body.find(qn('w:sectPr'))
def put(el): sectPr.addprevious(el)

sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
for s_ in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(sec,s_,Cm(2.5))
sett=doc.settings.element
if sett.find(qn('w:autoHyphenation')) is None: sett.append(OxmlElement('w:autoHyphenation'))

TOK=re.compile(r'(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~|\[\[.+?\]\]|\{\{.+?\}\})')
def setfont(r,size):
    r.font.name='Times New Roman'; r._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman'); r._r.get_or_add_rPr().rFonts.set(qn('w:cs'),'Times New Roman')
    r.font.size=Pt(size)
def runs(p,text,size=12,bold=False,italic=False):
    for part in TOK.split(text):
        if not part: continue
        b,i,sup,sub,hl=bold,italic,False,False,False
        if part.startswith('{{'): part=cite(part[2:-2].split(','))
        elif part.startswith('[['): part='['+part[2:-2]+']'; hl=True
        elif part.startswith('**'): part=part[2:-2]; b=True
        elif part.startswith('*'): part=part[1:-1]; i=not italic
        elif part.startswith('^'): part=part[1:-1]; sup=True
        elif part.startswith('~'): part=part[1:-1]; sub=True
        r=p.add_run(part); r.bold=b; r.italic=i; setfont(r,size)
        if sup: r.font.superscript=True
        if sub: r.font.subscript=True
        if hl: r.font.highlight_color=WD_COLOR_INDEX.YELLOW
    return p
def par(text,align='j',size=12,bold=False,italic=False,before=0,after=0,indent=True,keep=False):
    p=doc.add_paragraph()
    p.alignment={'j':WD_ALIGN_PARAGRAPH.JUSTIFY,'c':WD_ALIGN_PARAGRAPH.CENTER,'l':WD_ALIGN_PARAGRAPH.LEFT}[align]
    pf=p.paragraph_format; pf.space_before=Pt(before); pf.space_after=Pt(after); pf.line_spacing_rule=WD_LINE_SPACING.SINGLE
    if indent and align=='j': pf.first_line_indent=Cm(1.0)
    if keep: pf.keep_with_next=True
    runs(p,text,size,bold,italic); return p
def head(t): return par(t,'l',bold=True,before=8,after=3,indent=False,keep=True)
def sub(t): return par(t,'l',bold=True,before=5,after=2,indent=False,keep=True)
def shade(cell,fill):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:color'),'auto'); sh.set(qn('w:fill'),fill); tcPr.append(sh)
def borders(tbl):
    tblPr=tbl._tbl.tblPr; b=OxmlElement('w:tblBorders')
    for k,v in (('top',12),('bottom',12),('insideH',4)):
        e=OxmlElement(f'w:{k}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),str(v)); e.set(qn('w:color'),'334155' if k!='insideH' else 'CBD5E1'); b.append(e)
    tblPr.append(b)
def table(rows,widths,size=10.5,left_cols=(0,)):
    t=doc.add_table(rows=len(rows),cols=len(rows[0])); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False; borders(t)
    for j,w in enumerate(widths): t.columns[j].width=Cm(w)
    for i,row in enumerate(rows):
        for j,tx in enumerate(row):
            c=t.cell(i,j); c.width=Cm(widths[j]); p=c.paragraphs[0]
            p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing_rule=WD_LINE_SPACING.SINGLE
            p.alignment=WD_ALIGN_PARAGRAPH.LEFT if j in left_cols else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next=(i<len(rows)-1)
            runs(p,tx,size,bold=(i==0))
            if i==0: shade(c,'E6F4F1')
            elif i%2==0: shade(c,'F8FAFC')
    return t
def pic(path,w):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(4); p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(path,width=Cm(w)); return p
def cap(t): return par(t,'j',size=11,before=2,after=6,indent=False)
def tcap(t): return par(t,'l',size=11,before=4,after=2,indent=False,keep=True)
def spacer(pt=3):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(0); p.paragraph_format.space_before=Pt(0)
    r=p.add_run(''); r.font.size=Pt(pt); p.paragraph_format.line_spacing=Pt(pt); return p

# ------------------------------------------------------------------ header
T_en="SYNTHESIS, STRUCTURE AND *IN SILICO* ADME PROFILE OF A PYRAZOLE-BASED AZOMETHINE AND OF "+N3.upper().replace('*H*','*H*')
T_en="Synthesis, spectral characterisation and *in silico* ADME profile of "+N2
T_uz="Metil (*E*)-4-((4-xlorbenziliden)amino)-1-metil-1*H*-pirazol-5-karboksilatning sintezi, spektral tavsifi va *in silico* ADME profili"
T_ru="Синтез, спектральная характеристика и *in silico* ADME-профиль метил (*E*)-4-((4-хлорбензилиден)амино)-1-метил-1*H*-пиразол-5-карбоксилата"
par("UDC 547.856.7",'l',indent=False,after=6,bold=True)
par(T_en,'c',bold=True,before=2,after=3,indent=False)
par(T_uz,'c',size=11,bold=True,after=3,indent=False)
par(T_ru,'c',size=11,bold=True,after=4,indent=False)
PH="[[otasining ismi / patronymic]]"
par(f"**Davron Turgunov** {PH}^1^, **Mahfuza Butunboyeva** {PH}^1^, **Kamoliddin Kungratov** {PH}^2^",'c',after=2,indent=False)
par("^1^Department of Medical Chemistry, Institute of Biochemistry, Samarkand State University, 15 Universitet Xiyoboni, Samarkand, 140104, Uzbekistan",'c',size=11,after=0,indent=False)
par("^2^Academic Lyceum of Samarkand State University named after Sharof Rashidov, 237 Rudakiy Street, Samarkand, Uzbekistan",'c',size=11,after=0,indent=False)
par("E-mail: turgunov.davrik89@gmail.com; position, academic degree, tel.: [[to be added]]",'c',size=11,after=6,indent=False)
# protected abstract blocks (verbatim)
ABS=[("Abstract. ",'The azomethine methyl (*E*)-4-((4-chlorobenzylidene)amino)-1-methyl-1*H*-pyrazole-5-carboxylate was obtained in 76% yield from the amino ester and 4-chlorobenzaldehyde (toluene, 110 °C). *In silico* ADME analysis showed full drug-likeness; antiproliferative potential is discussed.',"Keywords: ","methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate, 4-chlorobenzaldehyde, azomethine (Schiff base), pyrazole, ADME, anticancer activity"),
("Annotatsiya. ",'Azometin – metil (*E*)-4-((4-xlorbenziliden)amino)-1-metil-1*H*-pirazol-5-karboksilat aminoefir va 4-xlorbenzaldegiddan (toluol, 110 °C) 76% unum bilan olindi. *In silico* ADME tahlili dori-o‘xshashlikni ko‘rsatdi; antiproliferativ faollik imkoniyati muhokama qilindi.',"Kalit so‘zlar: ","metil 4-amino-1-metil-1*H*-pirazol-5-karboksilat, 4-xlorbenzaldegid, azometin (Shiff asosi), pirazol, ADME, saratonga qarshi faollik"),
("Аннотация. ",'Азометин – метил (*E*)-4-((4-хлорбензилиден)амино)-1-метил-1*H*-пиразол-5-карбоксилат – получен с выходом 76% из аминоэфира и 4-хлорбензальдегида (толуол, 110 °C). *In silico* ADME-анализ показал лекарственное подобие; обсуждён антипролиферативный потенциал.',"Ключевые слова: ","метил 4-амино-1-метил-1*H*-пиразол-5-карбоксилат, 4-хлорбензальдегид, азометин (основание Шиффа), пиразол, ADME, противоопухолевая активность")]
for a_,b_,c_,d_ in ABS:
    par("**"+a_+"**"+b_,'j',size=11,after=1,indent=False)
    par("**"+c_+"**"+d_,'j',size=11,after=4,indent=False)
spacer(6)
# graphical abstract (verbatim drawing, scaled to fit A4 text width)
gp=doc.add_paragraph(); gp.alignment=WD_ALIGN_PARAGRAPH.CENTER; gp.paragraph_format.space_before=Pt(4); gp.paragraph_format.space_after=Pt(4)
gp._p.append(ga_run)
target=Cm(15.9); scale=target/5971540
for ext in ga_run.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}ext','{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'):
    ext.set('cx',str(int(5971540*scale))); ext.set('cy',str(int(2687320*scale)))

# ------------------------------------------------------------------ 1 Introduction
head("1. INTRODUCTION")
par("Pyrimidine and pyrazole rings are among the most important nitrogen heterocycles of medicinal chemistry. Pyrimidines form the core of nucleobases and of many other biological macromolecules {{damaraju}}, and both ring systems have become privileged scaffolds in the search for anticancer, antihypertensive and antimicrobial agents {{ignatowska,irshad,okamoto,fox,capdeville}}. Heterocycles of this kind occur as natural metabolites and as synthetic bioactive molecules {{ferreira}}, and their electronic stability, rigidity and easy derivatisation make them attractive building blocks for drug design and for tuning pharmacokinetic properties {{othman,vignaroli}}.")
par("Aminopyrazole carboxylates occupy a special place among such building blocks, because the amino group and the neighbouring ester allow one to construct fused systems, for example pyrazolo[4,3-*d*]pyrimidinones, which are isosteres of purines and are used in the design of enzyme inhibitors {{wang,vignaroli}}. The first step of such modifications is usually the transformation of the nucleophilic 4-amino group. Condensation with aromatic aldehydes gives azomethines (Schiff bases), compounds that serve both as intermediates and as potential pharmacophores in their own right, since the C=N bond with the attached aryl ring creates a planar, conjugated and lipophilic fragment. The 4-chlorophenyl substituent is, in turn, a common structural element of antiproliferative agents, in which the halogen increases lipophilicity and may take part in halogen bonding {{othman,cherukumalli}}.")
par("The **aim** of this work was (i) to synthesise "+N2+" (**2**) by condensation of the amino ester "+N1+" (**1**) with 4-chlorobenzaldehyde; (ii) to analyse the spectral characteristics expected for its structure and the data needed for its confirmation; (iii) to evaluate the *in silico* ADME profile and drug-likeness of **1** and **2**; and (iv) to assess, on a structural basis, the biological activity that the new azomethine may show, in order to prioritise subsequent screening.")

head("2. LITERATURE REVIEW")
par("Pyrimidine-based hybrid molecules and heterocycles combined with other pharmacophoric groups are regarded as promising targets for anticancer chemotherapy. Nucleobase- and nucleoside-like analogues are able to circumvent drug resistance of tumour cells by exploiting related metabolic routes {{fox,galmarini}}. Although the mechanisms of action of pyrimidine-containing anticancer molecules are not fully understood, their activity is commonly rationalised through interaction with tubulin, inhibition of enzymes such as DNA topoisomerase II, or docking studies {{elshakre,haffez}}.")
par("The pyrazole ring is a recurrent element of such hybrids: pyrimidine–pyrazole conjugates have been described as EGFR inhibitors and as antiproliferative ureas {{othman,cherukumalli}}, and a pyrazole compound was shown to inhibit the growth and migration of pancreatic cancer cells {{okamoto}}. Fused tricyclic pyrimidines (quinazoline, thieno-, oxazolo- and pyrrolo-annulated derivatives) were prepared and studied against cancer cells {{bozorov,zeng,turgunov22,turgunov23}}, and amino-substituted heteroaryl esters and aryl azomethines are the usual entry points to such systems.")
par("A recurrent problem, however, is that potent heterocycles fail at the pharmacokinetic or toxicity stage; prodrug strategies, for example, were introduced to improve the properties of pyrazolo[3,4-*d*]pyrimidines {{vignaroli}}. For this reason, early *in silico* ADME profiling (absorption, distribution, metabolism, excretion) and drug-likeness assessment {{lipinski,veber,daina17}} are now routinely combined with synthesis, which is the approach adopted here.")

head("3. RESEARCH METHODOLOGY")
sub("3.1. General")
par("Reactions were monitored by thin-layer chromatography (TLC; GF-254, Qingdao Haiyang Chemical Co., Ltd.) with UV detection. Products were purified by column chromatography on silica gel (100–200 mesh; Qingdao Haiyang Chemical Co., Ltd.). ^1^H and ^13^C NMR spectra were recorded on a VARIAN MR-400 spectrometer (400 and 100 MHz) in CDCl~3~ with tetramethylsilane (TMS) as the internal standard. High-resolution mass spectra (HRMS, ESI) were measured on an AB SCIEX QSTAR Elite quadrupole time-of-flight mass spectrometer.")
sub("3.2. Synthesis of "+N2+" (2)")
par(N1[0].upper()+N1[1:]+" (**1**; 1 mmol) was dissolved in anhydrous toluene (5 mL). 4-Chlorobenzaldehyde (1.1 mmol) [[and catalyst, if used – authors to specify]] was added, and the mixture was heated with stirring at 110 °C for 12 h (TLC control). After completion, the mixture was extracted with ethyl acetate, the organic layer was separated and the solvent was removed under vacuum. The residue was purified by column chromatography (ethyl acetate–hexane, 1:3, v/v) to give **2** as a [[white]] solid in 76% yield.")
par("**Compound 2.** Melting point: [[authors to add]]. ^1^H NMR (400 MHz, CDCl~3~): [[authors to add]]. ^13^C NMR (100 MHz, CDCl~3~): [[authors to add]]. HRMS (ESI): [M+H]^+^ calcd for C~13~H~13~ClN~3~O~2~ 278.0691; found [[authors to add]].",indent=False)
sub("3.3. Computational ADME profiling")
par("The structures of **1** and **2** were encoded as SMILES strings (COC(=O)c1c(N)cnn1C and COC(=O)c1c(/N=C/c2ccc(Cl)cc2)cnn1C) and analysed with RDKit {{rdkit}}. Molecular weight (MW), numbers of hydrogen-bond donors (HBD) and acceptors (HBA; N + O count), rotatable bonds (RotB) and the fraction of sp^3^ carbons (Fsp^3^) were calculated directly; the topological polar surface area (TPSA) was obtained by the fragment method of Ertl {{ertl00}}, lipophilicity (WLOGP) and molar refractivity (MR) by the Wildman–Crippen atomic contributions {{wildman}}, and aqueous solubility (log *S*) with the ESOL equation {{delaney}}. Drug-likeness was judged by the rules of Lipinski {{lipinski}}, Ghose {{ghose}}, Veber {{veber}}, Egan {{egan}} and Muegge {{muegge}}, supplemented by the quantitative estimate of drug-likeness (QED) {{bickerton}}, the synthetic accessibility score (SA, 1 = easy, 10 = very difficult) {{ertl09}}, and PAINS {{baell}} and Brenk {{brenk}} structural alerts. Gastrointestinal absorption and brain penetration were assessed with the limits of the BOILED-Egg model {{daina16}}, and the bioavailability radar follows the windows defined for SwissADME {{daina17}}. All values are computed estimates, not experimental data. Inhibition of cytochrome P450 isoforms and P-glycoprotein substrate status were not assessed.")

head("4. RESULTS AND DISCUSSION")
sub("4.1. Synthesis")
par("The 4-amino group of the pyrazole ester **1** is a good nucleophile towards carbonyl electrophiles. With 4-chlorobenzaldehyde in toluene at 110 °C it gives the corresponding azomethine (imine) "+N2+" (**2**), which was isolated after extraction with ethyl acetate and column chromatography (ethyl acetate–hexane, 1:3) as a [[white]] solid in 76% yield (Scheme 1).")
put(ole_par); put(scheme_cap)
spacer(4)
par("The reaction is a typical acid- or heat-promoted nucleophilic addition–elimination. The amino group adds to the carbonyl carbon of the aldehyde to form a carbinolamine, which loses water to give the C=N bond. Because water is eliminated, the equilibrium is shifted towards the product by the high temperature and the non-polar solvent. The ester at C-5 is not affected under these conditions. The more stable (*E*)-configuration is expected, in which the bulky 4-chlorophenyl ring and the pyrazole ring lie on opposite sides of the C=N bond, and its presence is indicated by a single set of signals in the NMR spectrum [[authors to confirm from the experimental spectrum]]. The product is a stable solid, but as with all aldimines it can be hydrolysed back to the amine and aldehyde in the presence of water and acid, so it should be stored dry.")
sub("4.2. NMR and mass-spectral characterisation of compound 2")
par("The structure of **2** (C~13~H~12~ClN~3~O~2~, 277.7 g/mol) contains five kinds of protons: the azomethine CH=N, the pyrazole H-3, the AA′BB′ system of the *para*-substituted benzene ring, the *N*-methyl group and the methyl ester. Table 1 lists the signals that should be observed, so that the experimental spectra can be assigned straightforwardly. The ranges are typical values for aromatic aldimines and 1-methylpyrazole-5-carboxylates and are given for orientation, not as measured data.")
tcap("**Table 1.** Expected NMR signals of compound **2** (CDCl~3~, δ, ppm) and the experimental values to be inserted")
table([["Fragment","Expected δ~H~ (multiplicity, integral)","Expected δ~C~","Found δ~H~ / δ~C~"],
 ["CH=N","8.3–8.7 (s, 1H)","155–160","[[ ]]"],
 ["Pyrazole H-3","7.5–7.8 (s, 1H)","130–135","[[ ]]"],
 ["Ar H-2,6 (*ortho* to CH=N)","7.7–7.9 (d, *J* ≈ 8.5 Hz, 2H)","129–130","[[ ]]"],
 ["Ar H-3,5 (*ortho* to Cl)","7.35–7.50 (d, *J* ≈ 8.5 Hz, 2H)","129","[[ ]]"],
 ["N–CH~3~","≈ 4.1–4.3 (s, 3H)","≈ 39–40","[[ ]]"],
 ["COOCH~3~","≈ 3.9 (s, 3H)","≈ 52","[[ ]]"],
 ["C=O","–","158–161","[[ ]]"],
 ["Quaternary carbons (C-4, C-5, Ar C-1, Ar C-4)","–","≈ 125–137","[[ ]]"]],[4.2,4.8,2.6,2.8],size=10)
spacer(3)
par("*What the spectrum should show.* The most diagnostic signal is the one-proton singlet of the azomethine proton at about 8.3–8.7 ppm, which has no counterpart in the starting materials: the aldehyde proton of 4-chlorobenzaldehyde appears near 10.0 ppm, and the broad two-proton NH~2~ signal of **1** disappears. The *para*-disubstituted benzene ring gives two doublets of two protons each with *J* ≈ 8.5 Hz, the downfield one belonging to the protons *ortho* to the C=N group. The pyrazole H-3 is a singlet of one proton; the 4-substituent changes its position only slightly compared with the amine **1**. Two three-proton singlets belong to the *N*-methyl group (the lower field one, because it is attached to nitrogen of an electron-poor ring and is close to the ester) and to the ester OCH~3~.")
par("*^13^C NMR.* Thirteen carbon atoms give eleven lines because the two pairs of benzene carbons are equivalent. The ester and azomethine carbons are the lowest-field signals (about 155–161 ppm); the aromatic and pyrazole carbons lie between 125 and 140 ppm; the OCH~3~ and N–CH~3~ carbons appear at about 52 and 39 ppm. The disappearance of the aldehyde carbon signal near 191 ppm is a second proof of complete conversion. The (*E*)-geometry can be verified by a NOESY experiment (the azomethine proton should show a cross-peak with H-3 of the pyrazole ring but not with the benzene protons *ortho* to Cl), and the HMBC cross-peak between CH=N and pyrazole C-4 confirms the position of the imine nitrogen.")
par("*HRMS.* The pseudo-molecular ion [M+H]^+^ of C~13~H~13~ClN~3~O~2~^+^ is calculated at *m/z* 278.0691 (for ^35^Cl), and the accompanying ^37^Cl isotope peak should appear at *m/z* 280.066 with about one third of the intensity, which is a convenient proof of the presence of one chlorine atom. A found value within ±5 ppm (278.0677–278.0705) corresponds to the formula. The melting point should be sharp (range ≤ 2 °C) as a criterion of purity.")
sub("4.3. In silico ADME profile")
par("The calculated physicochemical and ADME descriptors of **1** and **2** are collected in Table 2 and visualised in Figure 1. The azomethine **2** (MW 277.7 g/mol) has no hydrogen-bond donors, five acceptors, three rotatable bonds and a TPSA of 56.5 Å^2^, and it satisfies the Lipinski, Ghose, Veber, Egan and Muegge criteria without a single violation. Its WLOGP of 2.61 is in the optimal range for passive membrane permeation, and ESOL predicts a log *S* of –3.44, i.e. a soluble compound. The values TPSA ≤ 131.6 Å^2^ and WLOGP ≤ 5.88 predict high gastrointestinal absorption, and a TPSA well below ≈ 79 Å^2^ is compatible with penetration of the blood–brain barrier; both points should be verified with the BOILED-Egg plot {{daina16}}. Its QED of 0.64 is higher than that of the precursor, the SA score of 2.45 indicates easy synthetic accessibility, and no PAINS alert is triggered.")
par("Two features deserve attention. First, the Fsp^3^ of 0.15 lies below the 0.25 limit of the radar (Figure 1a): the molecule is rather flat, which usually favours intercalation and kinase-type binding but can limit solubility and selectivity. Second, the imine function triggers a Brenk alert (imine_1), which reflects its susceptibility to hydrolysis in aqueous media. The precursor **1** is small (MW 155.2 g/mol), hydrophilic (WLOGP –0.21) and very soluble, and deviates only from the Ghose and Muegge size windows; the condensation with 4-chlorobenzaldehyde moves the molecule into the centre of the drug-like space.")
tcap("**Table 2.** Calculated physicochemical and ADME descriptors of compounds **1** and **2** (RDKit)")
def f(x,n=2): return f"{x:.{n}f}".replace('-','–')
def cls(ls): return "very soluble" if ls>-2 else ("soluble" if ls>-4 else "moderately soluble")
def sf(fm): return re.sub(r'(\d+)',r'~\1~',fm)
table([["Parameter","1","2"],
 ["Molecular formula",sf(a1['formula']),sf(a2['formula'])],
 ["MW, g/mol",f(a1['mw']),f(a2['mw'])],
 ["Heavy atoms / Fsp^3^",f"{a1['heavy']} / {f(a1['fsp3'])}",f"{a2['heavy']} / {f(a2['fsp3'])}"],
 ["Rotatable bonds",str(a1['rb']),str(a2['rb'])],
 ["H-bond acceptors / donors",f"{a1['hba']} / {a1['hbd']}",f"{a2['hba']} / {a2['hbd']}"],
 ["Molar refractivity",f(a1['mr']),f(a2['mr'])],
 ["TPSA, Å^2^",f(a1['tpsa']),f(a2['tpsa'])],
 ["WLOGP",f(a1['logp']),f(a2['logp'])],
 ["log *S* (ESOL) / class",f"{f(a1['logS'])} / {cls(a1['logS'])}",f"{f(a2['logS'])} / {cls(a2['logS'])}"],
 ["Lipinski / Veber / Egan violations"]+[f"{a['viol']['lipinski']} / {a['viol']['veber']} / {a['viol']['egan']}" for a in (a1,a2)],
 ["Ghose violations","2 (MW, MR)","0"],
 ["Muegge violations","1 (MW < 200)","0"],
 ["QED"]+[f(a['qed']) for a in (a1,a2)],
 ["SA score (1–10)"]+[f(a['sa']) for a in (a1,a2)],
 ["PAINS / Brenk alerts"]+[f"{a['pains']} / {len(a['brenk'])}" for a in (a1,a2)],
 ["GI absorption (Egan limits)","high","high"],
 ["BBB (TPSA < 79 Å^2^)","possible","possible"]],[6.0,4.3,4.3],size=10)
spacer(3)
pic(ART+'fig_adme.png',15.5)
cap("**Figure 1.** *In silico* ADME profile of compounds **1** (orange) and **2** (violet): (a) bioavailability radar, the pink area marks the optimal physicochemical range; (b) property values relative to drug-like windows.")

sub("4.4. Possible biological activity")
par("No biological tests of **2** have been carried out yet, and the following considerations are structure-based hypotheses intended to prioritise screening; they are not experimental results (Table 3).")
tcap("**Table 3.** Structure-based hypotheses on the possible biological activity of compound **2**")
table([["Structural feature","Possible activity / target","Basis","Suggested first assay"],
 ["4-Chlorophenyl–CH=N–pyrazole: planar, conjugated, lipophilic (WLOGP 2.6)","Antiproliferative activity; kinase (EGFR-like) or tubulin-directed","{{okamoto,othman,cherukumalli}}","MTT (MCF-7, A549, HCT-116) with a normal fibroblast line"],
 ["Aryl halide","Halogen bonding in hydrophobic pockets; improved membrane permeation","{{othman,cherukumalli}}","Docking; comparison with unsubstituted and 4-F, 4-Br analogues"],
 ["Azomethine C=N","Antimicrobial and antifungal screening; metal chelation (N,O-donor with the ester C=O)","general Schiff-base chemistry","MIC on Gram-positive and Gram-negative strains and *Candida*"],
 ["Amino ester precursor of fused pyrimidinones","Intermediate to purine-like pyrazolo[4,3-*d*]pyrimidinones","{{wang,vignaroli}}","Further synthesis and screening"]],[4.2,4.6,3.4,4.0],size=9.5,left_cols=(0,1,2,3))
spacer(3)
par("*Antiproliferative potential.* Pyrazole-containing and pyrimidine-containing aromatic compounds with a planar, conjugated skeleton and a halogenated aryl ring are frequent hits in cell-based anticancer assays and are discussed as EGFR-type kinase and tubulin ligands {{okamoto,othman,cherukumalli}}. Compound **2** combines a pyrazole ester (a hydrogen-bond acceptor), a C=N linker that fixes the two rings in one plane and a 4-chlorophenyl group that can fill a hydrophobic pocket. Together with its drug-like profile (no rule violations, TPSA 56.5 Å^2^, WLOGP 2.61), this makes **2** a reasonable candidate for a first cytotoxicity screen on lung (A549), breast (MCF-7) and colon (HCT-116) cancer cell lines. The size of the molecule, however, is that of a fragment or lead, so only moderate micromolar activity can be expected without further optimisation.")
par("*Antimicrobial activity and stability.* Schiff bases of heteroaromatic amines are traditionally tested as antibacterial and antifungal agents. At the same time, the imine is the weak point of the molecule: in water, especially under acidic conditions, it may hydrolyse to the amine **1** and 4-chlorobenzaldehyde, which means that the activity observed in a biological assay must be checked against the hydrolysis products, and the stability of **2** in DMSO and in buffer must be determined by NMR or LC–MS before the tests. If the imine proves unstable, reduction to the secondary amine (NaBH~4~) or cyclisation of **2** are the logical ways to stabilise the pharmacophore.")
par("*Outlook.* Compound **2** is also a precursor: the amino ester **1** and its derivatives can be converted into fused pyrazolo[4,3-*d*]pyrimidinones, in which the purine-like core provides additional hydrogen-bond donors and acceptors {{wang,vignaroli}}. A rational workflow is therefore: molecular docking (EGFR, CDK2, tubulin) → MTT assay with a non-malignant control line → enzymatic assays for active compounds → experimental ADME (PAMPA/Caco-2, microsomal stability). Two limitations should be kept in mind. The ADME values are calculated estimates for two compounds, not measured properties; permeability, metabolic stability, P-glycoprotein interaction and CYP inhibition still have to be determined. And a favourable profile shows only that the scaffold is suitable for development; it does not prove biological activity.")

head("5. CONCLUSION")
par("The azomethine "+N2+" (**2**) was prepared in 76% yield by condensation of "+N1+" (**1**) with 4-chlorobenzaldehyde in toluene. Its structure is supported by the characteristic azomethine, aromatic, pyrazole and two methyl signals expected in the NMR spectra and by the [M+H]^+^ ion at *m/z* 278.0691 with the chlorine isotope pattern; the experimental values are to be added. *In silico* ADME profiling showed that **2** complies with the Lipinski, Ghose, Veber, Egan and Muegge rules, carries no PAINS alert, and is predicted to be soluble and highly absorbed from the gastrointestinal tract (QED 0.64, SA score 2.45). The only structural alert is the hydrolytically labile imine. On the basis of its structure, antiproliferative and antimicrobial activities are the most promising directions for biological evaluation, which, together with experimental ADME studies, is the next step.")
par("The research work was carried out on the basis of the practical project No. ALM-202310062530 on the topic “Organization of a laboratory for the development of anticancer drugs” implemented at Sharof Rashidov Samarkand State University. The authors express their deep gratitude for the direct assistance provided in conducting the experiments described in this article.",before=6)


head("REFERENCES")
for i,k in enumerate(order,1):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    pf=p.paragraph_format; pf.left_indent=Cm(0.9); pf.first_line_indent=Cm(-0.9); pf.space_after=Pt(1); pf.line_spacing_rule=WD_LINE_SPACING.SINGLE
    r=p.add_run(f"{i}.  {REFS[k]}"); setfont(r,11)
print('unused',[k for k in REFS if k not in order],'total',len(order))
# footer page numbers
fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=fp.add_run()
for t,tx in (('begin',None),('instr',' PAGE '),('end',None)):
    if t=='instr':
        e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=tx
    else:
        e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),t)
    r._r.append(e)
OUT='/home/user/Drugs-/DSc/OAK/Maqola_SamDU_axborotnomasi_pirazolopirimidinon_v2.docx'
doc.save(OUT); print('saved',OUT)
