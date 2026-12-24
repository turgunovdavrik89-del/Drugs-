import copy,re,docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
SRC='/home/user/Drugs-/DSc/OAK/Maqola_OAK5_SwissTargetPrediction.docx'
d=docx.Document(SRC); body=d.element.body; b=list(body.iterchildren())
XS='{http://www.w3.org/XML/1998/namespace}space'
def mkrun(text,fmt='',sz='22'):
    r=OxmlElement('w:r'); rp=OxmlElement('w:rPr')
    if 'b' in fmt: rp.append(OxmlElement('w:b'))
    if 'i' in fmt: rp.append(OxmlElement('w:i'))
    s=OxmlElement('w:sz'); s.set(qn('w:val'),sz); rp.append(s)
    if 'u' in fmt or 'd' in fmt:
        v=OxmlElement('w:vertAlign'); v.set(qn('w:val'),'superscript' if 'u' in fmt else 'subscript'); rp.append(v)
    r.append(rp); t=OxmlElement('w:t'); t.text=text; t.set(XS,'preserve'); r.append(t); return r
def segs(s):
    out=[]
    for tok in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|\^[^^]+\^|~[^~]+~)',s):
        if not tok: continue
        if tok.startswith('**'): out.append((tok[2:-2],'b'))
        elif tok.startswith('*'): out.append((tok[1:-1],'i'))
        elif tok.startswith('^'): out.append((tok[1:-1],'u'))
        elif tok.startswith('~'): out.append((tok[1:-1],'d'))
        else: out.append((tok,''))
    return out
def fill(p,s,base='',sz='22'):
    for ch in list(p):
        if ch.tag!=qn('w:pPr'): p.remove(ch)
    for t,f in segs(s): p.append(mkrun(t,base+f,sz))
def newp(tpl,s,base='',sz='22'):
    p=OxmlElement('w:p'); p.append(copy.deepcopy(tpl.find(qn('w:pPr')))); fill(p,s,base,sz); return p
