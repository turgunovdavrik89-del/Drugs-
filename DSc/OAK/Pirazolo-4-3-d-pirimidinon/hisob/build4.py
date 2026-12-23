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
doc=Document('/tmp/claude-0/s/027223207782/scratchpad/art4/in.docx')
body=doc.element.body
children=list(body.iterchildren())
def txt(el): return ''.join(t.text or '' for t in el.iter(qn('w:t')))
ga_par=[c for c in children if c.findall('.//'+qn('w:drawing'))][0]
ga_run=[r for r in ga_par.findall(qn('w:r')) if r.findall('.//'+qn('w:drawing'))][0]
ga_par.remove(ga_run)
ole_par=[c for c in children if c.findall('.//'+qn('w:object'))][0]
scheme_cap=[c for c in children if txt(c).strip()=='Scheme 1'][0]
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
ABS=[("Abstract. ",'The azomethine methyl (*E*)-4-((4-chlorobenzylidene)amino)-1-methyl-1*H*-pyrazole-5-carboxylate was obtained in 76% yield from the amino ester and 4-chlorobenzaldehyde; reaction conditions were optimised. *In silico* ADME analysis showed full drug-likeness, and antiproliferative potential is discussed.',"Keywords: ",'methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate, 4-chlorobenzaldehyde, azomethine, Schiff base, pyrazole, chemoselectivity, reaction optimisation, ADME, drug-likeness, anticancer activity'),
("Annotatsiya. ",'Azometin – metil (*E*)-4-((4-xlorbenziliden)amino)-1-metil-1*H*-pirazol-5-karboksilat aminoefir va 4-xlorbenzaldegiddan 76% unum bilan olindi, reaksiya sharoitlari optimallashtirildi. *In silico* ADME tahlili dori-o‘xshashlikni ko‘rsatdi; antiproliferativ faollik imkoniyati muhokama qilindi.',"Kalit so‘zlar: ",'metil 4-amino-1-metil-1*H*-pirazol-5-karboksilat, 4-xlorbenzaldegid, azometin, Shiff asosi, pirazol, xemoselektivlik, reaksiyani optimallashtirish, ADME, dori-o‘xshashlik, saratonga qarshi faollik'),
("Аннотация. ",'Азометин – метил (*E*)-4-((4-хлорбензилиден)амино)-1-метил-1*H*-пиразол-5-карбоксилат – получен с выходом 76% из аминоэфира и 4-хлорбензальдегида, условия реакции оптимизированы. *In silico* ADME-анализ показал лекарственное подобие; обсуждён антипролиферативный потенциал.',"Ключевые слова: ",'метил 4-амино-1-метил-1*H*-пиразол-5-карбоксилат, 4-хлорбензальдегид, азометин, основание Шиффа, пиразол, хемоселективность, оптимизация реакции, ADME, лекарственное подобие, противоопухолевая активность')]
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
par("Pyrimidine and pyrimidinone rings form the core of nucleic acids and of many other biological macromolecules {{damaraju}}, and, together with pyrazole, they are regarded as privileged scaffolds of organic synthesis and pharmaceutical chemistry {{ignatowska,irshad,okamoto,fox,capdeville}}. Five- and six-membered heteroaromatic rings fused with a pyrimidine ring occur both as natural secondary metabolites and as synthetic bioactive molecules {{ferreira}}. Their electronic stability, structural rigidity and susceptibility to chemical transformation make them promising building blocks for modern drug design and for the optimisation of pharmacokinetic properties {{othman,vignaroli}}. Pyrimidine and pyrimidinone heterocycles show pronounced biological activity in molecular-docking, enzyme-inhibition and tubulin-binding studies, and are therefore considered promising molecules for the treatment of cancer {{othman,bozorov,cherukumalli}}.")
par("The clinical importance of this chemotype has been summarised in a systematic review of pyrimidine-containing condensed heterocyclic drugs {{wang}}. Among them, erlotinib, gefitinib, dacomitinib, afatinib, tucatinib, lapatinib and vandetanib contain a quinazoline nucleus, whereas ribociclib, ibrutinib, pralatrexate and palbociclib contain pyrrolo-, pyrazolo-, pyrazino- and pyridopyrimidine fragments, respectively. These drugs retain their activity while the five- and six-membered heterocycle attached to the pyrimidine ring is varied, which makes such modification a very effective strategy in the fight against cancer.")
par("From the viewpoint of medicinal chemistry, pyrimidine-based hybrid molecules combined with other pharmacophoric groups are promising synthetic targets for anticancer chemotherapy. Nucleobase- and nucleoside-like compounds can reduce drug resistance of tumour cells by exploiting related metabolic routes {{fox,galmarini}}. Although the mechanisms of action of pyrimidine-containing anticancer molecules are not fully understood, their activity is usually evaluated through interaction with tubulin in microtubules, enzyme inhibition or molecular-docking studies {{elshakre,haffez}}. Over the past years, the synthetic prospects and biological activity of fused pyrimidines have been investigated systematically {{turgunov22}}; tricyclic quinazoline, thieno-, furo-, oxazolo- and thiazolopyrimidine derivatives were prepared and their activity against cancer cells was studied in detail {{zeng,turgunov23}}.")
par("Aminopyrazole carboxylates are particularly useful starting materials, because the amino group and the neighbouring ester allow the construction of fused systems such as pyrazolo[4,3-*d*]pyrimidinones, isosteres of purines. The first step of such transformations is usually the reaction of the nucleophilic amino group, and condensation with aromatic aldehydes gives azomethines (Schiff bases), which are both synthetic intermediates and potential pharmacophores. Pyrazole-containing compounds have already shown activity as EGFR inhibitors and as inhibitors of cancer-cell growth and migration {{okamoto,othman,cherukumalli}}. In this work we describe the synthesis and optimisation of "+N2+" (**2**) from "+N1+" (**1**), the data required for its characterisation, its *in silico* ADME profile, and the biological activity that this compound and its derivatives may be expected to show.")

