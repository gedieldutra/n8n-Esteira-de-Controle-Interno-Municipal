import sys
import xml.etree.ElementTree as ET
import json
import os


sys.stdout.reconfigure(encoding='utf-8')

if len(sys.argv) < 2:
    print(json.dumps([{"erro": "Caminho do arquivo nao fornecido."}]))
    sys.exit(0)

file_path = sys.argv[1]
if not os.path.exists(file_path):
    print(json.dumps([{"erro": f"Arquivo nao encontrado: {file_path}"}]))
    sys.exit(0)

try:
    tree = ET.parse(file_path)
    root = tree.getroot()
except Exception as e:
    print(json.dumps([{"erro": f"Erro de parsing no XML: {str(e)}"}]))
    sys.exit(0)


unidade = root.findtext('CodigoUnidadeJurisdicionada', '')
periodo_ini = root.findtext('DataPeriodoInicial', '')
periodo_fim = root.findtext('DataPeriodoFinal', '')


pessoas = {}
lista_pessoa = root.find('ListaPessoa')
if lista_pessoa is not None:
    for p in lista_pessoa.findall('Pessoa'):
        doc = p.findtext('NumeroDocumentoPessoa')
        nome = p.findtext('NomePessoa')
        if doc and nome:
            pessoas[doc.strip()] = nome.strip()


liquidacoes = {}
lista_liq = root.find('ListaLiquidacao')
if lista_liq is not None:
    for liq in lista_liq.findall('Liquidacao'):
        emp_num = liq.findtext('NumeroDocumentoEmpenho')
        liq_num = liq.findtext('NumeroDocumentoLiquidacao')
        val_liq = liq.findtext('ValorLiquidacao', '0.00')
        dt_liq = liq.findtext('DataLiquidacao', '')

        nf_node = liq.find('.//NotaFiscal')
        nf_num = nf_node.findtext('NumeroDocumentoFiscal', '') if nf_node is not None else ""

        if emp_num:
            liquidacoes[emp_num.strip()] = {
                "liq_num": liq_num,
                "val_liq": val_liq,
                "dt_liq": dt_liq,
                "nf_num": nf_num
            }


pagamentos = {}
lista_pag = root.find('ListaPagamento')
if lista_pag is not None:
    for pag in lista_pag.findall('Pagamento'):
        liq_num = pag.findtext('NumeroDocumentoLiquidacao')
        val_pag = pag.findtext('ValorPagamento', '0.00')
        dt_pag = pag.findtext('DataPagamento', '')
        banco = pag.findtext('.//CodigoBanco', '')
        agencia = pag.findtext('.//NumeroAgencia', '')
        conta = pag.findtext('.//NumeroConta', '')

        if liq_num:
            liq_key = liq_num.strip()
            if liq_key not in pagamentos:
                pagamentos[liq_key] = []
            pagamentos[liq_key].append({
                "val_pag": val_pag,
                "dt_pag": dt_pag,
                "banco": banco,
                "agencia": agencia,
                "conta": conta
            })


rows = []
lista_emp = root.find('ListaEmpenho')
if lista_emp is not None:
    for emp in lista_emp.findall('Empenho'):
        emp_num = emp.findtext('NumeroDocumentoEmpenho', '')
        proc_desp = emp.findtext('NumeroProcessoDespesa', '')
        dt_emp = emp.findtext('DataEmpenho', '')
        val_emp = emp.findtext('ValorEmpenho', '0.00')
        credor_doc = emp.findtext('NumeroDocumentoCredorEmpenho', '')
        justificativa = emp.findtext('Justificativa', '')
        fonte = emp.findtext('.//CodigoClassificacaoFonte', '')


        credor_nome = pessoas.get(credor_doc.strip(), "Desconhecido") if credor_doc else "Nao informado"


        liq_data = liquidacoes.get(emp_num.strip(), {"liq_num": "", "val_liq": "0.00", "dt_liq": "", "nf_num": ""})


        linked_pags = pagamentos.get(liq_data["liq_num"].strip(), []) if liq_data["liq_num"] else []

        base_row = {
            "unidade_jurisdicionada": unidade,
            "periodo": f"{periodo_ini} a {periodo_fim}",
            "numero_empenho": emp_num,
            "processo_despesa": proc_desp,
            "data_empenho": dt_emp,
            "valor_empenhado": val_emp.replace('.', ','), 
            "documento_credor": credor_doc,
            "nome_credor": credor_nome,
            "fonte_recurso": fonte,
            "justificativa": justificativa.strip().replace('\n', ' ').replace('\r', ''),
            "numero_liquidacao": liq_data["liq_num"],
            "data_liquidacao": liq_data["dt_liq"],
            "valor_liquidado": liq_data["val_liq"].replace('.', ','),
            "numero_nota_fiscal": liq_data["nf_num"]
        }

        if not linked_pags:
            row = base_row.copy()
            row.update({
                "data_pagamento": "",
                "valor_pago": "0,00",
                "banco_pagamento": "",
                "agencia_pagamento": "",
                "conta_pagamento": ""
            })
            rows.append(row)
        else:
            for p in linked_pags:
                row = base_row.copy()
                row.update({
                    "data_pagamento": p["dt_pag"],
                    "valor_pago": p["val_pag"].replace('.', ','),
                    "banco_pagamento": p["banco"],
                    "agencia_pagamento": p["agencia"],
                    "conta_pagamento": p["conta"]
                })
                rows.append(row)


print(json.dumps(rows, ensure_ascii=False))