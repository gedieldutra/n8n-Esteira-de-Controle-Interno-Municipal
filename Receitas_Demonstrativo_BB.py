import json
import sys
import os


if sys.version_info >= (3, 7):
    sys.stdout.reconfigure(encoding='utf-8')


if len(sys.argv) > 1:
    arquivo = sys.argv[1].strip()
else:
    arquivo = r"C:/n8n/Entrada/demonstrativoDAF.csv"

transacoes = []

if not os.path.exists(arquivo):
    print(json.dumps([]))
    sys.exit(0)


MAPPING_CHAVES = {
    "FPM": ["FPM", "PARTICIPACAO DOS MUNICIPIOS"],
    "FEB": ["FEB", "FUNDEB", "EDUC BASICA"],
    "ICS": ["ICS", "ICMS ESTADUAL"],
    "ITR": ["ITR", "TERRITORIAL RURAL"],
    "FEP": ["FEP", "FUNDO ESPECIAL DO PETROLEO"],
    "ANP": ["ANP", "ROYALTIES DA ANP"],
    "CFM": ["CFM", "EXPLORACAO MINERAL", "COMPENSACAO FINANC"],
    "FUS": ["FUS", "FUNDO SAUDE"],
    "IPM": ["IPM", "IPI EXPORTACAO", "COTA MUNICIPIO"],
    "ISS": ["ISS", "IMPOSTO SOBRE SERVICO", "STN CONVENIO"],
    "RPM": ["RPM", "ROYALTIES PETROLEO COTA MUNICIPAL"],
    "SNA": ["SNA", "SIMPLES NACIONAL"],
    "ADO": ["ADO", "LC 176", "ADO25"]
}

try:
    current_fund_prefix = "Constitucional"
    current_date = ""
    ignorar_bloco = False

    with open(arquivo, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:

            line_normalized = " ".join(line.upper().split())


            if "TOTAL POR PARCELA" in line_normalized:
                ignorar_bloco = True
                continue

            parts = line.split(",")

            p0 = parts[0].strip() if len(parts) > 0 else ""
            p1 = parts[1].strip() if len(parts) > 1 else ""
            p2 = parts[2].strip() if len(parts) > 2 else ""


            is_header = False
            text_to_check = ""

            if len(parts) < 3:
                is_header = True
                text_to_check = line_normalized
            elif p0 and not p1 and not p2:
                is_header = True
                text_to_check = p0.upper()

            if is_header:
                for prefix, tokens in MAPPING_CHAVES.items():
                    if any(token in text_to_check for token in tokens):
                        current_fund_prefix = prefix
                        ignorar_bloco = False
                        break
                continue


            if ignorar_bloco:
                continue


            if "DATA" in p0.upper() and "PARCELA" in p1.upper():
                continue
            if any(k in p1.upper() for k in ["TOTAL NA DATA", "TOTAL DO FUNDO", "TOTAL"]):
                continue


            if p0:
                current_date = p0.replace(".", "/")

            if not p1 or not p2:
                continue


            val_raw = p2.upper()
            indicador = val_raw[-1] if val_raw[-1] in ["C", "D"] else "C"

            num_str = val_raw[:-1] if indicador in ["C", "D"] else val_raw
            num_str = num_str.replace(".", "").replace("_", ".").replace(",", ".").strip()

            try:
                valor = float(num_str)
                if indicador == "D":
                    valor = -valor

                valor_excel = f"{valor:.2f}".replace(".", ",")
            except ValueError:
                continue


            transacoes.append({
                "Bloco": "Transferências Constitucionais",
                "Classificacao Receita": current_fund_prefix,
                "Tipo de Lançamento": p1.title(),
                "Data OB": current_date,
                "Conta OB": "Conta Centralização BB - DAF",
                "Valor Liquido": valor_excel
            })

except Exception as e:
    print(f"ERRO CRÍTICO NO SCRIPT: {str(e)}", file=sys.stderr)


print(json.dumps(transacoes, ensure_ascii=False, indent=2))