SP="1-methyl-5,6,7,8-tetrahydropyrazolo[4,3-*d*]pyrido[1,2-*a*]pyrimidin-10(1*H*)-one"
T={}
T[14]="Nitrogen-containing fused heterocyclic compounds are among the most important classes of modern organic and medicinal chemistry [1]. Representatives of this class are distinguished by high biological activity, structural diversity and the ability to interact selectively with biological macromolecules [2]. In particular, pyrazolopyrimidine derivatives are widely studied in medicinal chemistry because of their antiviral, antibacterial, anti-inflammatory, antitumour and enzyme-inhibitory properties [3]. In recent years, their structural modification has been regarded as one of the effective ways of improving pharmacological properties [4]. Chemical modification of fused heterocyclic systems makes it possible to create new biologically active compounds and is important in drug design [5]. In this respect, the introduction of functional groups into the pyrazolopyrimidine core, especially by condensation reactions with aromatic aldehydes, attracts particular scientific interest [6]. One of the efficient approaches to pyrazolopyrimidines is the cyclocondensation of amino-substituted heterocycles with carbonyl compounds [7]; such reactions give fused heterocyclic systems with high selectivity [8, 9]."
T[15]="The synthesis of new derivatives and the determination of their structures remain topical tasks in this field [10, 11]. It has been reported that tricyclic pyrazolopyrimidinones undergo condensation with aromatic aldehydes by a Knoevenagel-type mechanism and that the resulting compounds show high biological activity [12, 13]. Among aromatic aldehydes, 4-nitrobenzaldehyde is distinguished by the high electrophilicity of its carbonyl carbon, caused by the strongly electron-withdrawing nitro group, and is therefore a reactive partner in condensations with substrates bearing an active methylene group."
T[16]="The aim of this work was to synthesise the pyrazolo[4,3-*d*]pyrido[1,2-*a*]pyrimidine core starting from an amino-substituted pyrazole (methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate), to condense it with 4-nitrobenzaldehyde to obtain the (*E*)-5-(4-nitrobenzylidene) derivative, and to study the physicochemical and spectral properties of the products. In addition, the potential biological targets of the scaffold were predicted *in silico* with the SwissTargetPrediction tool [14, 15]."
T[18]="The target (*E*)-1-methyl-5-(4-nitrobenzylidene)-5,6,7,8-tetrahydropyrazolo[4,3-*d*]pyrido[1,2-*a*]pyrimidin-10(1*H*)-one (**5**) was obtained in two steps. In the first step, methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate (**1**) and piperidin-2-one (**2**) were subjected to cyclocondensation to give "+SP+" (**3**). Phosphorus oxychloride was used as the cyclising reagent and 1,4-dioxane as the solvent; the reaction was carried out at 100 °C for 8 h and monitored by thin-layer chromatography (TLC) (Scheme 1). Compound **3** was isolated in 61% yield."
T[21]="In the second step, the active methylene group of compound **3** (at C-5, adjacent to the C=N bond) was condensed with 4-nitrobenzaldehyde (**4**) under basic conditions, namely with sodium hydroxide in methanol at 65 °C for 6 h, to give (*E*)-1-methyl-5-(4-nitrobenzylidene)-5,6,7,8-tetrahydropyrazolo[4,3-*d*]pyrido[1,2-*a*]pyrimidin-10(1*H*)-one (**5**) (Scheme 2). The strongly electron-withdrawing nitro group of the aldehyde increases the electrophilicity of the carbonyl carbon, which favours the Knoevenagel-type condensation."
T[20]="**Scheme 1.** Synthesis of pyrazolopyrimidinone **3**"
T[23]="**Scheme 2.** Condensation of compound **3** with 4-nitrobenzaldehyde"
T[24]="The effects of the solvent, base, temperature and reaction time on the yield were studied (Table 1)."
T[28]="According to Table 1, the highest yield (52%) in the condensation of **3** with aldehyde **4** was observed in methanol with NaOH at 65 °C for 8 h (entry 2). Under these conditions, prolonging the reaction time from 6 h to 8 h increased the yield from 45% to 52% (entries 1 and 2), whereas in ethanol (78 °C, 10 h) or with KOH (65 °C, 10 h) the yield decreased to 35% and 38%, respectively (entries 3 and 4). The structures of compounds **3** and **5** were characterised by ^1^H and ^13^C NMR and HRMS (ESI) data (Experimental)."
T[29]="Prediction of potential biological targets with SwissTargetPrediction"
T[30]="To assess the potential biological targets of the synthesised compound **3**, an *in silico* prediction was performed with the SwissTargetPrediction web server [14, 15]. Based on the 2D/3D similarity of the molecule to known bioactive ligands, the program ranked 100 putative human protein targets by probability (Figures 1 and 2). The probability values are low to moderate (0.030–0.387); the highest value was obtained for the adenosine A3 receptor (ADORA3, 0.387), followed by HDAC6 (0.273), the KCNH2 potassium channel (0.220) and PDE7A (0.213)."
T[31]="The most characteristic target class was the phosphodiesterases: of the 12 predicted isoforms (PDE1A/B/C, PDE2A, PDE4B/D, PDE5A, PDE7A/B, PDE9A, PDE10A, PDE11A), five (PDE7A, PDE1C, PDE1B, PDE1A and PDE9A) were among the ten top-ranked targets. This pattern may be explained by the purine-like (cyclic-nucleotide-like) structure of the pyrazolo[4,3-*d*]pyrimidinone core and its resemblance to the PDE5-inhibiting pharmacophore of sildenafil [16]; the affinity for adenosine receptors may likewise be related to this purine mimicry. Kinases (17 targets, including JAK1/2/3, TYK2, mTOR, AURKA, PLK1 and PI3K isoforms), the PARP family (PARP1, PARP2 and tankyrases; 0.088–0.159) and histone deacetylases (HDAC6, HDAC8, HDAC1) are targets of current oncological interest; this agrees with the known kinase-inhibitory activity of pyrazolo[4,3-*d*]pyrimidines [17]. The cholinesterases (AChE 0.154; BChE 0.043) point to a possible neurological direction."
T[32]="At the same time, all probabilities are below 0.4, and for most targets they lie in the range 0.03–0.05, so the reliability of the prediction is limited. The results are a similarity-based computational inference and do not prove activity. Particular attention should be paid to the KCNH2 (hERG) potassium channel: its high predicted probability calls for an assessment of the cardiotoxicity risk. Enzymatic and cell-based assays on the most promising targets (PDEs, ADORA3, kinases, PARP) and a repetition of the prediction for the 4-nitrobenzylidene derivative (**5**) are advisable."
T[34]="**Figure 1.** SwissTargetPrediction results: (A) the 15 targets with the highest probability; (B) distribution of the 100 predicted targets by protein class (the maximum probability within each class is given in parentheses)."
T[36]="**Figure 2.** Output of the SwissTargetPrediction web server: query molecule (compound **3**) and share of the predicted targets by class."
T[38]="**General procedure for the preparation of 3.** Methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate (**1**) (1 mmol) was dissolved in anhydrous 1,4-dioxane (5 mL). Piperidin-2-one (**2**) (1.2 mmol) was added to the solution, followed by dropwise addition of the cyclising reagent phosphorus oxychloride (POCl~3~) (1.5 mmol). The reaction mixture was heated at 100 °C for 8 h and monitored regularly by thin-layer chromatography (TLC). After completion of the reaction, water was added and the mixture was neutralised to pH 7. The mixture was extracted with ethyl acetate (3 × 25 mL), and the organic phase was dried over anhydrous sodium sulfate. Compound **3** was obtained and purified by column chromatography (EA/PE = 3:1)."
T[40]="Yield 61%, white solid, m.p. 235–236 °C. *R*~f~ = 0.38 (EA/PE = 3:1). ^1^H NMR (400 MHz, CDCl~3~) δ 7.91 (s, 1H), 3.98 (s, 3H), 3.95 (t, *J* = 6.0 Hz, 2H), 2.89 (t, *J* = 6.6 Hz, 2H), 1.90–1.85 (m, 4H). ^13^C NMR (100 MHz, CDCl~3~) δ 159.48, 158.41, 157.56, 128.39, 105.94, 41.32, 40.54, 32.18, 22.28, 19.30. HRMS (ESI): calcd for C~10~H~13~N~4~O [M+H]^+^ 205.1084, found 205.1076."
T[41]="**General procedure for the preparation of 5.** Compound **3** (1 mmol) and 4-nitrobenzaldehyde (**4**) (1.2 mmol) were dissolved in methanol (5 mL). Sodium hydroxide (2 mmol) was added to the solution. The reaction mixture was heated at 65 °C for 6 h, and the progress of the reaction was monitored by TLC. After completion of the reaction, the mixture was cooled to room temperature and the solvent was evaporated. The crude product (**5**) was purified by column chromatography (EA/PE = 3:1)."
T[42]="**In silico target prediction.** Potential biological targets were predicted with the SwissTargetPrediction web server (www.swisstargetprediction.ch) [14, 15]: the structure of the compound was submitted and human (*Homo sapiens*) proteins were selected as targets; the results were sorted by decreasing probability, the targets were grouped by protein class, and the diagram was drawn with Python (Matplotlib). The predictions are computational results and not experimental data."
T[45]="In conclusion, "+SP+" (**3**) was synthesised in 61% yield from methyl 4-amino-1-methyl-1*H*-pyrazole-5-carboxylate and piperidin-2-one in the presence of phosphorus oxychloride. Its condensation with 4-nitrobenzaldehyde in methanol in the presence of NaOH gave the (*E*)-5-(4-nitrobenzylidene) derivative (**5**) in 52% yield; the optimal conditions were selected by varying the solvent, base, temperature and reaction time (Table 1). The structures of the compounds were characterised by ^1^H and ^13^C NMR spectroscopy (chemical shifts of the proton and carbon atoms), high-resolution mass spectrometry (HRMS, molecular mass) and melting point data. The proposed approach allows modification through the active methylene group at position 5 by Knoevenagel-type condensation with various aromatic aldehydes. It can serve as a scientific basis for obtaining new substituted derivatives, studying their electronic and steric properties and the targeted optimisation of biological activity. The *in silico* analysis with SwissTargetPrediction showed the affinity of the scaffold for phosphodiesterases, adenosine receptors, kinases and members of the PARP family (highest probability 0.387, ADORA3); these results are tentative and require experimental biological verification."
for i,s in T.items():
    el=b[i]
    if i in (20,23,34,36,29):
        # keep bold for label via markup; subheading bold
        fill(el,s,'b' if i==29 else '')
    else: fill(el,s)