# ------------------------------------------------------------------ 2 Results
head("2. RESULTS AND DISCUSSION")
sub("2.1. Synthesis")
par(N1[0].upper()+N1[1:]+" (**1**) was allowed to react with 4-chlorobenzaldehyde in toluene to give the corresponding imine, "+N2+" (**2**). After completion of the reaction, the mixture was extracted with ethyl acetate, the organic layer was separated and the solvent was removed under vacuum. The crude product was purified by column chromatography with ethyl acetate–hexane (1:3, v/v) as eluent, which gave compound **2** as a white solid in 76% yield (Scheme 1).")
put(ole_par); put(scheme_cap)
spacer(4)
par("**Chemoselectivity of the reaction.** The condensation proceeds exclusively at the 4-NH~2~ group, and there are several reasons for this. (i) The primary amino group is the only strongly nucleophilic centre of **1**: the ring nitrogen N-1 carries a methyl group and has no N–H bond, so it cannot form a neutral imine, and the pyridine-type nitrogen N-2 uses its lone pair in the plane of the ring, close to the *N*-methyl group, which makes it a poor nucleophile towards a carbonyl carbon. (ii) The ester carbonyl at C-5, in contrast, is an electrophile and is deactivated by conjugation with the electron-rich pyrazole ring; it does not react with the weakly nucleophilic aldehyde oxygen and is therefore preserved. (iii) The aldehyde carbon of 4-chlorobenzaldehyde is a much stronger electrophile than the ester carbon, so that the amine adds to it to give a carbinolamine, which loses water by acid-free thermal elimination to form the conjugated C=N bond. (iv) The 4-position is the most electron-rich position of the pyrazole ring, and the amino group is conjugated with the ring, but its nucleophilicity is lowered by the –M effect of the ester at C-5 and, probably, by an intramolecular N–H···O=C hydrogen bond. This explains why heating is needed and why a longer reaction time is required for good conversion, as shown by the optimisation experiments below. Finally, the (*E*)-isomer, in which the bulky 4-chlorophenyl and pyrazole rings are on opposite sides of the C=N bond, is thermodynamically favoured.")
par("**Optimisation of the reaction conditions.** The effect of temperature and time on the yield of **2** was studied in toluene (Table 1).")
tcap("**Table 1.** Optimisation of the reaction conditions for the synthesis of compound **2**")
table([["Entry","Solvent","Temperature, °C","Time, h","Yield, %"],
 ["1","Toluene","25","0.5","48"],
 ["2","Toluene","25","1","45"],
 ["3","Toluene","110","2","38"],
 ["4","Toluene","110","8","56"]],[1.6,3.0,3.6,2.6,2.6],size=10.5,left_cols=())
