from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from datetime import date

BLACK="FF111111"; RED="FFC20E0E"; WHITE="FFFFFFFF"; LIGHT="FFF2F2F4"; YELLOW="FFFFF7D6"; GREENT="FF1A7A1A"
ARIAL=lambda **k: Font(name="Arial", **k)
thin=Side(style="thin", color="FFD9D9DE")
BORD=Border(left=thin,right=thin,top=thin,bottom=thin)
CENTER=Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT=Alignment(horizontal="left", vertical="center", wrap_text=True)

wb=Workbook()

def header_row(ws, row, headers, widths):
    for i,(h,w) in enumerate(zip(headers,widths),1):
        c=ws.cell(row=row, column=i, value=h)
        c.font=ARIAL(bold=True, color=WHITE, size=10); c.fill=PatternFill("solid", fgColor=BLACK)
        c.alignment=CENTER; c.border=BORD
        ws.column_dimensions[get_column_letter(i)].width=w

def title(ws, text, span):
    ws.merge_cells(start_row=1,start_column=1,end_row=1,end_column=span)
    c=ws.cell(row=1,column=1,value=text); c.font=ARIAL(bold=True,size=16,color=RED); c.alignment=LEFT
    ws.row_dimensions[1].height=26

# ============================ LISTAS (hidden) ============================
lst=wb.active; lst.title="Listas"
lst["A1"]="Trilhas"; lst["B1"]="Camadas"; lst["C1"]="SimNao"
for c in ("A1","B1","C1"): lst[c].font=ARIAL(bold=True)
trilhas=["Performance","Competição","Defesa Pessoal","Kids","Sênior 50+","Particular"]
camadas=["G0","G1","G2","G3","G4+"]
simnao=["Sim","Não","Parcial"]
for i,v in enumerate(trilhas,2): lst[f"A{i}"]=v
for i,v in enumerate(camadas,2): lst[f"B{i}"]=v
for i,v in enumerate(simnao,2): lst[f"C{i}"]=v

# ============================ ALUNOS ============================
al=wb.create_sheet("Alunos")
title(al,"RUBÃO TEAM · Acompanhamento de Alunos por Camada (GROUNDWORK)", 12)
al["A2"]="Preencha a partir da linha 4. As colunas em fundo claro são automáticas. Linhas EX = exemplos (apague)."
al["A2"].font=ARIAL(italic=True, size=9, color="FF8A8A90")
heads=["ID","Nome do aluno","WhatsApp","Trilha (objetivo)","Início","Camada atual","Última avaliação","Faltas seguidas","Conexões 1º mês","Sinal de retenção (auto)","Próximo passo","Observações"]
widths=[7,22,16,16,11,12,13,9,9,30,24,26]
header_row(al,3,heads,widths)
al.freeze_panes="A4"

FIRST,LAST=4,203
# exemplos
samples=[
 ["EX1","Ana (exemplo)","(61) 90000-0001","Defesa Pessoal",date(2026,4,20),"G0",date(2026,5,25),0,3,"","Avaliar p/ G1","Acolhida, evolução boa"],
 ["EX2","Bruno (exemplo)","(61) 90000-0002","Performance",date(2026,3,10),"G1",date(2026,5,1),2,2,"","Check-in (faltas)","Sumiu 2 aulas seguidas"],
 ["EX3","Caio (exemplo)","(61) 90000-0003","Competição",date(2025,9,1),"G3",date(2026,4,15),0,5,"","Preparar campeonato","Atleta dedicado"],
 ["EX4","Dora (exemplo)","(61) 90000-0004","Sênior 50+",date(2026,5,20),"G0","",0,1,"","Apresentar training buddy","Recém-chegada"],
]
for r,row in enumerate(samples, FIRST):
    for c,val in enumerate(row,1):
        cell=al.cell(row=r,column=c,value=val); cell.border=BORD; cell.font=ARIAL(size=10)
        cell.alignment=LEFT if c in (2,3,11,12) else CENTER
        if c in (5,7) and isinstance(val,date): cell.number_format="dd/mm/yyyy"

# fórmula Sinal de retenção (col J=10) + bordas/formatação em todas as linhas
for r in range(FIRST,LAST+1):
    j=al.cell(row=r,column=10)
    j.value=(f'=IF(B{r}="","",'
             f'IF(H{r}>=2,"⚠️ Risco — check-in em 48h",'
             f'IF(AND(N(I{r})<3,(TODAY()-N(E{r}))<=45),"🔸 Poucas conexões (1º mês)","✅ OK")))')
    j.fill=PatternFill("solid",fgColor=LIGHT); j.font=ARIAL(size=10); j.alignment=CENTER; j.border=BORD
    # bordas leves nas células de entrada das linhas vazias
    if r>FIRST+len(samples)-1:
        for c in range(1,13):
            cc=al.cell(row=r,column=c); cc.border=BORD; cc.font=ARIAL(size=10)
            cc.alignment=LEFT if c in (2,3,11,12) else CENTER
            if c in (5,7): cc.number_format="dd/mm/yyyy"