# paragraph 43: run-level translation
for r in b[43].iter(qn('w:t')):
    r.text=r.text.replace('YaMR','NMR').replace('o‘lchangan qiymatni kiriting','enter the measured value')
# table
tb=d.tables[0]
tr={'№':'№','Erituvchi':'Solvent','Asos':'Base','Harorat (°C)':'Temperature (°C)','Vaqt (soat)':'Time (h)','Unum (%)':'Yield (%)','Metanol':'Methanol','Etanol':'Ethanol'}
for row in tb.rows:
    for c in row.cells:
        p=c.paragraphs[0]; full=''.join(r.text for r in p.runs).strip()
        if full in tr and p.runs:
            p.runs[0].text=tr[full]
            for r in p.runs[1:]: r.text=''
fill(b[25],"**Table 1**"); b[26].getparent()
fill(b[26],"**Optimization of the conditions for the condensation of compound 3 with 4-nitrobenzaldehyde**")
# titles
fill(b[1],"PYRAZOLO[4,3-*d*]PYRIDO[1,2-*a*]PYRIMIDIN-10-ONE DERIVATIVES: SYNTHESIS AND *IN SILICO* PREDICTION OF POTENTIAL BIOLOGICAL TARGETS WITH SWISSTARGETPREDICTION",'b')
uz=newp(b[1],"PIRAZOLO[4,3-*d*]PIRIDO[1,2-*a*]PIRIMIDIN-10-ON HOSILALARINING SINTEZI VA SwissTargetPrediction ASOSIDA POTENTSIAL BIOLOGIK NISHONLARINI *IN SILICO* BASHORAT QILISH",'b','20')
ru=newp(b[1],"СИНТЕЗ ПРОИЗВОДНЫХ ПИРАЗОЛО[4,3-*d*]ПИРИДО[1,2-*a*]ПИРИМИДИН-10-ОНА И *IN SILICO* ПРОГНОЗ ПОТЕНЦИАЛЬНЫХ БИОЛОГИЧЕСКИХ МИШЕНЕЙ С ПОМОЩЬЮ SWISSTARGETPREDICTION",'b','20')
b[1].addnext(uz); uz.addnext(ru)
# English abstract + keywords first
b[6].addprevious(b[10]); b[6].addprevious(b[11])
OUT='/home/user/Drugs-/DSc/OAK/Maqola_OAK5_SwissTargetPrediction_EN.docx'
d.save(OUT); print(OUT)