spacer(3)
par("Imine formation is already observed at room temperature: 48% of the product was isolated after 30 min and 45% after 1 h (entries 1 and 2). The absence of any increase with time suggests that at 25 °C the reaction quickly reaches an equilibrium limited by the water released, and that part of the imine may be hydrolysed back to the starting materials during work-up and chromatography. Heating to 110 °C for a short time (2 h, entry 3) gave a lower yield (38%), which may reflect incomplete conversion or partial hydrolysis of the imine during isolation, since the water formed is not yet removed from the mixture at this stage. Prolonging the heating at the boiling point of toluene to 8 h (entry 4) gave the best result in the series (56%): at this temperature the water formed is gradually removed as a toluene azeotrope, which probably shifts the equilibrium towards the imine. The preparative experiment under the conditions of Scheme 1 (110 °C, 12 h) gave **2** in 76% yield [[authors to confirm: Table 1 contains no 12 h entry, and the Experimental section gives 8 h]], which is consistent with the trend that long heating at the reflux temperature is required. Further improvement can be expected from azeotropic removal of water (Dean–Stark trap), molecular sieves or a catalytic amount of a Brønsted acid, which will be examined in the next step of this work.")

sub("2.2. Spectral characterisation")
par("The structure of **2** (C~13~H~12~ClN~3~O~2~, 277.7 g/mol) contains five kinds of protons: the azomethine CH=N, the pyrazole H-3, the AA′BB′ system of the *para*-substituted benzene ring, the *N*-methyl group and the methyl ester. Table 2 lists the signals that should be observed and is intended for the assignment of the experimental spectra. The ranges are typical values for aromatic aldimines and 1-methylpyrazole-5-carboxylates and are given for orientation, not as measured data.")
tcap("**Table 2.** Expected NMR signals of compound **2** (CDCl~3~, δ, ppm)")
table([["Fragment","Expected δ~H~ (multiplicity, integral)","Expected δ~C~"],
 ["CH=N","8.3–8.7 (s, 1H)","155–160"],
 ["Pyrazole H-3","7.5–7.8 (s, 1H)","130–135"],
 ["Ar H-2,6 (*ortho* to CH=N)","7.7–7.9 (d, *J* ≈ 8.5 Hz, 2H)","129–130"],
 ["Ar H-3,5 (*ortho* to Cl)","7.35–7.50 (d, *J* ≈ 8.5 Hz, 2H)","129"],
 ["N–CH~3~","≈ 4.1–4.3 (s, 3H)","≈ 39–40"],
 ["COOCH~3~","≈ 3.9 (s, 3H)","≈ 52"],
 ["C=O","–","158–161"],
 ["Quaternary carbons (C-4, C-5, Ar C-1, Ar C-4)","–","≈ 125–137"]],[5.6,6.0,3.4],size=10)
spacer(3)
par("The most diagnostic signal is the one-proton singlet of the azomethine proton at about 8.3–8.7 ppm, which has no counterpart in the starting materials: the aldehyde proton of 4-chlorobenzaldehyde appears near 10.0 ppm, and the two-proton NH~2~ singlet of **1** disappears. The *para*-disubstituted benzene ring gives two two-proton doublets with *J* ≈ 8.5 Hz, the downfield one belonging to the protons *ortho* to the C=N group. In the ^13^C spectrum, thirteen carbon atoms give eleven lines (the two pairs of benzene carbons are equivalent); the ester and azomethine carbons are the lowest-field signals (155–161 ppm), and the disappearance of the aldehyde carbon signal near 191 ppm is a second proof of complete conversion. The (*E*)-geometry can be verified by NOESY (a cross-peak between CH=N and pyrazole H-3 but not with the aryl protons *ortho* to Cl), and the HMBC correlation of CH=N with pyrazole C-4 confirms the position of the imine nitrogen. In the HRMS (ESI) spectrum the [M+H]^+^ ion of C~13~H~13~ClN~3~O~2~^+^ is expected at *m/z* 278.0691 (^35^Cl) with the ^37^Cl isotope peak at *m/z* 280.066 of about one third of the intensity, which proves the presence of one chlorine atom.")

