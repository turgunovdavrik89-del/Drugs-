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
T_en="Synthesis, structure and *in silico* ADME profile of a pyrazole-based azomethine and of "+N3
T_uz="Pirazol asosidagi azometin va 1-metil-1,5,6,7-tetragidro-9*H*-pirazolo[4,3-*d*]pirrolo[1,2-*a*]pirimidin-9-onning sintezi, tuzilishi va *in silico* ADME profili"
T_ru="Синтез, строение и *in silico* ADME-профиль пиразолсодержащего азометина и 1-метил-1,5,6,7-тетрагидро-9*H*-пиразоло[4,3-*d*]пирроло[1,2-*a*]пиримидин-9-она"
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
for k,el in enumerate(prot_abs):
    put(el)
    if k in (1,3): spacer(4)
spacer(6)
# graphical abstract (verbatim drawing, scaled to fit A4 text width)
gp=doc.add_paragraph(); gp.alignment=WD_ALIGN_PARAGRAPH.CENTER; gp.paragraph_format.space_before=Pt(4); gp.paragraph_format.space_after=Pt(4)
gp._p.append(ga_run)
target=Cm(15.9); scale=target/5971540
for ext in ga_run.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}ext','{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'):
    ext.set('cx',str(int(5971540*scale))); ext.set('cy',str(int(2687320*scale)))

# ------------------------------------------------------------------ 1 Introduction
head("1. INTRODUCTION")
par("Pyrimidine and pyrimidinone rings form the core of nucleobases and of many other biological macromolecules {{damaraju}}, and they have become a privileged scaffold in organic synthesis and medicinal chemistry {{ignatowska,irshad,okamoto,fox,capdeville}}. Pyrimidines fused with five- or six-membered heteroaromatic rings occur both as natural secondary metabolites and as synthetic bioactive molecules {{ferreira}}. The electronic stability, structural rigidity and ready chemical derivatisation of such systems make them attractive building blocks for modern drug design and for the tuning of pharmacokinetic properties {{othman,vignaroli}}.")
par("Pyrimidine and pyrimidinone derivatives display pronounced antiproliferative activity, which is usually explained by enzyme inhibition, binding to tubulin or molecular-docking evidence {{othman,bozorov,cherukumalli}}. The clinical value of this chemotype is illustrated by the quinazoline-based drugs gefitinib, erlotinib, lapatinib, vandetanib, afatinib, dacomitinib and tucatinib, and by ribociclib, palbociclib, ibrutinib and pralatrexate, which contain pyrrolo[2,3-*d*]-, pyrido[2,3-*d*]-, pyrazolo[3,4-*d*]pyrimidine and pteridine fragments, respectively {{wang}}.")
par("Replacement of the imidazole ring of purines by pyrazole leads to pyrazolo[4,3-*d*]pyrimidines, which retain the hydrogen-bonding pattern of the natural bases needed for recognition by ATP- and cGMP-binding proteins. This principle underlies the PDE5 inhibitor sildenafil {{terrett}} and roscovitine-type inhibitors of cyclin-dependent kinases built on the pyrazolo[4,3-*d*]pyrimidine core {{jorda}}. Annulation with a pyrrolidine ring, in turn, gives a rigid tricyclic system that is an aza analogue of the quinazolinone alkaloid deoxyvasicinone, a framework that we have studied previously {{turgunov22}}.")
par("The **aim** of this work was (i) to prepare the azomethine **2** and the tricyclic pyrazolo[4,3-*d*]pyrimidinone **3** from the common precursor "+N1+" (**1**); (ii) to prove the structure of **3** by melting point, ^1^H and ^13^C NMR spectroscopy and high-resolution mass spectrometry (HRMS) and to interpret the NMR data in detail; (iii) to evaluate the *in silico* ADME profile and drug-likeness of **1**–**3**; and (iv) to assess, on a structural basis, the biological activity that the new compounds may show, in order to prioritise subsequent screening.")

head("2. LITERATURE REVIEW")
par("Pyrimidine-based hybrid molecules and heterocycles combined with other pharmacophoric groups are regarded as promising targets for anticancer chemotherapy. Nucleobase- and nucleoside-like analogues are able to circumvent drug resistance of tumour cells by exploiting related metabolic routes {{fox,galmarini}}. Although the mechanisms of action of pyrimidine-containing anticancer molecules are not fully understood, their activity is commonly rationalised through interaction with tubulin, inhibition of enzymes such as DNA topoisomerase II, or docking studies {{elshakre,haffez}}.")
par("During the past years the synthetic prospects and biological activities of fused pyrimidines have been investigated systematically {{turgunov22}}. Tricyclic quinazoline, thieno-, furo-, oxazolo- and thiazolopyrimidine derivatives were prepared and their activity against cancer cells was studied in detail {{zeng,turgunov23}}. The pyrazole ring is a recurrent element of such hybrids: pyrimidine–pyrazole conjugates have been described as EGFR inhibitors and as antiproliferative ureas {{othman,cherukumalli}}, and a pyrazole compound was shown to inhibit the growth and migration of pancreatic cancer cells {{okamoto}}.")
par("A recurrent problem, however, is that potent heterocycles fail at the pharmacokinetic or toxicity stage; prodrug strategies, for example, were introduced to improve the properties of pyrazolo[3,4-*d*]pyrimidines {{vignaroli}}. For this reason, early *in silico* ADME profiling (absorption, distribution, metabolism, excretion) and drug-likeness assessment {{lipinski,veber,daina17}} are now routinely combined with synthesis, which is the approach adopted here.")

# ------------------------------------------------------------------ 3 Methodology
head("3. RESEARCH METHODOLOGY")
sub("3.1. General")
par("Reactions were monitored by thin-layer chromatography (TLC; GF-254, Qingdao Haiyang Chemical Co., Ltd.) with UV detection. Products were purified by column chromatography on silica gel (100–200 mesh; Qingdao Haiyang Chemical Co., Ltd.). ^1^H and ^13^C NMR spectra were recorded on a VARIAN MR-400 spectrometer (400 and 100 MHz) in CDCl~3~ with tetramethylsilane (TMS) as the internal standard. High-resolution mass spectra (HRMS, ESI) were measured on an AB SCIEX QSTAR Elite quadrupole time-of-flight mass spectrometer.")
sub("3.2. Synthesis of "+N2+" (2)")
par(N1[0].upper()+N1[1:]+" (**1**; 1 mmol) was dissolved in anhydrous toluene (5 mL). 4-Chlorobenzaldehyde (1.1 mmol) and the catalyst [[catalyst – authors to specify]] were added, and the mixture was heated with stirring at 110 °C for 12 h (TLC control). After completion, the mixture was extracted with ethyl acetate, the organic layer was separated and the solvent was removed under vacuum. The residue was purified by column chromatography (ethyl acetate–hexane, 1:3, v/v) to give **2** as a white solid in 76% yield. [[Melting point, 1H/13C NMR and HRMS data of 2 – authors to add]]")
sub("3.3. Synthesis of "+N3+" (3)")
par("Pyrrolidin-2-one (1.2 mmol) and the activating reagent [[reagent/catalyst – authors to specify]] were added to a solution of **1** (1 mmol) in anhydrous toluene (5 mL), and the mixture was stirred at 100 °C for 12 h [[authors to confirm temperature and time]]; the progress of the reaction was followed by TLC. After cooling to room temperature, the mixture was washed with ice water (20 mL) and the pH was adjusted to 7 with 10% aqueous alkali. The product was extracted with ethyl acetate (3 × 30 mL); the combined organic layers were washed with saturated aqueous NaCl, dried over anhydrous Na~2~SO~4~ and evaporated. The residue was purified by column chromatography (ethyl acetate–hexane, 1:3, v/v) to give **3** as a [[light-yellow]] solid in [[93]]% yield.")
par("**Compound 3.** Melting point 122–123 °C. ^1^H NMR (400 MHz, CDCl~3~) δ 7.76 (s, 1H, H-3), 4.27 (s, 3H, NCH~3~), 4.18–4.10 (t, 2H, H-7), 3.10 (t, *J* = 7.9 Hz, 2H, H-5), 2.35–2.23 (m, 2H, H-6). ^13^C NMR (100 MHz, CDCl~3~) δ 158.07, 153.22, 141.15, 132.17, 124.26, 45.90, 38.64, 31.69, 20.37. HRMS (ESI): [M+H]^+^ calcd for C~9~H~11~N~4~O 191.0927; found 191.092.",indent=False)
sub("3.4. Computational ADME profiling")
par("The structures of **1**–**3** were encoded as SMILES strings (COC(=O)c1c(N)cnn1C, COC(=O)c1c(/N=C/c2ccc(Cl)cc2)cnn1C and Cn1ncc2nc3CCCn3c(=O)c12, respectively) and analysed with RDKit {{rdkit}}. Molecular weight (MW), numbers of hydrogen-bond donors (HBD) and acceptors (HBA; N + O count), rotatable bonds (RotB) and the fraction of sp^3^ carbons (Fsp^3^) were calculated directly; the topological polar surface area (TPSA) was obtained by the fragment method of Ertl {{ertl00}}, lipophilicity (WLOGP) and molar refractivity (MR) by the Wildman–Crippen atomic contributions {{wildman}}, and aqueous solubility (log *S*) with the ESOL equation {{delaney}}. Drug-likeness was judged by the rules of Lipinski {{lipinski}}, Ghose {{ghose}}, Veber {{veber}}, Egan {{egan}} and Muegge {{muegge}}, supplemented by the quantitative estimate of drug-likeness (QED) {{bickerton}}, the synthetic accessibility score (SA, 1 = easy, 10 = very difficult) {{ertl09}}, and PAINS {{baell}} and Brenk {{brenk}} structural alerts. Gastrointestinal absorption and brain penetration were assessed with the limits of the BOILED-Egg model {{daina16}}, and the bioavailability radar follows the physicochemical windows defined for SwissADME {{daina17}}. All values are computed estimates, not experimental data. Inhibition of cytochrome P450 isoforms and P-glycoprotein substrate status, which require dedicated classifiers, were not assessed.")

# ------------------------------------------------------------------ 4 Results
head("4. RESULTS AND DISCUSSION")
sub("4.1. Synthesis")
par("The 4-amino group of the pyrazole ester **1** is a good nucleophile towards carbonyl electrophiles. With 4-chlorobenzaldehyde in toluene at 110 °C it gives the corresponding azomethine (imine) "+N2+" (**2**), which was isolated after extraction with ethyl acetate and column chromatography (ethyl acetate–hexane, 1:3) as a white solid in 76% yield (Scheme 1).")
put(ole_par); put(scheme_cap)
spacer(4)
par("The same nucleophilic centre is engaged in the annulation of **1** with pyrrolidin-2-one, which furnishes the tricyclic pyrazolo[4,3-*d*]pyrimidinone **3** (light-yellow solid, 93% yield, m.p. 122–123 °C). The ring closure can be rationalised by condensation of the 4-amino group with the lactam carbonyl to give an amidine intermediate, followed by intramolecular N-acylation of the lactam nitrogen by the 5-methoxycarbonyl group with loss of methanol. In this way the six-membered pyrimidinone ring is built between the pyrazole and the pyrrolidine fragments, and the *N*-methyl group ends up in a peri relationship to the new carbonyl group. Compared with the open-chain azomethine **2**, which retains the ester and is hydrolytically labile, compound **3** is a stable, fully conjugated, rigid heterocycle.")

sub("4.2. NMR spectroscopic analysis of compound 3")
par("The ^1^H NMR spectrum (Table 1, Figure 1) contains five signals with a total integral of 10 H, which corresponds to the molecular formula C~9~H~10~N~4~O. The spectrum can be divided into a low-field part (δ 7.76 and 4.27) belonging to the pyrazole ring and its *N*-methyl group and a high-field part (δ 4.14, 3.10 and 2.29) arising from the three methylene groups of the pyrrolidine ring.")
par("*Pyrazole region.* The one-proton singlet at δ 7.76 is assigned to H-3, the only aromatic proton of the molecule. Its position is typical of the 3-H of a 1-methylpyrazole, deshielded by the adjacent ring nitrogen N-2 and by the electron-withdrawing fused pyrimidinone ring; the absence of splitting shows that no vicinal proton is present. The three-proton singlet at δ 4.27 belongs to the *N*^1^-CH~3~ group. It resonates about 0.3–0.4 ppm downfield of the methyl signal of a simple *N*-methylpyrazole (≈ 3.9 ppm), which is explained by the deshielding effect of the peri carbonyl group at C-9 and by the ring current of the planar tricycle.")
par("*Pyrrolidine region.* The three CH~2~ groups form an A~2~M~2~X~2~ spin system, so that the outer groups appear as triplets and the central one as a multiplet. The N–CH~2~ protons (H-7) are the most deshielded (δ 4.18–4.10, centre 4.14), because they are attached to the amide-type nitrogen N-8 that is part of the pyrimidinone ring. The CH~2~ group at δ 3.10 (t, *J* = 7.9 Hz, H-5) is located next to the amidine carbon C-4a (C=N), which explains its downfield position relative to an ordinary methylene group (≈ 1.5–2.5 ppm). The central CH~2~ (H-6) resonates at δ 2.35–2.23 (m, 2H) and is coupled to both neighbours. The vicinal coupling constant of about 8 Hz is characteristic of a five-membered ring.")
par("*Missing signals.* No resonance of the methoxy group (≈ 3.9 ppm) and no broad NH~2~ signal of the starting material **1** are observed. Together with the absence of any aromatic or CH=N signals of a 4-chlorobenzylidene unit, this shows that the ester has been consumed by ring closure and that the isolated product contains only the pyrazole and pyrrolidine fragments.")
tcap("**Table 1.** ^1^H (400 MHz) and ^13^C (100 MHz) NMR data of compound **3** (CDCl~3~, δ, ppm)")
table([["Position","δ~H~ (multiplicity, *J*, integral)","δ~C~","Type"],
 ["1-CH~3~ (N–CH~3~)","4.27 (s, 3H)","38.64","CH~3~"],
 ["3","7.76 (s, 1H)","132.17","CH"],
 ["3a","–","141.15","C"],
 ["4a (C=N)","–","153.22†","C"],
 ["5 (CH~2~–C=N)","3.10 (t, *J* = 7.9 Hz, 2H)","31.69","CH~2~"],
 ["6 (CH~2~)","2.35–2.23 (m, 2H)","20.37","CH~2~"],
 ["7 (N–CH~2~)","4.18–4.10 (t, 2H)","45.90","CH~2~"],
 ["9 (C=O)","–","158.07†","C"],
 ["9a","–","124.26","C"]],[4.0,5.6,2.2,2.0])
par("Assignments are tentative (chemical shifts, multiplicities, analogy with related pyrazolo- and pyrrolopyrimidinones). †The signals of C-4a and C-9 may be interchanged.",'j',size=10,before=2,after=4,indent=False)
pic(ART+'fig_num.png',5.6)
cap("**Figure 1.** Structure and atom numbering of compound **3**.")
par("The ^13^C NMR spectrum shows nine resonances, matching the nine carbon atoms of **3**. By multiplicity (Table 1) they comprise one CH~3~, one aromatic CH, three CH~2~ and four quaternary carbons. The two lowest-field signals (δ 158.07 and 153.22) are assigned to the lactam-type carbonyl carbon C-9 and the amidine carbon C-4a (N–C=N); the three signals at δ 141.15, 132.17 and 124.26 belong to the pyrazole carbons C-3a, C-3 and C-9a, in which the carbon bearing the proton (C-3) is expected to give the most intense line. The four aliphatic carbons appear at δ 45.90 (N–CH~2~, C-7), 38.64 (N–CH~3~), 31.69 (C-5) and 20.37 (C-6); the very high-field position of C-6 reflects the fact that it is the only methylene carbon not bonded to a heteroatom or an sp^2^ carbon.")
par("Two experiments would remove the remaining ambiguity. A DEPT-135 spectrum should show the CH~3~ and CH carbons upward and the three CH~2~ carbons downward, and the four quaternary carbons should disappear. In the HMBC spectrum, H-7 is expected to correlate with both C-4a and C-9 through the nitrogen N-8 (^3^*J*), whereas H-5 should correlate with C-4a (^2^*J*) and C-7 (^3^*J*) but not with C-9, and the N–CH~3~ protons should correlate with C-9a (^3^*J*). Only the H-7/C-9 cross-peak connects the pyrrolidine ring to the carbonyl group and therefore distinguishes C-9 from C-4a unambiguously.")
sub("4.3. High-resolution mass spectrometry")
par("In the HRMS (ESI) spectrum the pseudo-molecular ion [M+H]^+^ was observed at *m/z* 191.092, in agreement with the calculated value of 191.0927 for C~9~H~11~N~4~O^+^ (error ≈ −3.7 ppm, within the usual ±5 ppm limit). The even nominal mass of the neutral molecule (190 Da) is consistent with the nitrogen rule for four nitrogen atoms, and the molecular formula corresponds to seven degrees of unsaturation, which are accounted for by three rings, the C=O bond and the three C=C/C=N double bonds of the aromatic and amidine systems. The HRMS result thus independently supports the NMR-derived formula.")

sub("4.4. In silico ADME profile")
par("The calculated physicochemical and ADME descriptors of **1**–**3** are collected in Table 2 and visualised in Figure 2. The tricycle **3** (MW 190.2 g/mol) has no hydrogen-bond donors, five acceptors, no rotatable bonds and a TPSA of 52.7 Å^2^, and satisfies the Lipinski, Ghose, Veber and Egan criteria without a single violation. Its WLOGP of 0.08 indicates a hydrophilic character, and ESOL predicts a log *S* of –1.54, i.e. a very soluble compound. All six axes of the bioavailability radar (lipophilicity, size, polarity, solubility, saturation and flexibility) lie inside the optimal region (Figure 2a). The values TPSA ≤ 131.6 Å^2^ and WLOGP ≤ 5.88 predict high gastrointestinal absorption, and a TPSA well below ≈ 79 Å^2^ is compatible with penetration of the blood–brain barrier; both points should be verified with the BOILED-Egg plot {{daina16}}.")
par("The azomethine **2** is larger (MW 277.7 g/mol) and markedly more lipophilic (WLOGP 2.61) because of the 4-chlorophenyl ring. It also meets all five rule sets, is predicted to be soluble (log *S* –3.44), and has the highest QED of the series (0.64). Its Fsp^3^ of 0.15 is, however, below the 0.25 limit of the radar, and the imine function triggers a Brenk alert (imine_1), reflecting its susceptibility to hydrolysis in aqueous media. No compound is flagged by the PAINS filters, and all three have low SA scores (2.4–2.7), i.e. they are easily accessible.")
tcap("**Table 2.** Calculated physicochemical and ADME descriptors of compounds **1**–**3** (RDKit)")
def f(x,n=2): return f"{x:.{n}f}".replace('-','–')
def cls(ls): return "very soluble" if ls>-2 else ("soluble" if ls>-4 else "moderately soluble")
def sf(fm): return re.sub(r'(\d+)',r'~\1~',fm)
table([["Parameter","1","2","3"],
 ["Molecular formula",sf(a1['formula']),sf(a2['formula']),sf(a3['formula'])],
 ["MW, g/mol",f(a1['mw']),f(a2['mw']),f(a3['mw'])],
 ["Heavy atoms / Fsp^3^",f"{a1['heavy']} / {f(a1['fsp3'])}",f"{a2['heavy']} / {f(a2['fsp3'])}",f"{a3['heavy']} / {f(a3['fsp3'])}"],
 ["Rotatable bonds",str(a1['rb']),str(a2['rb']),str(a3['rb'])],
 ["H-bond acceptors / donors",f"{a1['hba']} / {a1['hbd']}",f"{a2['hba']} / {a2['hbd']}",f"{a3['hba']} / {a3['hbd']}"],
 ["Molar refractivity",f(a1['mr']),f(a2['mr']),f(a3['mr'])],
 ["TPSA, Å^2^",f(a1['tpsa']),f(a2['tpsa']),f(a3['tpsa'])],
 ["WLOGP",f(a1['logp']),f(a2['logp']),f(a3['logp'])],
 ["log *S* (ESOL)",f"{f(a1['logS'])}",f"{f(a2['logS'])}",f"{f(a3['logS'])}"],
 ["Solubility class",cls(a1['logS']),cls(a2['logS']),cls(a3['logS'])],
 ["Lipinski / Veber / Egan violations"]+[f"{a['viol']['lipinski']} / {a['viol']['veber']} / {a['viol']['egan']}" for a in (a1,a2,a3)],
 ["Ghose violations"]+[("2 (MW, MR)" if a is a1 else str(a['viol']['ghose'])) for a in (a1,a2,a3)],
 ["Muegge violations"]+[("1 (MW < 200)" if a['viol']['muegge'] else "0") for a in (a1,a2,a3)],
 ["QED"]+[f(a['qed']) for a in (a1,a2,a3)],
 ["SA score (1–10)"]+[f(a['sa']) for a in (a1,a2,a3)],
 ["PAINS / Brenk alerts"]+[f"{a['pains']} / {len(a['brenk'])}" for a in (a1,a2,a3)],
 ["GI absorption (Egan limits)","high","high","high"],
 ["BBB (TPSA < 79 Å^2^)","possible","possible","possible"]],[5.4,3.5,3.5,3.5],size=10)
spacer(3)
pic(ART+'fig_adme3.png',16)
cap("**Figure 2.** *In silico* ADME profile of compounds **1** (orange), **2** (violet) and **3** (green): (a) bioavailability radar, the pink area marks the optimal physicochemical range; (b) property values relative to drug-like windows (pink bars).")
par("Annulation clearly improves the profile of the precursor: in going from **1** to **3** the NH~2~ donor and the ester are removed, TPSA falls from 70.1 to 52.7 Å^2^, the molecule becomes rigid (RotB 1 → 0), Fsp^3^ rises from 0.33 to 0.44 and QED increases from 0.57 to 0.59. The only deviations concern size: the MW of **1** and **3** is below the Muegge window (200–600 g/mol) and below the usual lead-like range (250–350 g/mol). Compound **3** is therefore best seen as a fragment- or lead-like scaffold with a large reserve (≈ 300 Da below the Lipinski limit of 500 Da) for further substitution while remaining within the drug-like windows.")

sub("4.5. Possible biological activity")
par("No biological tests have been carried out yet, and the following considerations are structure-based hypotheses intended to prioritise screening; they are not experimental results (Table 3).")
tcap("**Table 3.** Structure-based hypotheses on the possible biological activity of the synthesised compounds")
table([["Compound","Structural feature","Possible target / activity","Basis","Suggested first assay"],
 ["**3**","Pyrazolo[4,3-*d*]pyrimidin-7-one, purine isostere","Protein kinases (CDK2), phosphodiesterases","{{jorda,terrett}}","Kinase panel; CDK2/cyclin A IC~50~"],
 ["**3**","Fused pyrrolidine–amidine, aza analogue of deoxyvasicinone","Acetylcholinesterase, butyrylcholinesterase","{{turgunov22}}","Ellman assay"],
 ["**2**","4-Chlorophenyl–CH=N–pyrazole conjugate (planar, lipophilic)","Antiproliferative and antimicrobial screening; EGFR-like topology","{{okamoto,othman,cherukumalli}}","MTT (MCF-7, A549, HCT-116) with normal fibroblasts; stability in buffer"],
 ["5-Arylidene derivatives of **3** (planned)","Extended conjugation at C-5","Tubulin- or kinase-directed antiproliferative activity","{{bozorov,turgunov23}}","MTT; tubulin polymerisation"]],[2.2,3.7,3.7,3.0,3.6],size=9.5,left_cols=(0,1,2,3,4))
spacer(3)
par("*Compound 3.* The pyrazolo[4,3-*d*]pyrimidinone core mimics the purine ring and is the pharmacophoric heart of sildenafil and of roscovitine-type CDK inhibitors {{terrett,jorda}}. Potent kinase inhibitors of this family, however, carry substituents at positions 3, 5 and 7 that occupy the hydrophobic regions of the ATP pocket {{jorda}}, whereas **3** is unsubstituted and fragment-sized. Only modest, micromolar activity can therefore be expected, but combined with its high ligand-efficiency potential, good solubility and favourable ADME profile this makes **3** a suitable starting point. The fused pyrrolidine–amidine motif resembles that of deoxyvasicinone, whose derivatives were found to inhibit cholinesterases {{turgunov22}}; the calculated TPSA of 52.7 Å^2^ is compatible with brain penetration, so cholinesterase inhibition relevant to Alzheimer's disease deserves testing alongside anticancer screening.")
par("*Compound 2.* The planar, conjugated 4-chlorophenyl azomethine–pyrazole arrangement, its lipophilicity (WLOGP 2.61) and the halogen atom, which can serve as a halogen-bond donor, are features found in pyrazole- and pyrimidine-based antiproliferative agents {{okamoto,othman,cherukumalli}}. At the same time, azomethines are prone to hydrolysis to the parent amine and aldehyde in water (Brenk alert), so any activity observed in cell assays must be checked against the hydrolysis products, and the stability of **2** in DMSO and in buffer should be determined by NMR or LC–MS before biological testing.")
par("*Outlook.* The methylene group C-5 of **3** is adjacent to the C=N carbon and is expected to condense with aromatic aldehydes, as has been described for the related pyrrolo[2,1-*b*]quinazolinones {{turgunov23}}. This would give 5-arylidene derivatives with extended conjugation and higher lipophilicity, a design principle widely used in tubulin- and kinase-directed pyrimidine anticancer agents {{bozorov,othman}}. A rational workflow is therefore: molecular docking (CDK2, EGFR, cholinesterases) → MTT assay on MCF-7, A549 and HCT-116 cells with a non-malignant control line → enzymatic assays for the most active compounds → experimental ADME (PAMPA/Caco-2, microsomal stability).")
par("Two limitations should be kept in mind. First, the ADME values are calculated estimates for three compounds, not measured properties; permeability, metabolic stability, P-glycoprotein interaction and CYP inhibition still have to be determined experimentally. Second, the favourable profile shows only that the scaffold is suitable for development; it does not prove biological activity.")

head("5. CONCLUSION")
par("The azomethine **2** and the tricyclic compound "+N3+" (**3**) were prepared from "+N1+" (**1**). The structure of **3** was confirmed by melting point, ^1^H and ^13^C NMR spectra (ten protons, nine carbon signals, a characteristic A~2~M~2~X~2~ pattern of the pyrrolidine ring) and HRMS ([M+H]^+^ 191.092, C~9~H~11~N~4~O^+^). *In silico* ADME profiling showed that **2** and **3** comply with the Lipinski, Ghose, Veber and Egan rules, carry no PAINS alerts and are predicted to be soluble and highly absorbed from the gastrointestinal tract; **3** additionally has a QED of 0.59 and a very low SA score (2.7). Structure-based analysis suggests kinase, phosphodiesterase and cholinesterase inhibition for **3** and antiproliferative or antimicrobial activity for **2** as the most promising directions, and the reactive C-5 methylene of **3** offers a convenient route to arylidene derivatives. Biological evaluation and experimental ADME studies are the next steps.")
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
