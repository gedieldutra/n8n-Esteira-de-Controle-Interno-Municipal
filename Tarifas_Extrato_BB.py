import json
import re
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


REGEX_TRANSACTION = re.compile(
    r'^(\d{2}/\d{2}/\d{4})'        
    r'(.*?)'                       
    r'([\d\.,]+)\s+([DC])'         
    r'(?:\s+[\d\.,]+\s+[DC])?$',
    re.IGNORECASE
)


PALAVRAS_CHAVE_TARIFA = [
    "TARIFA GUIA C/CÓD BARRAS",
    "TARIFA GUIA C/BARRA COBAN",
    "TARIFA PIX RECEBIDO",
    "TARIFA PIX ENVIADO",
    "TAR DOC/TED ELETRÔNICO",
    "TAR ARREC TAA MULTIBANCO",
    "TARIFA GUIAS C/BARRAS PGT",
    "TARIFA GUIAS C/BARRA TAA",
    "TAR GUIA C/BAR INTERNET",
    "GUIAS ARRECADACAO",
    "DOC/TED",
    "TARIFA"
]

for linha in linhas:
    linha_limpa = linha.strip()


    match = REGEX_TRANSACTION.search(linha_limpa)

    if not match:
        continue


    try:
        data = match.group(1).strip()
        historico_e_resto = match.group(2).strip()
        valor_monetario = match.group(3).strip()
        indicador_dc = match.group(4).strip()
    except IndexError:
        continue


    try:
        valor = float(valor_monetario.replace(".", "").replace(",", "."))
        if indicador_dc == "D":
            valor = -valor
    except ValueError:
        continue


    classificacao = None
    historico_upper = historico_e_resto.upper()


    if valor < 0:

        for palavra in PALAVRAS_CHAVE_TARIFA:
            if palavra in historico_upper:
                classificacao = "Tarifa"
                break


    if classificacao == "Tarifa":
        historico_limpo = ""
        for palavra in PALAVRAS_CHAVE_TARIFA:
            if palavra in historico_upper:

                historico_limpo = palavra

                historico_limpo = historico_limpo.title()
                break


        valor_excel = f"{valor:.2f}".replace(".", ",")


        transacoes.append({
            "data": data,
            "Historico": historico_limpo,
            "valor": valor_excel,
            "classificacao": classificacao
        })


print(json.dumps(transacoes, ensure_ascii=False, indent=2))