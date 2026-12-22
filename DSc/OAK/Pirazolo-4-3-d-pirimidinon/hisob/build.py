import re, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import rdkit
A=json.load(open('adme.json')); a1,a2=A['1'],A['2']

N1="methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate"
N2="1-methyl-1,5,6,7-tetrahydro-9*H*-pyrazolo[4,3-*d*]pyrrolo[1,2-*a*]pyrimidin-9-one"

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
        else: out+= [str(n) for n in nums[i:j+1]]
        i=j+1
    return "["+", ".join(out)+"]"

doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
for s in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(sec,s,Cm(2.5))
st=doc.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(12)
st.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
st.paragraph_format.space_after=Pt(0); st.paragraph_format.space_before=Pt(0)
st.paragraph_format.line_spacing_rule=WD_LINE_SPACING.SINGLE
# auto hyphenation
sett=doc.settings.element; ah=OxmlElement('w:autoHyphenation'); sett.append(ah)

TOK=re.compile(r'(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~|\[\[.+?\]\]|\{\{.+?\}\})')
def runs(p,text,size=None,bold=False,italic=False,color=None):
    for part in TOK.split(text):
        if not part: continue
        b,i,sup,sub,hl=bold,italic,False,False,False
        if part.startswith('{{'):
            part=cite(part[2:-2].split(','))
        elif part.startswith('[['):
            part='['+part[2:-2]+']'; hl=True
        elif part.startswith('**'): part=part[2:-2]; b=True
        elif part.startswith('*'): part=part[1:-1]; i=not italic
        elif part.startswith('^'): part=part[1:-1]; sup=True
        elif part.startswith('~'): part=part[1:-1]; sub=True
        r=p.add_run(part); r.bold=b; r.italic=i
        if sup: r.font.superscript=True
        if sub: r.font.subscript=True
        if hl: r.font.highlight_color=WD_COLOR_INDEX.YELLOW
        if size: r.font.size=Pt(size)
        if color: r.font.color.rgb=RGBColor.from_string(color)
    return p
def par(text,align='j',size=None,bold=False,italic=False,before=0,after=0,indent=True,keep=False,color=None):
    p=doc.add_paragraph()
    p.alignment={'j':WD_ALIGN_PARAGRAPH.JUSTIFY,'c':WD_ALIGN_PARAGRAPH.CENTER,'l':WD_ALIGN_PARAGRAPH.LEFT}[align]
    p.paragraph_format.space_before=Pt(before); p.paragraph_format.space_after=Pt(after)
    if indent and align=='j': p.paragraph_format.first_line_indent=Cm(1.0)
    if keep: p.paragraph_format.keep_with_next=True
    runs(p,text,size,bold,italic,color); return p