# validações
dv_tr=DataValidation(type="list", formula1="=Listas!$A$2:$A$7", allow_blank=True)
dv_cm=DataValidation(type="list", formula1="=Listas!$B$2:$B$6", allow_blank=True)
al.add_data_validation(dv_tr); al.add_data_validation(dv_cm)
dv_tr.add(f"D{FIRST}:D{LAST}"); dv_cm.add(f"F{FIRST}:F{LAST}")

# ============================ DASHBOARD ============================
db=wb.create_sheet("Dashboard")
title(db,"RUBÃO TEAM · Painel de Acompanhamento", 6)
db["A2"]="Atualiza automaticamente conforme você preenche a aba Alunos."
db["A2"].font=ARIAL(italic=True,size=9,color="FF8A8A90")
for col,w in zip("ABCDEF",[26,12,3,26,12,20]): db.column_dimensions[col].width=w

def kpi(cell_label,cell_val,label,formula,fmt=None,fill=LIGHT):
    l=db[cell_label]; l.value=label; l.font=ARIAL(bold=True,size=10); l.alignment=LEFT; l.fill=PatternFill("solid",fgColor=fill); l.border=BORD
    v=db[cell_val]; v.value=formula; v.font=ARIAL(bold=True,size=12,color=BLACK); v.alignment=CENTER; v.border=BORD
    if fmt: v.number_format=fmt

RNG=f"Alunos!$B${FIRST}:$B${LAST}"
db["A4"]="VISÃO GERAL"; db["A4"].font=ARIAL(bold=True,size=12,color=RED)
kpi("A5","B5","Total de alunos ativos", f'=COUNTA({RNG})')
kpi("A6","B6","Em risco (2+ faltas seguidas)", f'=COUNTIF(Alunos!$H${FIRST}:$H${LAST},">=2")',fill=YELLOW)
kpi("A7","B7","Poucas conexões 1º mês (<3)", f'=COUNTIF(Alunos!$I${FIRST}:$I${LAST},"<3")',fill=YELLOW)
kpi("A8","B8","% em risco", f'=IF(B5=0,0,B6/B5)',fmt="0.0%")

db["A10"]="POR CAMADA (GROUNDWORK)"; db["A10"].font=ARIAL(bold=True,size=12,color=RED)
for i,cm in enumerate(camadas):
    kpi(f"A{11+i}",f"B{11+i}",cm, f'=COUNTIF(Alunos!$F${FIRST}:$F${LAST},"{cm}")')

db["D4"]="POR TRILHA (OBJETIVO)"; db["D4"].font=ARIAL(bold=True,size=12,color=RED)
for i,tr in enumerate(trilhas):
    kpi(f"D{5+i}",f"E{5+i}",tr, f'=COUNTIF(Alunos!$D${FIRST}:$D${LAST},"{tr}")')

db["D12"]="LEMBRETES DE RETENÇÃO (pesquisa)"; db["D12"].font=ARIAL(bold=True,size=11,color=RED)
notes=["• 2 faltas seguidas = check-in pessoal em 48h","• Meta: 3 conexões sociais no 1º mês","• Camada dominada = reconhecimento visível","• Os primeiros 90 dias são o produto"]
for i,n in enumerate(notes):
    db.merge_cells(start_row=13+i,start_column=4,end_row=13+i,end_column=6)
    c=db.cell(row=13+i,column=4,value=n); c.font=ARIAL(size=9); c.alignment=LEFT

# ============================ AVALIAÇÃO G0 -> G1 ============================
av=wb.create_sheet("Avaliação G0→G1")
title(av,"RUBÃO TEAM · Avaliação G0 → G1 (GROUNDWORK)", 4)
for col,w in zip("ABCD",[5,52,16,22]): av.column_dimensions[col].width=w
av["A3"]="Aluno avaliado:"; av["A3"].font=ARIAL(bold=True)
av.merge_cells("B3:C3"); av["B3"].fill=PatternFill("solid",fgColor=YELLOW); av["B3"].border=BORD
av["A4"]="Data:"; av["A4"].font=ARIAL(bold=True); av["B4"].number_format="dd/mm/yyyy"; av["B4"].fill=PatternFill("solid",fgColor=YELLOW); av["B4"].border=BORD

dv_sn=DataValidation(type="list", formula1='"Sim,Não"', allow_blank=True)
dv_snp=DataValidation(type="list", formula1='"Sim,Não,Parcial"', allow_blank=True)
av.add_data_validation(dv_sn); av.add_data_validation(dv_snp)