sub("2.3. In silico ADME profile and drug-likeness")
par("The *in silico* ADME profile of **2** was calculated to see whether the compound has drug-like properties that justify further biological study (Table 3, Figure 1). Compound **2** (MW 277.7 g/mol) has no hydrogen-bond donors, five acceptors, three rotatable bonds and a TPSA of 56.5 Å^2^, and satisfies the Lipinski, Ghose, Veber, Egan and Muegge criteria without a single violation. Its WLOGP of 2.61 lies in the optimal range for passive membrane permeation, ESOL predicts a log *S* of –3.44 (soluble), and the QED of 0.64 is higher than that of the precursor **1** (0.57). The synthetic accessibility score is 2.45, i.e. the compound is easily accessible, and no PAINS alert is triggered. The values TPSA ≤ 131.6 Å^2^ and WLOGP ≤ 5.88 predict high gastrointestinal absorption, and a TPSA well below ≈ 79 Å^2^ is compatible with penetration of the blood–brain barrier {{daina16}}. The amino ester **1** is small (MW 155.2 g/mol), hydrophilic (WLOGP –0.21) and very soluble; the condensation with 4-chlorobenzaldehyde moves the molecule into the centre of the drug-like space.")
par("Two features deserve attention. The Fsp^3^ of 0.15 is below the limit of 0.25 of the bioavailability radar (Figure 1a), i.e. the molecule is rather flat, which usually favours stacking and kinase-type binding but can limit solubility and selectivity. In addition, the imine function triggers a Brenk alert (imine_1), reflecting its susceptibility to hydrolysis in aqueous media. A SwissADME calculation for the very close 4-methylbenzylidene analogue of **2** (C~14~H~15~N~3~O~2~, MW 257.29) gave the same overall picture: high GI absorption, BBB permeation, no P-gp substrate, inhibition of CYP1A2 and CYP2C19 but not of CYP2C9, CYP2D6 and CYP3A4, zero Lipinski violations, a bioavailability score of 0.55 and a synthetic accessibility of 2.73. By analogy, the same behaviour can be expected for the chloro compound, but it must be confirmed with the exact structure of **2**.")
tcap("**Table 3.** Calculated physicochemical and ADME descriptors of compounds **1** and **2** (RDKit)")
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

sub("2.4. Why compound 2 was prepared and its possible biological activity")
par("Compound **2** is a representative of a series of pyrazole azomethines that were designed as potential anticancer lead compounds. It combines a pyrazole ester (a hydrogen-bond acceptor), a C=N linker that fixes the two rings in one plane and a 4-chlorophenyl group that can fill a hydrophobic pocket, and the halogen can additionally act as a halogen-bond donor. Similar planar, lipophilic, halogenated heteroaryl systems are frequent hits in antiproliferative assays and have been discussed as EGFR-type kinase and tubulin ligands {{okamoto,othman,cherukumalli}}. No biological tests of **2** have been carried out yet, and the following considerations are structure-based hypotheses intended to prioritise screening; they are not experimental results (Table 4).")
tcap("**Table 4.** Structure-based hypotheses on the possible biological activity of compound **2**")
table([["Structural feature","Possible activity / target","Basis","Suggested first assay"],
 ["4-Chlorophenyl–CH=N–pyrazole: planar, conjugated, lipophilic (WLOGP 2.6)","Antiproliferative activity; kinase (EGFR-like) or tubulin-directed","{{okamoto,othman,cherukumalli}}","MTT (MCF-7, A549, HCT-116) with a normal fibroblast line"],
 ["Aryl halide","Halogen bonding in hydrophobic pockets; improved membrane permeation","{{othman,cherukumalli}}","Docking; comparison with unsubstituted, 4-F and 4-Br analogues"],
 ["Azomethine C=N","Antimicrobial and antifungal screening; metal chelation","general Schiff-base chemistry","MIC on Gram-positive and Gram-negative strains and *Candida*"],
 ["Amino ester precursor of fused pyrimidinones","Intermediate to purine-like pyrazolo[4,3-*d*]pyrimidinones","{{wang,vignaroli}}","Further synthesis and screening"]],[4.2,4.6,3.4,4.0],size=9.5,left_cols=(0,1,2,3))
