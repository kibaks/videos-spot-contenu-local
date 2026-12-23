"""Export / import du tableau de validation des traductions.
  python3 xlsx_io.py export  -> ../../livrables/langues/Validation_traductions_contenu_local.xlsx
  python3 xlsx_io.py import <fichier.xlsx>  -> met à jour ln/sw/lu/kg.json avec les colonnes « Correction »
"""
import json, sys, os, re
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
D=os.path.dirname(os.path.abspath(__file__))
LG=[('ln','Lingala'),('sw','Swahili'),('lu','Tshiluba'),('kg','Kikongo')]
OUT=os.path.join(D,'../../livrables/langues/Validation_traductions_contenu_local.xlsx')
def load(l): return json.load(open(os.path.join(D,f'{l}.json'),encoding='utf8'))
def flat(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items(): yield from flat(v,f'{p}.{k}' if p else k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from flat(v,f'{p}[{i}]')
    else: yield p,o
SKIP=re.compile(r'(^scene|^sub[t_]|^durs|^ui\.fin\.(site|contact)|^ui\.cal\.(day|ord|year)|\.st_pat\.[nr][12]|\.chips\[\d+\]\[1\]$|^lang$|^name$|^ui\.draft$|pubFull|privFull)')
LABEL={'subs':'Voix off / sous-titres','tx':'Texte à l’écran','ui':'Graphisme'}
def setp(o,path,val):
    toks=re.findall(r'[^.\[\]]+|\[\d+\]',path); cur=o
    for t in toks[:-1]: cur=cur[int(t[1:-1])] if t.startswith('[') else cur[t]
    t=toks[-1]
    if t.startswith('['): cur[int(t[1:-1])]=val
    else: cur[t]=val
def export():
    F=load('fr'); F['subs']={c:F['subs_vo'][c] for c in F['subs']}; fr=dict(flat(F)); data={l:dict(flat(load(l))) for l,_ in LG}
    wb=Workbook()
    hdr=Font(bold=True,color='FFFFFF'); fill=PatternFill('solid',fgColor='1D4D93'); corr=PatternFill('solid',fgColor='FFF4D6')
    thin=Side(style='thin',color='D0D7E2')
    info=wb.active; info.title='Mode d’emploi'
    for i,t in enumerate(['VALIDATION DES TRADUCTIONS — Spot « Contenu local » (ARMP)','',
      'Les traductions sont des PROJETS DE TRAVAIL : chaque ligne doit être relue par un traducteur natif.',
      'Remplir uniquement la colonne « Correction » quand la proposition doit changer (laisser vide si elle est validée).',
      'Conserver les balises <span …>…</span> : elles marquent les mots mis en couleur à l’écran.',
      'Les noms officiels (ARMP, ARSP, Autorité de Régulation…), les titres des autorités et la référence « N° 26/018 » restent en français.',
      'Voix off : viser une durée de lecture proche du français (même temps d’antenne par phrase).',
      'Une fois rempli, le fichier se réimporte automatiquement : python3 build/i18n/xlsx_io.py import <fichier>.']):
        info.cell(row=i+1,column=1,value=t).font=Font(bold=(i==0),size=13 if i==0 else 11,color='1D4D93' if i==0 else '1F2D45')
    info.column_dimensions['A'].width=130
    for l,name in LG:
        ws=wb.create_sheet(name)
        cols=['Clé','Type','Français (référence)',f'{name} — proposition',f'{name} — correction','Commentaire']
        for j,c in enumerate(cols,1):
            x=ws.cell(row=1,column=j,value=c); x.font=hdr; x.fill=fill; x.alignment=Alignment(vertical='center',wrap_text=True)
        r=2
        for k,v in data[l].items():
            if SKIP.search(k) or not isinstance(v,str): continue
            vals=[k,LABEL.get(k.split('.')[0],''),fr.get(k,''),v,'','']
            for j,val in enumerate(vals,1):
                x=ws.cell(row=r,column=j,value=val); x.alignment=Alignment(wrap_text=True,vertical='top'); x.border=Border(bottom=thin)
                if j==5: x.fill=corr
            r+=1
        for c,w in zip('ABCDEF',[24,18,60,60,60,30]): ws.column_dimensions[c].width=w
        ws.freeze_panes='C2'
    wb.save(OUT); print('export ->',OUT)
def imp(path):
    wb=load_workbook(path)
    for l,name in LG:
        if name not in wb.sheetnames: continue
        o=load(l); n=0
        for row in wb[name].iter_rows(min_row=2,values_only=True):
            if row and row[0] and row[4] and str(row[4]).strip():
                setp(o,row[0],str(row[4]).strip()); n+=1
        json.dump(o,open(os.path.join(D,f'{l}.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1); print(name,n,'corrections importées')
if __name__=='__main__':
    export() if sys.argv[1]=='export' else imp(sys.argv[2])
