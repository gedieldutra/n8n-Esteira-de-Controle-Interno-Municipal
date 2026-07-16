import pandas as pd
import json
import sys
import os


if sys.version_info >= (3, 7):
    sys.stdout.reconfigure(encoding='utf-8')


print("[DIAGNOSTICO] Agente de Auditoria iniciado.", file=sys.stderr)


if len(sys.argv) > 1:
    arquivo = sys.argv[1].strip()
    print(f"[DIAGNOSTICO] Caminho recebido do n8n: '{arquivo}'", file=sys.stderr)
else:
    arquivo = r"C:/n8n/Entrada/PlanilhaDetalhada.xls"
    print(f"[DIAGNOSTICO] Nenhum argumento recebido. Usando fallback: '{arquivo}'", file=sys.stderr)


if not os.path.exists(arquivo):
    print(f"[ERRO CRÍTICO] O arquivo NAO existe no caminho: '{arquivo}'", file=sys.stderr)
    print(json.dumps([]))
    sys.exit(0)

transacoes = []

try:

    df_raw = pd.read_excel(arquivo, header=None, engine='xlrd')

    header_idx = None
    for idx, row in df_raw.iterrows():
        linha_texto = " ".join([str(x).upper() for x in row.dropna()])
        if "BLOCO" in linha_texto and "GRUPO" in linha_texto and "DETALHADA" in linha_texto:
            header_idx = idx
            break

    if header_idx is None:
        header_idx = 7

    colunas_reais = [str(x).strip() for x in df_raw.iloc[header_idx]]
    df_dados = df_raw.iloc[header_idx + 1:].copy()
    df_dados.columns = colunas_reais

    col_mapping = {}
    for col in df_dados.columns:
        c_upper = str(col).upper().strip()
        if "BLOCO" in c_upper:
            col_mapping["bloco"] = col
        elif "GRUPO" in c_upper:
            col_mapping["grupo"] = col
        elif "DETALHADA" in c_upper:
            col_mapping["acao"] = col
        elif "DATA" in c_upper:
            col_mapping["data"] = col
        elif "CONTA" in c_upper:
            col_mapping["conta"] = col
        elif "LÍQUIDO" in c_upper or "LIQUIDO" in c_upper:
            col_mapping["liquido"] = col
        elif "PROPOSTA" in c_upper:
            col_mapping["proposta"] = col
        elif "Nº OB" in c_upper or "N° OB" in c_upper or "N. OB" in c_upper or c_upper == "OB" or (
                c_upper.startswith("N") and "OB" in c_upper):
            col_mapping["ob"] = col

    for _, row in df_dados.iterrows():
        bloco_bruto = str(row.get(col_mapping.get("bloco", ""), "")).strip()
        num_ob = str(row.get(col_mapping.get("ob", ""), "")).strip()

        if "TOTAL" in bloco_bruto.upper() or not num_ob or num_ob.lower() == 'nan' or num_ob == "":
            continue

        bloco_upper = bloco_bruto.upper()
        if "MANUTENÇÃO" in bloco_upper or "MANUTENCAO" in bloco_upper:
            bloco_final = "Manutenção"
        elif "ESTRUTURAÇÃO" in bloco_upper or "ESTRUTURACAO" in bloco_upper:
            bloco_final = "Estruturação"
        else:
            bloco_final = bloco_bruto

        grupo_original = str(row.get(col_mapping.get("grupo", ""), "")).strip()
        acao_detalhada = str(row.get(col_mapping.get("acao", ""), "")).strip()
        data_ob = str(row.get(col_mapping.get("data", ""), "")).strip()


        conta_ob = str(row.get(col_mapping.get("conta", ""), "")).strip()
        if conta_ob.endswith('.0'):  
            conta_ob = conta_ob[:-2]
        if conta_ob.lower() == 'nan':
            conta_ob = ""

        raw_proposta = row.get(col_mapping.get("proposta", ""), "")
        num_proposta = ""
        if pd.notna(raw_proposta) and str(raw_proposta).strip().lower() != 'nan':
            try:
                num_proposta = str(int(float(raw_proposta)))
            except:
                num_proposta = str(raw_proposta).strip()

        raw_liquido = row.get(col_mapping.get("liquido", ""), 0)
        valor_liquido = 0.0

        if isinstance(raw_liquido, str):
            try:
                valor_liquido = float(raw_liquido.replace(".", "").replace(",", ".").strip())
            except:
                valor_liquido = 0.0
        else:
            try:
                valor_liquido = float(raw_liquido)
                if pd.isna(valor_liquido):
                    valor_liquido = 0.0
            except:
                valor_liquido = 0.0


        valor_excel = f"{valor_liquido:.2f}".replace(".", ",")

        classificacao_receita = grupo_original

        if acao_detalhada == "AGENTES COMUNITÁRIOS DE SAÚDE":
            classificacao_receita = f"{grupo_original} - ACS"
        elif acao_detalhada == "TRANSFERÊNCIA AOS ENTES FEDERATIVOS PARA O PAGAMENTO DOS VENCIMENTOS DOS AGENTES DE COMBATE ÀS ENDEMIAS":
            classificacao_receita = f"{grupo_original} - ACE"
        elif acao_detalhada == "ASSISTÊNCIA FINANCEIRA COMPLEMENTAR AOS ESTADOS, DF E MUNICÍPIOS P/ O PAG DO PISO SALARIAL DOS PROFISSIONAIS DA ENFERMAGEM":
            classificacao_receita = f"{grupo_original} - PISO"
        elif "EMENDA" in acao_detalhada.upper():
            sufixo_proposta = num_proposta if num_proposta else "SEM NUMERO"
            classificacao_receita = f"{grupo_original} - {sufixo_proposta}"


        transacoes.append({
            "Bloco": bloco_final,
            "Classificacao Receita": classificacao_receita,
            "Data OB": data_ob,
            "Conta OB": conta_ob,
            "Valor Liquido": valor_excel
        })

    print(f"[DIAGNOSTICO] Sucesso! {len(transacoes)} linhas processadas.", file=sys.stderr)

except Exception as e:
    print(f"[ERRO DE LEITURA] Falha no Pandas: {str(e)}", file=sys.stderr)


print(json.dumps(transacoes, ensure_ascii=False, indent=2))