spacer(3)
par("*Antiproliferative potential.* The drug-like profile of **2** (no rule violations, TPSA 56.5 Å^2^, WLOGP 2.61) makes it a reasonable candidate for a first cytotoxicity screen on lung (A549), breast (MCF-7) and colon (HCT-116) cancer cell lines and on a non-malignant control line. The size of the molecule, however, is that of a fragment or lead, so only moderate micromolar activity can be expected without further optimisation.")
par("*Stability and antimicrobial activity.* Schiff bases of heteroaromatic amines are traditionally tested as antibacterial and antifungal agents. At the same time, the imine is the weak point of the molecule: in water, especially under acidic conditions, it may hydrolyse to **1** and 4-chlorobenzaldehyde, so activity observed in cell assays must be checked against the hydrolysis products, and the stability of **2** in DMSO and in buffer should be determined by NMR or LC–MS before testing. Reduction to the secondary amine (NaBH~4~) is a logical way to stabilise the pharmacophore.")
par("*Future directions.* The importance of **2** goes beyond its own activity: the amino ester **1** and its azomethine derivatives are precursors of fused pyrazolo[4,3-*d*]pyrimidinones, in which the purine-like core provides additional hydrogen-bond donors and acceptors {{wang,vignaroli}}. Varying the aldehyde component (electron-donating and -withdrawing, heteroaromatic and halogenated aryl groups) will give a library for structure–activity studies, and ring closure of the amino ester with lactams or amidines will give tricyclic analogues related to the pyrrolo[2,1-*b*]quinazolinones studied earlier by our group {{turgunov22,turgunov23}}. A rational workflow is therefore: molecular docking (EGFR, CDK2, tubulin) → MTT assay with a non-malignant control → enzymatic assays for the most active compounds → experimental ADME (PAMPA/Caco-2, microsomal stability). The ADME values are calculated estimates, not measured properties, and a favourable profile shows only that the scaffold is suitable for development; it does not prove biological activity.")

