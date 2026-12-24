import re, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
ART='/tmp/claude-0/s/027223207782/scratchpad/art/'
REFS={
'wang1':"Wang Y.Y., et al. Pyrazolo[3,4-d]pyrimidine derivatives containing a Schiff base moiety as potential antiviral agents. Bioorganic & Medicinal Chemistry Letters, 2018, 28(17), 2979–2984.",
'wang2':"Wang B.S., et al. Design and synthesis of novel pyrazolo[4,3-d]pyrimidines as potential therapeutic agents for acute lung injury. Journal of Enzyme Inhibition and Medicinal Chemistry, 2019, 34(1), 1121–1130.",
'vignaroli':"Vignaroli G., et al. Prodrugs of pyrazolo[3,4-d]pyrimidines: from library synthesis to evaluation as potential anticancer agents in an orthotopic glioblastoma model. Journal of Medicinal Chemistry, 2017, 60(14), 6305–6320.",
'murtazaeva':"Murtazaeva Z., et al. Imidazole hybrids: a privileged class of heterocycles in medicinal chemistry with new insights into anticancer activity. Molecules, 2025, 30(10), 2245–2279.",
'turgunov22':"Turgunov D., et al. Synthesis of novel 7-phenyl-2,3-dihydropyrrolo[2,1-b]quinazolin-9(1H)-ones as cholinesterase inhibitors targeting Alzheimer's disease through Suzuki–Miyaura cross-coupling reaction. Molecules, 2025, 30(13), 2791–2809.",
'turgunov25':"Turgunov D., N.A., Lifei N., Bozorov Kh., Aisa H.A. Synthesis of 6-bromo-benzo[2,1-b]pyrimidin-4-thiones. SamDU ilmiy axborotnomasi, 2025, 1(149/2), 36–40.",
'kobesy':"Kobesy M., et al. Pyrazolo[3,4-d]pyrimidine scaffold: synthetic strategies and biological activities. Sphinx Journal of Pharmaceutical and Medical Sciences, 2025, 9.",
'turgunov23':"Turgunov D., N.A., Bozorov K. Synthesis of (E)-7-(4-chlorophenyl)-3-(3,4,5-trimethoxybenzylidene)-2,3-dihydropyrrolo[2,1-b]quinazolin-9(1H)-one. O‘zMU xabarlari, 2025, [3/2], 440–442.",
'vitaku':"Vitaku E., Smith D.T., Njardarson J.T. Analysis of the structural diversity, substitution patterns, and frequency of nitrogen heterocycles among U.S. FDA approved pharmaceuticals. Journal of Medicinal Chemistry, 2014, 57(24), 10257–10274.",
'kerru':"Kerru N., Gummidi L., Maddila S., Gangu K.K., Jonnalagadda S.B. A review on recent advances in nitrogen-containing molecules and their biological applications. Molecules, 2020, 25(8), 1909.",
'hanahan':"Hanahan D., Weinberg R.A. Hallmarks of cancer: the next generation. Cell, 2011, 144(5), 646–674.",
'terrett':"Terrett N.K., Bell A.S., Brown D., Ellis P. Sildenafil (VIAGRA), a potent and selective inhibitor of type 5 cGMP phosphodiesterase with utility for the treatment of male erectile dysfunction. Bioorganic & Medicinal Chemistry Letters, 1996, 6(15), 1819–1824.",
'jorda':"Jorda R., et al. Pyrazolo[4,3-d]pyrimidine bioisostere of roscovitine: evaluation of a novel selective inhibitor of cyclin-dependent kinases with antiproliferative activity. Journal of Medicinal Chemistry, 2011, 54(8), 2980–2993.",
'liu05':"Liu J.-F., Ye P., Sprague K., Sargent K., Yohannes D., Baldino C.M., Wilson C.J., Ng S.-C. Novel one-pot total syntheses of deoxyvasicinone, mackinazolinone, and rutaecarpine. Organic Letters, 2005, 7(15), 3363–3366.",
'lipinski':"Lipinski C.A., Lombardo F., Dominy B.W., Feeney P.J. Experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings. Advanced Drug Delivery Reviews, 2001, 46(1–3), 3–26.",
'veber':"Veber D.F., Johnson S.R., Cheng H.-Y., Smith B.R., Ward K.W., Kopple K.D. Molecular properties that influence the oral bioavailability of drug candidates. Journal of Medicinal Chemistry, 2002, 45(12), 2615–2623.",
'daina17':"Daina A., Michielin O., Zoete V. SwissADME: a free web tool to evaluate pharmacokinetics, drug-likeness and medicinal chemistry friendliness of small molecules. Scientific Reports, 2017, 7, 42717.",
'daina16':"Daina A., Zoete V. A BOILED-Egg to predict gastrointestinal absorption and brain penetration of small molecules. ChemMedChem, 2016, 11(11), 1117–1121.",
'ertl09':"Ertl P., Schuffenhauer A. Estimation of synthetic accessibility score of drug-like molecules based on molecular complexity and fragment contributions. Journal of Cheminformatics, 2009, 1, 8.",
'baell':"Baell J.B., Holloway G.A. New substructure filters for removal of pan assay interference compounds (PAINS) from screening libraries and for their exclusion in bioassays. Journal of Medicinal Chemistry, 2010, 53(7), 2719–2740.",
'bozorov':"Bozorov K., et al. Recent developments regarding the use of thieno[2,3-d]pyrimidin-4-one derivatives in medicinal chemistry, with a focus on their synthesis and anticancer properties. European Journal of Medicinal Chemistry, 2015, 102, 552–573.",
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
doc=Document('/tmp/claude-0/s/027223207782/scratchpad/art5/in.docx')
body=doc.element.body
children=list(body.iterchildren())
def txt(el): return ''.join(t.text or '' for t in el.iter(qn('w:t')))
draws=[c for c in children if c.findall('.//'+qn('w:drawing'))]
ga_par=draws[0]; adme_par=draws[1]
ga_run=[r for r in ga_par.findall(qn('w:r')) if r.findall('.//'+qn('w:drawing'))][0]
adme_runs=[r for r in adme_par.findall(qn('w:r')) if r.findall('.//'+qn('w:drawing'))]
ole_par=[c for c in children if c.findall('.//'+qn('w:object'))][0]
scheme_cap=[c for c in children if txt(c).strip()=='Scheme 1'][0]
ga_par.remove(ga_run)
for _r in adme_runs: adme_par.remove(_r)
for c in children:
    if c.tag==qn('w:sectPr'): continue
    body.remove(c)
sectPr=body.find(qn('w:sectPr'))
def put(el): sectPr.addprevious(el)
sec=doc.sections[0]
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

WP='{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
AN='{http://schemas.openxmlformats.org/drawingml/2006/main}'
def scale_drawings(run,width_cm):
    for dr in run.findall('.//'+qn('w:drawing')):
        ext=dr.find('.//'+WP+'extent'); cx,cy=int(ext.get('cx')),int(ext.get('cy'))
        ncx=int(width_cm*360000); ncy=int(cy*ncx/cx)
        ext.set('cx',str(ncx)); ext.set('cy',str(ncy))
        for e in dr.iter(AN+'ext'):
            e.set('cx',str(ncx)); e.set('cy',str(ncy))
SP="2-methyl-5,6,7,8-tetrahydropyrazolo[4,3-*d*]pyrido[1,2-*a*]pyrimidin-10(2*H*)-one"
AM="methyl 4-amino-1-methyl-1*H*-pyrazole-3-carboxylate"
# ---------------------------------------------------------------- header
par("SYNTHESIS, STRUCTURAL CHARACTERISATION AND *IN SILICO* ADME PROFILE OF 2-METHYL-5,6,7,8-TETRAHYDROPYRAZOLO[4,3-*d*]PYRIDO[1,2-*a*]PYRIMIDIN-10(2*H*)-ONE",'c',bold=True,after=3,indent=False)
par("2-METIL-5,6,7,8-TETRAGIDROPIRAZOLO[4,3-*d*]PIRIDO[1,2-*a*]PIRIMIDIN-10(2*H*)-ONNING SINTEZI, TUZILISHI VA *IN SILICO* ADME PROFILI",'c',size=11,bold=True,after=3,indent=False)
par("СИНТЕЗ, СТРОЕНИЕ И *IN SILICO* ADME-ПРОФИЛЬ 2-МЕТИЛ-5,6,7,8-ТЕТРАГИДРОПИРАЗОЛО[4,3-*d*]ПИРИДО[1,2-*a*]ПИРИМИДИН-10(2*H*)-ОНА",'c',size=11,bold=True,after=4,indent=False)
par("**Davron Turgunov**^1^, **Khurshed Bozorov**^1^",'c',after=2,indent=False)
par("^1^Department of Medicinal Chemistry, Institute of Biochemistry, Samarkand State University, University Blvd. 15, Samarkand, 140104, Uzbekistan",'c',size=11,after=0,indent=False)
par("E-mail: turgunov.davrik89@gmail.com",'c',size=11,after=6,indent=False)
ABS=[("Abstract. ","A new tricyclic heterocycle, "+SP+" (**2**), was obtained in 92.4% yield by phosphorus oxychloride-mediated cyclocondensation of "+AM+" (**1**) with piperidin-2-one in 1,4-dioxane. The structure of **2** was confirmed by melting point, ^1^H and ^13^C NMR spectroscopy and high-resolution mass spectrometry ([M+H]^+^ 205.1085). Computed ADME descriptors show no violations of the Lipinski, Ghose, Veber, Egan and Muegge rules, high gastrointestinal absorption and no PAINS or Brenk alerts. The purine-like pyrazolo[4,3-*d*]pyrimidinone core makes the compound a promising scaffold for further functionalisation and for the design of biologically active substances.",
 "Keywords: ","pyrazolo[4,3-*d*]pyrimidinone, pyrido[1,2-*a*]pyrimidine, lactam, phosphorus oxychloride, cyclocondensation, 1,4-dioxane, fused heterocycles, ADME, drug-likeness, drug design."),
("Annotatsiya. ","Yangi tritsiklik geterotsikl – "+("2-metil"+SP[8:]).replace("tetrahydro","tetragidro").replace("pyrazolo","pirazolo").replace("pyrido","pirido").replace("pyrimidin","pirimidin").replace("-one","-on")+" (**2**) metil 4-amino-1-metil-1*H*-pirazol-3-karboksilatning (**1**) piperidin-2-on bilan 1,4-dioksanda fosfor oksixlorid ishtirokida siklokondensatsiyasi orqali 92,4% unum bilan olindi. **2** ning tuzilishi erish harorati, ^1^H va ^13^C YaMR spektroskopiyasi hamda yuqori aniqlikdagi mass-spektrometriya ([M+H]^+^ 205,1085) bilan tasdiqlandi. Hisoblangan ADME ko‘rsatkichlari Lipinski, Ghose, Veber, Egan va Muegge qoidalarining buzilmasligini, ichakdan yuqori so‘rilishni hamda PAINS va Brenk ogohlantirishlari yo‘qligini ko‘rsatdi. Puringa o‘xshash pirazolo[4,3-*d*]pirimidinon yadrosi birikmani keyingi funksionallash va biologik faol moddalarni loyihalash uchun istiqbolli skelet qiladi.",
 "Kalit so‘zlar: ","pirazolo[4,3-*d*]pirimidinon, pirido[1,2-*a*]pirimidin, laktam, fosfor oksixlorid, siklokondensatsiya, 1,4-dioksan, kondensatsiyalangan geterotsikllar, ADME, dori-o‘xshashlik, dori dizayni."),
("Аннотация. ","Новый трициклический гетероцикл – 2-метил-5,6,7,8-тетрагидропиразоло[4,3-*d*]пиридо[1,2-*a*]пиримидин-10(2*H*)-он (**2**) получен с выходом 92,4% циклоконденсацией метил 4-амино-1-метил-1*H*-пиразол-3-карбоксилата (**1**) с пиперидин-2-оном в 1,4-диоксане в присутствии оксихлорида фосфора. Строение **2** подтверждено температурой плавления, спектрами ЯМР ^1^H и ^13^C и масс-спектрометрией высокого разрешения ([M+H]^+^ 205,1085). Рассчитанные ADME-параметры не нарушают правил Липински, Гхоуза, Вебера, Игана и Мюгге, предсказывают высокую абсорбцию в ЖКТ и отсутствие alert-структур PAINS и Brenk. Пуриноподобное ядро пиразоло[4,3-*d*]пиримидинона делает соединение перспективным каркасом для дальнейшей функционализации и создания биологически активных веществ.",
 "Ключевые слова: ","пиразоло[4,3-*d*]пиримидинон, пиридо[1,2-*a*]пиримидин, лактам, оксихлорид фосфора, циклоконденсация, 1,4-диоксан, конденсированные гетероциклы, ADME, лекарственное подобие, дизайн лекарств.")]
for a_,b_,c_,d_ in ABS:
    par("**"+a_+"**"+b_,'j',size=11,after=1,indent=False)
    par("**"+c_+"**"+d_,'j',size=11,after=5,indent=False)
gp=doc.add_paragraph(); gp.alignment=WD_ALIGN_PARAGRAPH.CENTER; gp.paragraph_format.space_before=Pt(4); gp.paragraph_format.space_after=Pt(4)
gp._p.append(ga_run); scale_drawings(ga_run,17.0)

# ---------------------------------------------------------------- 1 Introduction
head("1. INTRODUCTION")
par("Pyrimidine and pyrimidinone scaffolds are regarded as molecular platforms of strategic importance in organic synthesis and pharmaceutical chemistry, because they are integral components of nucleobases and of many other biomolecules {{vitaku,kerru}}. Five- and six-membered heterocycles fused with a pyrimidine ring, as well as analogues that are structurally related to natural metabolites, are important synthons in modern drug design and in the optimisation of pharmacokinetic properties {{wang2,kobesy}}. Such scaffolds provide a promising basis for new biologically active compounds, in particular for the treatment of oncological diseases {{vignaroli,hanahan}}.")
par("Recent studies have shown that pyrimidine-based fused heterocycles possess considerable therapeutic potential. Quinazoline, thieno-, pyrrolo-, pyrazolo-, imidazolo- and pyridopyrimidine fragments occur in several FDA-approved antitumour drugs, which illustrates the structural and functional versatility of these scaffolds and the value of bioisosteric replacement {{bozorov,murtazaeva}}. Their biological activities and therapeutic effects, however, differ depending on the molecular structure {{turgunov22}}. From the viewpoint of medicinal chemistry, pyrimidine-based hybrid compounds are promising candidates for anticancer chemotherapy: they may act through prodrug mechanisms or reduce drug resistance at the cellular level {{vignaroli}}. Although the mechanisms underlying their biological effects are not yet fully elucidated, their activity is usually studied in relation to kinase inhibition, interaction with tubulin and *in silico* molecular modelling.")
par("Among the fused pyrimidines, pyrazolo-pyrimidinones occupy a special place because they are isosteres of purines. Pyrazolo[4,3-*d*]pyrimidin-7-ones form the core of the PDE5 inhibitor sildenafil {{terrett}}, and 3,5,7-substituted pyrazolo[4,3-*d*]pyrimidines were developed as selective inhibitors of cyclin-dependent kinases with antiproliferative activity {{jorda}}; related pyrazolo[3,4-*d*]pyrimidines show antiviral activity {{wang1}}. Annulation of a further saturated ring gives rigid tricyclic systems that are aza analogues of quinazolinone alkaloids, which we have studied earlier {{turgunov22,turgunov25,turgunov23}}.")
par("The aim of the present work was to synthesise the new tricyclic compound "+SP+" (**2**) from "+AM+" (**1**) and piperidin-2-one, to prove its structure by spectroscopic methods, and to assess its drug-likeness by *in silico* ADME profiling, in order to evaluate the potential of this scaffold for further functionalisation and medicinal-chemistry applications.")

# ---------------------------------------------------------------- 2 Results
head("2. RESULTS AND DISCUSSION")
sub("2.1. Synthesis")
par("In the first stage of the study, the cyclocondensation of "+AM+" (**1**) with piperidin-2-one in the presence of phosphorus oxychloride (POCl~3~) in 1,4-dioxane gave the fused 2-methylpyrazolo[4,3-*d*]pyrimidinone derivative **2** in 92.4% yield (Scheme 1). This transformation is the key step in the construction of the target tricyclic scaffold and provides a basis for subsequent structural modification.")
par("Phosphorus oxychloride acts as a strong dehydrating and carbonyl-activating reagent. The lactam carbonyl of piperidin-2-one is converted by POCl~3~ into a highly electrophilic imidoyl chloride-type (Vilsmeier-type) intermediate {{liu05}}, which is attacked by the nucleophilic 4-amino group of the pyrazole to give an amidine. The neighbouring methyl ester at C-3 of the pyrazole then acylates the lactam nitrogen intramolecularly with the loss of methanol, closing the pyrimidinone ring. The sequence is therefore an intermolecular condensation followed by an intramolecular ring closure, and the resulting tricyclic product contains a nitrogen-rich, planar framework that can be further functionalised. The proposed pathway is plausible by analogy with POCl~3~-mediated syntheses of tricyclic quinazolinones from lactams {{liu05}}, but the intermediates were not isolated.")
put(ole_par); put(scheme_cap)
spacer(3)
par("After completion of the reaction, the mixture was quenched with ice water, neutralised and extracted with dichloromethane (DCM), which separates the organic product from water-soluble and inorganic components. The organic phase was washed with brine and dried over anhydrous sodium sulfate (Na~2~SO~4~), the solvent was removed under reduced pressure, and the crude product was purified by trituration with petroleum ether and washing with a cold petroleum ether–ethyl acetate mixture. Compound **2** was isolated as a pale yellow solid with a melting point of 228.3–229.1 °C. The synthetic procedure follows our earlier work on fused pyrimidinones {{turgunov25}}.")

sub("2.2. Structural characterisation")
par("The ^1^H NMR spectrum of **2** (Table 1) contains five signals with a total integral of 12 H, in agreement with the molecular formula C~10~H~12~N~4~O. The one-proton singlet at δ 7.74 belongs to the only aromatic proton, H-3 of the pyrazole ring; it is a singlet because there is no vicinal proton. The three-proton singlet at δ 4.25 is the N-methyl group at N-2, shifted downfield by the electron-poor heteroaromatic ring. The four methylene groups of the saturated ring appear as three signals: the NCH~2~ group (H-8, δ 4.05–3.99, t, 2H) is the most deshielded because it is attached to the amide-type nitrogen N-9; the CH~2~ group next to the amidine carbon C-4a (H-5, δ 2.92, t, *J* = 6.7 Hz) lies at lower field than an ordinary methylene group; and the two central CH~2~ groups (H-6 and H-7) overlap in a four-proton multiplet at δ 2.02–1.83. The coupling constant of 6.7 Hz is typical of a flexible six-membered ring.")
tcap("**Table 1.** NMR data of compound **2** (CDCl~3~; ^1^H, 400 MHz; ^13^C, 100 MHz)")
table([["Position","δ~H~ (multiplicity, *J*, integral)","δ~C~","Type"],
 ["2-CH~3~","4.25 (s, 3H)","39.68 or 40.25","CH~3~"],
 ["3","7.74 (s, 1H)","133.96 or 135.58†","CH"],
 ["8 (NCH~2~)","4.05–3.99 (t, 2H)","40.25 or 39.68","CH~2~"],
 ["5 (CH~2~–C=N)","2.92 (t, *J* = 6.7 Hz, 2H)","30.67","CH~2~"],
 ["6, 7 (CH~2~CH~2~)","2.02–1.83 (m, 4H)","20.93, 18.04","CH~2~"],
 ["C=O (10), C-4a (C=N)","–","156.16, 152.84","C"],
 ["C-3a, C-10a","–","135.58 / 133.96, 106.77†","C"]],[4.6,5.6,5.2,2.2],size=10)
par("†Assignments of the sp^2^ carbons are tentative and should be confirmed by HSQC/HMBC. The signal at δ 106.77 is at unusually high field for a pyrazole carbon and is assigned to C-10a.",'j',size=10,before=2,after=4,indent=False)
par("The ^13^C NMR spectrum shows ten signals for the ten carbon atoms of **2**. The five sp^2^ carbons appear at δ 156.16, 152.84, 135.58, 133.96 and 106.77. The two lowest-field signals are assigned to the carbonyl carbon C-10 and the amidine carbon C-4a, the signals at 135.58 and 133.96 to C-3 and C-3a of the pyrazole ring, and the signal at 106.77 to the carbon C-10a, which is bonded to the carbonyl group. The five aliphatic carbons are found at δ 40.25 and 39.68 (N–CH~2~ and N–CH~3~), 30.67 (C-5), 20.93 and 18.04 (C-6 and C-7). The high-resolution mass spectrum shows the [M+H]^+^ ion at *m/z* 205.1085, in excellent agreement with the calculated value of 205.1084 for C~10~H~13~N~4~O^+^ (error < 1 ppm). The melting point of 228.3–229.1 °C (range < 1 °C) indicates a pure, rigid, planar tricyclic compound with a stable crystal lattice. The absence of the methoxy (≈ 3.9 ppm) and NH~2~ signals of **1** confirms that the ester has been consumed and the amine has been converted in the ring closure.")

sub("2.3. In silico ADME profile and drug-likeness")
par("The pharmacokinetic profile of **2** was predicted with SwissADME {{daina17}}; the output is shown in Figure 1. Compound **2** (C~10~H~12~N~4~O, MW 204.23 g/mol) has no rotatable bonds, no hydrogen-bond donors, three hydrogen-bond acceptors, an Fsp^3^ of 0.50 and a TPSA of 52.71 Å^2^. Its lipophilicity is low: the consensus log *P*~o/w~ is 0.25 (iLOGP 1.70, XLOGP3 1.32, WLOGP 0.47, MLOGP 0.51, SILICOS-IT –2.76). All three solubility models classify the compound as soluble (log *S* ESOL –2.38, i.e. 0.85 mg/mL; Ali –2.03; SILICOS-IT –1.73).")
par("The compound fulfils the Lipinski {{lipinski}}, Ghose, Veber {{veber}}, Egan and Muegge filters without any violation, the bioavailability score is 0.55, and the predicted synthetic accessibility is high (2.38 on a scale of 1–10) {{ertl09}}. No PAINS {{baell}} or Brenk alerts were found. The pharmacokinetic block predicts high gastrointestinal absorption, no blood–brain barrier permeation, and no P-glycoprotein substrate behaviour {{daina16}}. Among the cytochrome P450 isoforms, only CYP1A2 is predicted to be inhibited (CYP2C19, CYP2C9, CYP2D6 and CYP3A4 are not), which is typical of small planar aromatic molecules and should be checked experimentally because it may cause interactions with CYP1A2 substrates. The only deviation is the lead-likeness filter (MW < 250), which simply reflects the small size of the molecule and leaves a large reserve for further substitution within the drug-like limits; the bioavailability radar polygon lies inside the optimal (pink) region.")
adm=doc.add_paragraph(); adm.alignment=WD_ALIGN_PARAGRAPH.CENTER; adm.paragraph_format.space_before=Pt(4); adm.paragraph_format.space_after=Pt(2)
adme_runs=adme_runs[:1]
for _i,_r in enumerate(adme_runs):
    adm._p.append(_r); scale_drawings(_r,15.0)
    if _i<len(adme_runs)-1:
        _br=OxmlElement('w:r'); _br.append(OxmlElement('w:br')); adm._p.append(_br)
cap("**Figure 1.** SwissADME output for compound **2** (physicochemical properties, bioavailability radar, solubility, pharmacokinetics, drug-likeness and medicinal chemistry).")

sub("2.4. Prospects for biological activity")
par("The biological activity of **2** has not been tested yet, and the following remarks are structure-based hypotheses for prioritising screening. The pyrazolo[4,3-*d*]pyrimidin-7-one core is the pharmacophore of sildenafil {{terrett}} and of roscovitine-type CDK inhibitors {{jorda}}, so phosphodiesterases and cyclin-dependent kinases are the most logical first targets, and cytotoxicity on cancer cell lines (for example MCF-7, A549, HCT-116) with a non-malignant control would be the first assay. Because deoxyvasicinone-type tricycles are cholinesterase inhibitors {{turgunov22}}, acetylcholinesterase and butyrylcholinesterase should also be tested; note, however, that SwissADME predicts no blood–brain barrier permeation for **2**, which would limit central activity. Since the unsubstituted tricycle is small (MW 204), only moderate activity can be expected, and the main value of **2** is as a scaffold: the methylene groups of the saturated ring and the pyrazole C-3 position can be functionalised (halogenation, aryl coupling, arylidene formation) to give libraries for structure–activity studies.")

# ---------------------------------------------------------------- 3 Experimental
head("3. EXPERIMENTAL")
sub("3.1. General")
par("All reagents and solvents (analytical grade) were obtained from Tansoole.com and Inno-Chem.com and were used without further purification. Reaction progress was monitored by thin-layer chromatography (TLC; GF-254, Qingdao Haiyang Chemical Co., Ltd.) with a ZF-20D black-box UV analyser. Products were purified by column chromatography on silica gel (100–200 mesh; Qingdao Haiyang Chemical Co., Ltd.). ^1^H and ^13^C NMR spectra were recorded on a VARIAN MR-400 spectrometer (400 and 100 MHz) in CDCl~3~ with tetramethylsilane (TMS) as the internal standard. High-resolution mass spectra (HRMS) were measured on an AB SCIEX QSTAR Elite quadrupole time-of-flight mass spectrometer.")
sub("3.2. Synthesis of "+SP+" (2)")
par(AM[0].upper()+AM[1:]+" (**1**; 1 mmol) was dissolved in anhydrous 1,4-dioxane (10 mL) with stirring, and phosphorus oxychloride (2 mmol) was added slowly. The mixture was heated to 80 °C and stirred for 30 min to activate the starting materials; piperidin-2-one (1.2 mmol) was then added, and the reaction mixture was refluxed (bath temperature 110 °C) for 12 h, following the POCl~3~-mediated cyclocondensation procedure for lactams {{liu05}}. TLC showed complete conversion of the starting material. The mixture was cooled to room temperature, quenched with ice-cold water (60 mL) in an ice bath, and the pH was slowly adjusted to 7 with aqueous NaOH solution. The product was extracted with dichloromethane (3 × 30 mL), and the combined organic phase was washed with saturated aqueous NaCl solution (50 mL), dried over anhydrous Na~2~SO~4~ and concentrated. The residue was slurried with petroleum ether (80 mL) and filtered, and the solid was washed with a cold (–20 °C) petroleum ether–ethyl acetate mixture (30:1, v/v) to give compound **2** as a pale yellow solid (92.4% yield).")
par("**Compound 2.** Melting point 228.3–229.1 °C. ^1^H NMR (400 MHz, CDCl~3~) δ 7.74 (s, 1H), 4.25 (s, 3H), 4.05–3.99 (t, 2H), 2.92 (t, *J* = 6.7 Hz, 2H), 2.02–1.83 (m, 4H). ^13^C NMR (100 MHz, CDCl~3~) δ 156.16, 152.84, 135.58, 133.96, 106.77, 40.25, 39.68, 30.67, 20.93, 18.04. HRMS (ESI): [M+H]^+^ calcd for C~10~H~13~N~4~O 205.1084; found 205.1085.",indent=False)
sub("3.3. Computational ADME profiling")
par("The structure of **2** was encoded as a SMILES string (Cn1cc2c(n1)c(=O)n1c(n2)CCCC1) and submitted to the SwissADME web tool {{daina17}} to calculate physicochemical descriptors, lipophilicity (iLOGP, XLOGP3, WLOGP, MLOGP and SILICOS-IT), water solubility (ESOL, Ali and SILICOS-IT models), pharmacokinetics (gastrointestinal absorption and blood–brain barrier permeation by the BOILED-Egg model {{daina16}}, P-glycoprotein substrate status and inhibition of CYP isoforms), drug-likeness (Lipinski {{lipinski}}, Ghose, Veber {{veber}}, Egan and Muegge rules, bioavailability score) and medicinal-chemistry alerts (PAINS {{baell}}, Brenk, lead-likeness and synthetic accessibility {{ertl09}}). All values are computational predictions and not experimental data.")

# ---------------------------------------------------------------- 4 Conclusion
head("4. CONCLUSION")
par("The new tricyclic compound "+SP+" (**2**) was synthesised in 92.4% yield by POCl~3~-mediated cyclocondensation of "+AM+" with piperidin-2-one in 1,4-dioxane. Its structure was proven by melting point, ^1^H and ^13^C NMR spectra and HRMS, and the NMR data were interpreted in detail. The method is simple and efficient and provides a practical route to fused nitrogen-containing heterocycles of interest in organic and medicinal chemistry. The calculated ADME profile shows that **2** is a drug-like, soluble and well-absorbed scaffold without PAINS or Brenk alerts, with potential CYP1A2 inhibition as the main point to be checked. The reaction conditions can still be optimised, and the biological evaluation (kinase, phosphodiesterase and cholinesterase assays, cytotoxicity) and the preparation of substituted derivatives are the next steps.")
head("ACKNOWLEDGEMENTS")
par("The research work was carried out on the basis of the practical project No. ALM-202310062530 on the topic “Organization of a laboratory for the development of anticancer drugs” implemented at Sharof Rashidov Samarkand State University. The authors express their deep gratitude for the direct assistance provided in conducting the experiments described in this article.")

head("REFERENCES")
for i,k in enumerate(order,1):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    pf=p.paragraph_format; pf.left_indent=Cm(0.9); pf.first_line_indent=Cm(-0.9); pf.space_after=Pt(1); pf.line_spacing_rule=WD_LINE_SPACING.SINGLE
    r=p.add_run(f"{i}.  {REFS[k]}"); setfont(r,11)
print('unused',[k for k in REFS if k not in order],'total',len(order))
fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=fp.add_run()
for t,tx in (('begin',None),('instr',' PAGE '),('end',None)):
    if t=='instr':
        e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=tx
    else:
        e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),t)
    r._r.append(e)
OUT='/home/user/Drugs-/DSc/OAK/Maqola_POCl3_pirazolopirimidinon_EN.docx'
doc.save(OUT); print('saved',OUT)