def head(text): return par(text,'l',bold=True,before=8,after=3,indent=False,keep=True)
def sub(text): return par(text,'l',bold=True,italic=False,before=5,after=2,indent=False,keep=True)
def shade(cell,fill):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:color'),'auto'); sh.set(qn('w:fill'),fill); tcPr.append(sh)
def borders(tbl):
    tblPr=tbl._tbl.tblPr; b=OxmlElement('w:tblBorders')
    for k,v in (('top',12),('bottom',12),('insideH',4)):
        e=OxmlElement(f'w:{k}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),str(v)); e.set(qn('w:color'),'334155' if k!='insideH' else 'CBD5E1'); b.append(e)
    tblPr.append(b)
def table(rows,widths,hdr=True,size=10.5,align_first='l'):
    t=doc.add_table(rows=len(rows),cols=len(rows[0])); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False; borders(t)
    for j,w in enumerate(widths): t.columns[j].width=Cm(w)
    for i,row in enumerate(rows):
        for j,txt in enumerate(row):
            c=t.cell(i,j); c.width=Cm(widths[j]); p=c.paragraphs[0]
            p.alignment=WD_ALIGN_PARAGRAPH.LEFT if j==0 else WD_ALIGN_PARAGRAPH.CENTER
            runs(p,txt,size,bold=(hdr and i==0))
            if hdr and i==0: shade(c,'E6F4F1')
            elif i%2==0: shade(c,'F8FAFC')
    return t
def pic(path,w):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(4); p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(path,width=Cm(w)); return p
def cap(text): return par(text,'j',size=11,before=2,after=6,indent=False)

# ---------------- header block (uz / ru / en)
par("UDK 547.856.7",'l',indent=False,after=6)
def blk(lang):
    pass
T_uz="1-Metil-1,5,6,7-tetragidro-9*H*-pirazolo[4,3-*d*]pirrolo[1,2-*a*]pirimidin-9-onning sintezi, tuzilishi va *in silico* ADME tahlili"
T_ru="Синтез, строение и *in silico* ADME-анализ 1-метил-1,5,6,7-тетрагидро-9*H*-пиразоло[4,3-*d*]пирроло[1,2-*a*]пиримидин-9-она"
T_en="Synthesis, structural characterization and *in silico* ADME profiling of "+N2
AB_uz="Metil 4-amino-1-metil-1*H*-pirazol-5-karboksilatni pirrolidin-2-on bilan annelirlash orqali 1-metil-1,5,6,7-tetragidro-9*H*-pirazolo[4,3-*d*]pirrolo[1,2-*a*]pirimidin-9-on olindi. Tuzilishi ^1^H/^13^C YaMR va HRMS bilan tasdiqlandi; *in silico* ADME dori-o‘xshashlikni ko‘rsatdi."
AB_ru="Аннелированием метил 4-амино-1-метил-1*H*-пиразол-5-карбоксилата с пирролидин-2-оном получен 1-метил-1,5,6,7-тетрагидро-9*H*-пиразоло[4,3-*d*]пирроло[1,2-*a*]пиримидин-9-он. Строение доказано ЯМР ^1^H/^13^C и HRMS; *in silico* ADME показал лекарственное подобие."
AB_en="Annulation of "+N1+" with pyrrolidin-2-one gave tricyclic "+N2+". The structure was proved by ^1^H/^13^C NMR and HRMS; *in silico* ADME shows drug-likeness and high predicted GI absorption."
for t in (AB_uz,AB_ru,AB_en):
    plain=re.sub(r'[\*\^~]','',t); print(len(plain),'chars'); assert len(plain)<=300,len(plain)

def title(t): return par(t,'c',bold=True,before=4,after=4,indent=False)
def auth(t): return par(t,'c',after=1,indent=False,italic=False)
def small(t): return par(t,'c',size=11,after=1,indent=False)
def abs_(lab,t,kw,kwlab): 
    par(f"**{lab}** "+t,'l',size=11,before=3,after=2,indent=False)
    par(f"**{kwlab}** "+kw,'l',size=11,after=6,indent=False)

PH_P="[[otasining ismi]]"
title(T_uz)
auth(f"**Turgunov Davron** {PH_P}^1^, **Butunboyeva Mahfuza** {PH_P}^1^, **Kungratov Kamoliddin** {PH_P}^2^")
small("^1^Sharof Rashidov nomidagi Samarqand davlat universiteti, Biokimyo instituti, Tibbiy kimyo kafedrasi; 140104, Samarqand sh., Universitet xiyoboni, 15. Lavozimi, ilmiy darajasi va unvoni: [[to‘ldiriladi]]")
small("^2^Sharof Rashidov nomidagi Samarqand davlat universiteti huzuridagi akademik litsey; Samarqand sh., Rudakiy ko‘chasi, 237. Lavozimi, ilmiy darajasi: [[to‘ldiriladi]]")
small("E-mail: turgunov.davrik89@gmail.com; tel.: [[telefon raqami]]")
abs_("Annotatsiya.",AB_uz,"pirazolo[4,3-*d*]pirimidinon; annelirlash; pirrolidin-2-on; YaMR spektroskopiyasi; HRMS; *in silico* ADME; dori-o‘xshashlik.","Kalit so‘zlar:")
title(T_ru)
auth("**Тургунов Даврон** [[отчество]]^1^, **Бутунбоева Махфуза** [[отчество]]^1^, **Кунгратов Камолиддин** [[отчество]]^2^")
small("^1^Самаркандский государственный университет имени Шарофа Рашидова, Институт биохимии, кафедра медицинской химии, г. Самарканд; ^2^Академический лицей при СамГУ, г. Самарканд")
abs_("Аннотация.",AB_ru,"пиразоло[4,3-*d*]пиримидинон; аннелирование; пирролидин-2-он; спектроскопия ЯМР; HRMS; *in silico* ADME; лекарственное подобие.","Ключевые слова:")
title(T_en)
auth("**Davron Turgunov** [[patronymic]]^1^, **Mahfuza Butunboyeva** [[patronymic]]^1^, **Kamoliddin Kungratov** [[patronymic]]^2^")
small("^1^Department of Medical Chemistry, Institute of Biochemistry, Sharof Rashidov Samarkand State University, 15 Universitet Xiyoboni, Samarkand, 140104, Uzbekistan; ^2^Academic Lyceum of Samarkand State University named after Sharof Rashidov, 237 Rudakiy Street, Samarkand, Uzbekistan")
abs_("Abstract.",AB_en,"pyrazolo[4,3-*d*]pyrimidinone; annulation; pyrrolidin-2-one; NMR spectroscopy; HRMS; *in silico* ADME; drug-likeness.","Keywords:")

# ---------------- 1 Introduction
head("1. INTRODUCTION")
par("Pyrimidine and pyrimidinone rings form the core of nucleobases and of many other biological macromolecules {{damaraju}}, and they have become a privileged scaffold in organic synthesis and medicinal chemistry {{ignatowska,irshad,okamoto,fox,capdeville}}. Pyrimidines fused with five- or six-membered heteroaromatic rings occur both as natural secondary metabolites and as synthetic bioactive molecules {{ferreira}}. The electronic stability, structural rigidity and ready chemical derivatisation of such systems make them attractive building blocks for modern drug design and for the tuning of pharmacokinetic properties {{othman,vignaroli}}.")
par("Pyrimidine and pyrimidinone derivatives display pronounced antiproliferative activity, which is usually explained by enzyme inhibition, binding to tubulin or molecular-docking evidence {{othman,bozorov,cherukumalli}}. The clinical value of this chemotype is illustrated by the quinazoline-based drugs gefitinib, erlotinib, lapatinib, vandetanib, afatinib, dacomitinib and tucatinib, and by ribociclib, palbociclib, ibrutinib and pralatrexate, which contain pyrrolo[2,3-*d*]-, pyrido[2,3-*d*]-, pyrazolo[3,4-*d*]pyrimidine and pteridine fragments, respectively {{wang}}.")
par("Fused pyrazolo[4,3-*d*]pyrimidinones are particularly interesting as isosteres of purine bases; the pyrazolo[4,3-*d*]pyrimidin-7-one core is, for example, the pharmacophore of the PDE5 inhibitor sildenafil. The **aim** of the present work was (i) to prepare the tricyclic pyrazolo[4,3-*d*]pyrimidinone **2** by annulation of the pyrazole amino ester **1**, (ii) to prove its structure by melting point, ^1^H and ^13^C NMR spectroscopy and high-resolution mass spectrometry (HRMS), and (iii) to evaluate its *in silico* ADME profile and drug-likeness as a first estimate of its pharmaceutical potential.")

head("2. LITERATURE REVIEW")
par("Pyrimidine-based hybrid molecules and heterocycles combined with other pharmacophoric groups are regarded as promising targets for anticancer chemotherapy. Nucleobase- and nucleoside-like analogues are able to circumvent drug resistance of tumour cells by exploiting related metabolic routes {{fox,galmarini}}. Although the mechanisms of action of pyrimidine-containing anticancer molecules are not fully understood, their activity is commonly rationalised through interaction with tubulin, inhibition of enzymes such as DNA topoisomerase II, or docking studies {{elshakre,haffez}}.")
par("During the past years the synthetic prospects and biological activities of fused pyrimidines have been investigated systematically {{turgunov22}}. Tricyclic quinazoline, thieno-, furo-, oxazolo- and thiazolopyrimidine derivatives were prepared and their activity against cancer cells was studied in detail {{zeng,turgunov23}}. A recurrent problem, however, is that potent heterocycles fail at the pharmacokinetic or toxicity stage; prodrug strategies, for example, have been introduced to improve the properties of pyrazolo[3,4-*d*]pyrimidines {{vignaroli}}. For this reason, early *in silico* ADME profiling (absorption, distribution, metabolism, excretion) and drug-likeness assessment {{lipinski,veber,daina17}} are now routinely combined with synthesis, which is the approach adopted here.")

head("3. RESEARCH METHODOLOGY")
sub("3.1. General")
par("Reactions were monitored by thin-layer chromatography (TLC; GF-254, Qingdao Haiyang Chemical Co., Ltd.) with UV detection. Products were purified by column chromatography on silica gel (100–200 mesh; Qingdao Haiyang Chemical Co., Ltd.). ^1^H and ^13^C NMR spectra were recorded on a VARIAN MR-400 spectrometer (400 and 100 MHz) in CDCl~3~ with tetramethylsilane (TMS) as the internal standard. High-resolution mass spectra (HRMS, ESI) were measured on an AB SCIEX QSTAR Elite quadrupole time-of-flight mass spectrometer.")
sub("3.2. Synthesis of "+N2+" (2)")
par(N1.capitalize() if False else "Methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate (**1**; 1 mmol) was dissolved in anhydrous toluene (5 mL). Pyrrolidin-2-one (1.2 mmol) and the activating reagent [[reagent/catalyst – authors to specify]] were added, and the mixture was stirred at 100 °C for 12 h [[authors to confirm temperature and time]]; the progress of the reaction was followed by TLC. After cooling to room temperature, the mixture was washed with ice water (20 mL) and the pH was adjusted to 7 with 10% aqueous alkali. The product was extracted with ethyl acetate (3 × 30 mL); the combined organic layers were washed with saturated aqueous NaCl, dried over anhydrous Na~2~SO~4~ and evaporated. The residue was purified by column chromatography (ethyl acetate–hexane, 1:3, v/v) to give **2** as a [[white / light-yellow]] solid in [[76 / 93]]% yield.")
sub("3.3. Computational ADME profiling")
par("The structures of **1** and **2** were encoded as SMILES strings (COC(=O)c1c(N)cnn1C and Cn1ncc2nc3CCCn3c(=O)c12) and analysed with RDKit {{rdkit}}. Molecular weight (MW), numbers of hydrogen-bond donors (HBD) and acceptors (HBA; N + O count), rotatable bonds (RotB) and the fraction of sp^3^ carbons (Fsp^3^) were calculated directly; the topological polar surface area (TPSA) was obtained by the fragment method of Ertl {{ertl00}}, lipophilicity (WLOGP) and molar refractivity (MR) by the Wildman–Crippen atomic contributions {{wildman}}, and aqueous solubility (log *S*) with the ESOL equation {{delaney}}. Drug-likeness was judged by the rules of Lipinski {{lipinski}}, Ghose {{ghose}}, Veber {{veber}}, Egan {{egan}} and Muegge {{muegge}}, supplemented by the quantitative estimate of drug-likeness (QED) {{bickerton}}, the synthetic accessibility score (SA, 1 = easy, 10 = very difficult) {{ertl09}}, and PAINS {{baell}} and Brenk {{brenk}} structural alerts. Gastrointestinal absorption and brain penetration were assessed with the limits of the BOILED-Egg model {{daina16}}, and the bioavailability radar follows the physicochemical windows defined for SwissADME {{daina17}}. All values are computed estimates, not experimental data. Inhibition of cytochrome P450 isoforms and P-glycoprotein substrate status, which require dedicated classifiers, were not assessed.")

head("4. RESULTS AND DISCUSSION")
sub("4.1. Synthesis")
par("Annulation of the pyrazole amino ester **1** with pyrrolidin-2-one afforded the tricyclic pyrazolo[4,3-*d*]pyrimidinone **2** with a melting point of 122–123 °C (Scheme 1). The ring closure can be rationalised by condensation of the 4-amino group with the lactam carbonyl to give an amidine intermediate, followed by intramolecular N-acylation of the lactam nitrogen by the 5-methoxycarbonyl group with loss of methanol. In this way the six-membered pyrimidinone ring is built between the pyrazole and the pyrrolidine fragments.")
pic('fig_scheme.png',16)
cap("**Scheme 1.** Synthesis of "+N2+" (**2**). (i) Pyrrolidin-2-one, toluene, 100 °C, 12 h; reagent and conditions to be confirmed by the authors (see Section 3.2).")
sub("4.2. Structure elucidation")
par("The molecular formula of **2** was established by HRMS: the [M+H]^+^ ion of C~9~H~11~N~4~O^+^ was found at *m/z* 191.092 (calculated 191.0927). The ^1^H NMR spectrum (Table 1, Figure 1) contains five signals with a total integral of 10 H, in agreement with C~9~H~10~N~4~O. The singlet at δ 7.76 belongs to H-3 of the N-methylpyrazole ring, and the three-proton singlet at δ 4.27 to the N^1^-methyl group. The pyrrolidine ring gives three mutually coupled methylene signals: the N–CH~2~ group (H-7) is shifted downfield to δ 4.14 by the neighbouring amide-type nitrogen, CH~2~–C=N (H-5) appears as a triplet at δ 3.10 (*J* = 7.9 Hz), and the central CH~2~ (H-6) as a multiplet at δ 2.29. The absence of the OCH~3~ and NH~2~ signals of the starting material **1** confirms the loss of methanol and the consumption of the amino group during ring closure.")
par("The ^13^C NMR spectrum shows nine resonances, matching the nine carbon atoms of **2**: five sp^2^ carbons (δ 158.07, 153.22, 141.15, 132.17 and 124.26) including the carbonyl and amidine (C=N) carbons, and four sp^3^ carbons (δ 45.90, 38.64, 31.69 and 20.37) of the N–CH~2~, N–CH~3~ and two CH~2~ groups.")
par("**Table 1.** ^1^H (400 MHz) and ^13^C (100 MHz) NMR data of compound **2** (CDCl~3~, δ, ppm)",'l',size=11,before=4,after=2,indent=False,keep=True)
table([["Position","δ~H~ (multiplicity, *J*, integral)","δ~C~","Type"],
 ["1-CH~3~ (N–CH~3~)","4.27 (s, 3H)","38.64","CH~3~"],
 ["3","7.76 (s, 1H)","132.17","CH"],
 ["3a","–","141.15","C"],
 ["4a (C=N)","–","153.22*","C"],
 ["5 (CH~2~–C=N)","3.10 (t, *J* = 7.9 Hz, 2H)","31.69","CH~2~"],
 ["6 (CH~2~)","2.35–2.23 (m, 2H)","20.37","CH~2~"],
 ["7 (N–CH~2~)","4.14 (t, *J* = [[…]] Hz, 2H)","45.90","CH~2~"],
 ["9 (C=O)","–","158.07*","C"],
 ["9a","–","124.26","C"]],[4.0,5.6,2.2,2.0])
par("Assignments are tentative (chemical shifts, multiplicities, analogy with related pyrazolo- and pyrrolopyrimidinones). *The signals of C-4a and C-9 may be interchanged; HSQC/HMBC experiments are recommended for unambiguous assignment.",'j',size=10,before=2,after=4,indent=False)
pic('fig_num.png',6.2)
cap("**Figure 1.** Structure and atom numbering of compound **2**.")
sub("4.3. In silico ADME profile")
par("The calculated physicochemical and ADME descriptors of **2** and of its precursor **1** are collected in Table 2 and visualised in Figure 2. With a molecular weight of 190.2 g/mol, no hydrogen-bond donors, five acceptors, no rotatable bonds and a TPSA of 52.7 Å^2^, compound **2** satisfies the Lipinski, Ghose, Veber and Egan criteria without a single violation. Its WLOGP of 0.08 indicates a hydrophilic character, and ESOL predicts a log *S* of –1.54, i.e. a very soluble compound. All six axes of the bioavailability radar (lipophilicity, size, polarity, solubility, saturation and flexibility) lie inside the optimal region (Figure 2a). The values TPSA ≤ 131.6 Å^2^ and WLOGP ≤ 5.88 predict high gastrointestinal absorption, and a TPSA well below ≈79 Å^2^ is compatible with penetration of the blood–brain barrier; both points should be verified with the BOILED-Egg plot {{daina16}}.")
par("Annulation improves the profile of the precursor: the NH~2~ donor and the ester are removed, TPSA falls from 70.1 to 52.7 Å^2^, the molecule becomes rigid (RotB 1 → 0), Fsp^3^ rises from 0.33 to 0.44 and QED increases from 0.57 to 0.59. Neither compound triggers PAINS or Brenk alerts, and the SA score of 2.7 indicates easy synthetic accessibility. The only deviations concern size: MW below 200 g/mol is outside the Muegge window and below the usual lead-like range (250–350 g/mol). Hence **2** is best seen as a fragment- or lead-like scaffold with a large reserve (≈300 Da below the Lipinski limit of 500 Da) for further substitution, for example at C-3 or C-5, while remaining within the drug-like windows.")
par("**Table 2.** Calculated physicochemical and ADME descriptors of compounds **1** and **2** (RDKit)",'l',size=11,before=4,after=2,indent=False,keep=True)
def f(x,n=2): return f"{x:.{n}f}".replace('-','–')
gh1="2 (MW, MR)"; 
table([["Parameter","1","2"],
 ["Molecular formula",a1['formula'].replace('C6H9N3O2','C~6~H~9~N~3~O~2~'),"C~9~H~10~N~4~O"],
 ["MW, g/mol",f(a1['mw']),f(a2['mw'])],
 ["Heavy atoms / Fsp^3^",f"{a1['heavy']} / {f(a1['fsp3'])}",f"{a2['heavy']} / {f(a2['fsp3'])}"],
 ["Rotatable bonds",str(a1['rb']),str(a2['rb'])],
 ["H-bond acceptors / donors",f"{a1['hba']} / {a1['hbd']}",f"{a2['hba']} / {a2['hbd']}"],
 ["Molar refractivity",f(a1['mr']),f(a2['mr'])],
 ["TPSA, Å^2^",f(a1['tpsa']),f(a2['tpsa'])],
 ["WLOGP",f(a1['logp']),f(a2['logp'])],
 ["log *S* (ESOL) / class",f"{f(a1['logS'])} / very soluble",f"{f(a2['logS'])} / very soluble"],
 ["Lipinski / Veber / Egan violations","0 / 0 / 0","0 / 0 / 0"],
 ["Ghose violations","2 (MW, MR)","0"],
 ["Muegge violations","1 (MW < 200)","1 (MW < 200)"],
 ["QED",f(a1['qed']),f(a2['qed'])],
 ["SA score (1–10)",f(a1['sa']),f(a2['sa'])],
 ["PAINS / Brenk alerts","0 / 0","0 / 0"],
 ["GI absorption (Egan limits)","high","high"],
 ["BBB penetration (TPSA < 79 Å^2^)","possible","possible"]],[6.3,4.2,4.2])
par("",after=2,indent=False)
pic('fig_adme.png',16)
cap("**Figure 2.** In silico ADME profile of compounds **1** (orange) and **2** (green): (a) bioavailability radar, the pink area marks the optimal physicochemical range; (b) property values relative to drug-like windows (pink bars).")
par("Two limitations must be noted. First, these are calculated estimates for a single compound pair and not measured properties; permeability (PAMPA or Caco-2), metabolic stability, P-glycoprotein interaction and CYP inhibition still have to be determined experimentally. Second, no biological activity of **2** is claimed here; the favourable ADME profile only shows that the scaffold is a suitable starting point for the design of anticancer pyrazolo[4,3-*d*]pyrimidinone derivatives.")

head("5. CONCLUSION")
par("The tricyclic compound "+N2+" (**2**) was prepared by annulation of "+N1+" (**1**) with pyrrolidin-2-one. Its structure was confirmed by melting point, ^1^H and ^13^C NMR spectra (ten protons, nine carbon signals) and HRMS ([M+H]^+^ 191.092, C~9~H~11~N~4~O^+^). *In silico* ADME profiling showed that **2** fully complies with the Lipinski, Ghose, Veber and Egan rules, carries no PAINS or Brenk alerts, is predicted to be very soluble and to be highly absorbed from the gastrointestinal tract, and has a QED of 0.59 and an SA score of 2.7. The compound is therefore a promising, easily accessible scaffold for further derivatisation; its biological evaluation and experimental ADME studies are the next steps.")
par("The research was carried out within the practical project No. ALM-202310062530 “Organization of a laboratory for the development of anticancer drugs” implemented at Sharof Rashidov Samarkand State University. The authors are grateful for the direct assistance provided in carrying out the experiments described in this article.",before=6)

head("REFERENCES")
for i,k in enumerate(order,1):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent=Cm(0.9); p.paragraph_format.first_line_indent=Cm(-0.9); p.paragraph_format.space_after=Pt(1)
    r=p.add_run(f"{i}.  {REFS[k]}"); r.font.size=Pt(11)
unused=[k for k in REFS if k not in order]; print('unused refs',unused,'total',len(order))
# footer page number
fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=fp.add_run(); 
for t,txt in (('begin',None),('instr',' PAGE '),('end',None)):
    if t=='instr':
        e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=txt
    else:
        e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),t)
    r._r.append(e)
doc.core_properties.title="SamDU axborotnomasi – "+re.sub(r'\*','',N2); doc.core_properties.author="Turgunov D., Butunboyeva M., Kungratov K."
doc.save('/home/user/Drugs-/Maqola_SamDU_axborotnomasi_pirazolopirimidinon.docx'); print('saved')