# ------------------------------------------------------------------ 3 Experimental
head("3. EXPERIMENTAL")
sub("3.1. General")
par("Reactions were monitored by thin-layer chromatography (TLC; GF-254, Qingdao Haiyang Chemical Co., Ltd.) with UV detection. Products were purified by column chromatography on silica gel (100–200 mesh; Qingdao Haiyang Chemical Co., Ltd.). ^1^H and ^13^C NMR spectra were recorded on a VARIAN MR-400 spectrometer (400 and 100 MHz) in CDCl~3~ with tetramethylsilane (TMS) as the internal standard. High-resolution mass spectra (HRMS, ESI) were measured on an AB SCIEX QSTAR Elite quadrupole time-of-flight mass spectrometer.")
sub("3.2. Synthesis of "+N2+" (2)")
par(N1[0].upper()+N1[1:]+" (**1**; 1 mmol) was dissolved in anhydrous toluene (5 mL). 4-Chlorobenzaldehyde (1.2 mmol) and an activating reagent [[reagent – authors to specify]] were added, and the mixture was heated at reflux ([[8 h in the text / 12 h in Scheme 1 – authors to confirm]]). The progress of the reaction was monitored by TLC. After cooling to room temperature, the mixture was washed with ice water (20 mL) and the pH was adjusted to 7 with a 10% alkaline solution. The product was extracted with ethyl acetate (3 × 30 mL); the combined organic layers were washed with saturated aqueous NaCl solution, dried over anhydrous Na~2~SO~4~ and the solvent was evaporated. The residue was purified by column chromatography (ethyl acetate–hexane, 1:3, v/v) to give compound **2** as a white solid (76% yield).")
par("**Analytical data supplied by the authors:** ^1^H NMR (400 MHz, CDCl~3~) δ 7.58 (s, 1H), 5.03 (s, 2H), 4.24 (q, *J* = 7.2 Hz, 2H), 3.59 (s, 3H), 1.31 (t, *J* = 7.1 Hz, 3H); ^13^C NMR (101 MHz, CDCl~3~) δ 164.51, 149.20, 141.97, 139.04, 128.99, 128.18, 125.25, 96.17, 59.50, 34.02, 14.46. [[These signals do not correspond to compound 2: a two-proton singlet at 5.03 (NH2) and an OCH2CH3 pattern (4.24 q, 1.31 t) are characteristic of an ethyl aminopyrazolecarboxylate, whereas 2 should show CH=N, an AA′BB′ aromatic system and an OCH3 singlet. Please check the sample and the spectrum and replace.]]",indent=False)
sub("3.3. Computational ADME profiling")
par("The structures of **1** and **2** were encoded as SMILES strings (COC(=O)c1c(N)cnn1C and COC(=O)c1c(/N=C/c2ccc(Cl)cc2)cnn1C) and analysed with RDKit {{rdkit}}. Molecular weight (MW), numbers of hydrogen-bond donors (HBD) and acceptors (HBA; N + O count), rotatable bonds (RotB) and the fraction of sp^3^ carbons (Fsp^3^) were calculated directly; the topological polar surface area (TPSA) was obtained by the fragment method of Ertl {{ertl00}}, lipophilicity (WLOGP) and molar refractivity (MR) by the Wildman–Crippen atomic contributions {{wildman}}, and aqueous solubility (log *S*) with the ESOL equation {{delaney}}. Drug-likeness was judged by the rules of Lipinski {{lipinski}}, Ghose {{ghose}}, Veber {{veber}}, Egan {{egan}} and Muegge {{muegge}}, supplemented by the quantitative estimate of drug-likeness (QED) {{bickerton}}, the synthetic accessibility score (SA, 1 = easy, 10 = very difficult) {{ertl09}}, and PAINS {{baell}} and Brenk {{brenk}} structural alerts. Gastrointestinal absorption and brain penetration were assessed with the limits of the BOILED-Egg model {{daina16}}, and the bioavailability radar follows the windows defined for SwissADME {{daina17}}. All values are computed estimates, not experimental data. Inhibition of cytochrome P450 isoforms and P-glycoprotein substrate status were taken from the SwissADME output of the 4-methyl analogue only.")

head("4. CONCLUSION")
par("The azomethine "+N2+" (**2**) was prepared by condensation of "+N1+" (**1**) with 4-chlorobenzaldehyde in toluene, and the effect of temperature and time on the yield was studied (25–110 °C, 0.5–8 h; best result in the optimisation series 56%; 76% in the preparative experiment). The reaction takes place chemoselectively at the 4-amino group. The data required for the structural proof (azomethine, aromatic, pyrazole and two methyl signals; [M+H]^+^ at *m/z* 278.0691 with the chlorine isotope pattern) are given, and the experimental spectra are to be added. *In silico* ADME profiling showed that **2** complies with the Lipinski, Ghose, Veber, Egan and Muegge rules, has no PAINS alert and is predicted to be soluble and well absorbed (QED 0.64, SA score 2.45); the only structural alert is the hydrolytically labile imine. On the basis of its structure, antiproliferative and antimicrobial activities are the most promising directions for biological evaluation, and **2** and its analogues are also convenient precursors of fused pyrazolo[4,3-*d*]pyrimidinones. Biological testing and experimental ADME studies are the next steps.")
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
OUT='/home/user/Drugs-/DSc/OAK/Maqola_SamDU_axborotnomasi_pirazolopirimidinon_v3.docx'
doc.save(OUT); print('saved',OUT)
