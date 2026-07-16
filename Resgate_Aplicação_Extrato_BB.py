import json
import re
import unicodedata
import sys
import os


if sys.version_info >= (3, 7):
    sys.stdout.reconfigure(encoding='utf-8')


if len(sys.argv) > 1:
    arquivo = sys.argv[1].strip()
else:
    
    arquivo = r"C:/n8n/Entrada/extrato.txt"

transacoes = []


if not os.path.exists(arquivo):
    print(json.dumps([]))
    sys.exit(0)

try:
    with open(arquivo, "r", encoding="latin-1") as f:
        linhas = f.readlines()
except Exception:
    print(json.dumps([]))
    sys.exit(0)


REGEX_LINHA = re.compile(
    r'^(\d{2}/\d{2}/\d{4})'  
    r'(.*?)'  
    r'\s+([\d\.,]+)\s*([DCdc])'   
    r'(?:\s+[\d\.,]+\s*[DCdc])?'  
    r'\s*$'  
)



def remover_acentos(texto):
    return unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('utf-8')



PALAVRAS_APLICACAO = ["BB-APLIC", "APLICACAO", "APLIC"]
PALAVRAS_RESGATE = ["RESGATE AUTOMATICO", "RESGATE", "RESG"]


for linha in linhas:
    linha_limpa = line_limpa = linha.strip()

    
    match = REGEX_LINHA.search(linha_limpa)
    if not match:
        continue

    data = match.group(1)
    historico_original = match.group(2).strip()
    valor_str = match.group(3)
    dc = match.group(4).upper()

    
    try:
        valor = float(valor_str.replace(".", "").replace(",", "."))
        if dc == "D":
            valor = -valor  
            
    except ValueError:
        continue

   
    hist_upper = historico_original.upper()
    hist_limpo = remover_acentos(hist_upper)

    classificacao = None
    historico_final = ""


    for palavra in PALAVRAS_APLICACAO:
        if palavra in hist_limpo:
            classificacao = "Aplicação"
            historico_final = "Aplicação Automática"  
            break


    if not classificacao:
        for palavra in PALAVRAS_RESGATE:
            if palavra in hist_limpo:
                classificacao = "Resgate"
                historico_final = "Resgate Automático" 
                break

  
    if classificacao:
     
        valor_excel = f"{valor:.2f}".replace(".", ",")

        transacoes.append({
            "data": data,
            "historico": historico_final,
            "valor": valor_excel,  
            "classificacao": classificacao
        })


print(json.dumps(transacoes, ensure_ascii=False, indent=2))