def block(start_row, titletxt, items, dv, eliminatorio=False):
    c=av.cell(row=start_row,column=1,value=titletxt); c.font=ARIAL(bold=True,size=11,color=RED)
    av.merge_cells(start_row=start_row,start_column=1,end_row=start_row,end_column=4)
    h=["#","Critério","Resultado",""]
    for i,t in enumerate(h[:3],1):
        cc=av.cell(row=start_row+1,column=i,value=t); cc.font=ARIAL(bold=True,color=WHITE,size=10)
        cc.fill=PatternFill("solid",fgColor=BLACK); cc.alignment=CENTER; cc.border=BORD
    r=start_row+2
    for i,it in enumerate(items,1):
        av.cell(row=r,column=1,value=i).alignment=CENTER
        cc=av.cell(row=r,column=2,value=it); cc.alignment=LEFT; cc.font=ARIAL(size=10); cc.border=BORD
        res=av.cell(row=r,column=3); res.fill=PatternFill("solid",fgColor=YELLOW); res.alignment=CENTER; res.border=BORD
        av.cell(row=r,column=1).border=BORD
        dv.add(res); r+=1
    return r  # primeira linha após o bloco

# Bloco A
A_items=["Sabe bater (tap) e respeita o tap do colega","Quedas/ukemi protegendo a cabeça","Levantar com segurança (technical stand-up)","Conhece a etiqueta e higiene do tatame"]
rA=block(6,"BLOCO A — Segurança (ELIMINATÓRIO: todos = Sim)",A_items,dv_sn)
A_rng=f"C8:C{rA-1}"
# Bloco B
B_items=["Shrimp (fuga de quadril) p/ os dois lados","Ponte (bridge/upa) com transferência de peso","Postura na guarda fechada","Nomeia 4 posições (montada, side, guarda, costas)","Pegadas básicas (gola e manga)"]
rB=block(rA+1,"BLOCO B — Fundamentos técnicos",B_items,dv_snp)
# Bloco C
C_items=["Transição entre posições sem travar","Base e equilíbrio (não cai à toa)"]
rC=block(rB+1,"BLOCO C — Movimentação",C_items,dv_snp)
BC_rng=f"C{rA+3}:C{rC-1}"
# Bloco D
D_items=["Assiduidade consistente nas últimas semanas","Respeito, disciplina e companheirismo","Treina com segurança com níveis diferentes"]
rD=block(rC+1,"BLOCO D — Comportamento (qualitativo)",D_items,dv_snp)
D_rng=f"C{rC+3}:C{rD-1}"

# Resultado automático
res_row=rD+1
av.cell(row=res_row,column=1,value="RESULTADO").font=ARIAL(bold=True,size=12,color=RED)
av.merge_cells(start_row=res_row,start_column=1,end_row=res_row,end_column=4)
def resline(r,label,formula,fmt=None):
    l=av.cell(row=r,column=2,value=label); l.font=ARIAL(bold=True,size=10); l.alignment=LEFT; l.border=BORD
    v=av.cell(row=r,column=3,value=formula); v.font=ARIAL(bold=True,size=10); v.alignment=CENTER; v.border=BORD; v.fill=PatternFill("solid",fgColor=LIGHT)
    if fmt: v.number_format=fmt
resline(res_row+1,"Bloco A (segurança)",
        f'=IF(COUNTBLANK({A_rng})>0,"Preencher",IF(COUNTIF({A_rng},"Não")>0,"⛔ RETIDO","✅ OK"))')
resline(res_row+2,"% domínio (Blocos B+C)",
        f'=IF(COUNTA({BC_rng})=0,0,COUNTIF({BC_rng},"Sim")/7)',fmt="0%")
resline(res_row+3,"Bloco D (comportamento)",
        f'=IF(COUNTBLANK({D_rng})>0,"Preencher",IF(COUNTIF({D_rng},"Não")>0,"Atenção","✅ OK"))')
resline(res_row+4,"VEREDITO FINAL",
        f'=IF(OR(C{res_row+1}="Preencher",C{res_row+3}="Preencher"),"Preencher avaliação",'
        f'IF(C{res_row+1}<>"✅ OK","⛔ Retido (segurança)",'
        f'IF(AND(C{res_row+2}>=0.9,C{res_row+3}="✅ OK"),"✅ APROVADO p/ Layer 1",'
        f'"🔁 Em consolidação")))')
av.cell(row=res_row+4,column=3).font=ARIAL(bold=True,size=12,color=GREENT)

av["A"+str(res_row+6)]="Regra: Bloco A 100% Sim + ≥90% em B/C + Bloco D OK = aprovado. Qualquer 'Não' no Bloco A = retido (inegociável)."
av.cell(row=res_row+6,column=1).font=ARIAL(italic=True,size=9,color="FF8A8A90")
av.merge_cells(start_row=res_row+6,start_column=1,end_row=res_row+6,end_column=4)

lst.sheet_state="hidden"
wb.move_sheet("Dashboard", -(wb.sheetnames.index("Dashboard")))  # Dashboard primeiro
wb.active=wb.sheetnames.index("Dashboard")
wb.save("../Acompanhamento_Alunos_GROUNDWORK.xlsx")
print("OK: Acompanhamento_Alunos_GROUNDWORK.xlsx")
