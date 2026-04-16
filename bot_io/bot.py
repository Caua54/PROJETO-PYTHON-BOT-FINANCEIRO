from openai import OpenAI
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

ARQUIVO = "dados.json"

# ================== BANCO DE DADOS ==================

def carregar_dados():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    return {"gastos": [], "renda": 0}

def salvar_dados(dados):
    with open(ARQUIVO, "w") as f:
        json.dump(dados, f, indent=4)

dados = carregar_dados()

# ================== IA ==================

def entender(entrada):
    prompt = f"""
Responda SOMENTE com JSON válido.

Ações possíveis:
- registrar_gasto
- registrar_renda
- consultar_total
- consultar_saldo
- analisar_financas
- saudacao
- responder

Formato:
{{
  "acoes": ["..."],
  "valor": número ou null,
  "categoria": "..." ou null,
  "resposta": "texto ou null"
}}

Exemplo:
{{
  "acoes": ["registrar_gasto", "responder"],
  "valor": 200,
  "categoria": "lazer",
  "resposta": "Você pode economizar reduzindo gastos com lazer."
}}

Mensagem: "{entrada}"
"""

    response = client.chat.completions.create(
        model="openrouter/auto",
        messages=[{"role": "user", "content": prompt}]
    )

    conteudo = response.choices[0].message.content.strip()

    try:
        json_text = re.search(r"\{.*\}", conteudo, re.DOTALL).group()
        return json.loads(json_text)
    except:
        print("ERRO JSON:", conteudo)
        return {"acoes": []}

# ================== LÓGICA ==================

def processar(entrada):
    resposta_final = []
    dados_ia = entender(entrada)
    acoes = dados_ia.get("acoes", [])

    # REGISTRAR GASTO
    if "registrar_gasto" in acoes:
        valor = dados_ia.get("valor")

        try:
            valor = float(valor)
        except:
            valor = 0

        categoria = dados_ia.get("categoria", "outros")

        dados["gastos"].append({
            "valor": valor,
            "categoria": categoria
        })

        salvar_dados(dados)

        resposta_final.append(f"Gasto registrado: R${valor} em {categoria}")

    # REGISTRAR RENDA
    if "registrar_renda" in acoes:
        valor = dados_ia.get("valor")

        try:
            valor = float(valor)
        except:
            valor = 0

        dados["renda"] = valor
        salvar_dados(dados)

        resposta_final.append(f"Renda definida: R${valor}")

    # TOTAL GASTO
    if "consultar_total" in acoes:
        total = sum(float(g["valor"]) for g in dados["gastos"])
        resposta_final.append(f"Você gastou R${total}")

    # SALDO
    if "consultar_saldo" in acoes:
        total = sum(float(g["valor"]) for g in dados["gastos"])
        saldo = dados["renda"] - total

        resposta_final.append(
            f"Renda: R${dados['renda']}\nGastos: R${total}\nSaldo: R${saldo}"
        )

    # ANÁLISE INTELIGENTE
    if "analisar_financas" in acoes:
        total = sum(float(g["valor"]) for g in dados["gastos"])

        categorias = {}
        for g in dados["gastos"]:
            cat = g["categoria"]
            categorias[cat] = categorias.get(cat, 0) + g["valor"]

        analise = "\n".join(
            [f"{cat}: R${valor}" for cat, valor in categorias.items()]
        )

        resposta_final.append(
            f"Resumo dos gastos:\n{analise}\n\nTotal: R${total}"
        )

    # SAUDAÇÃO
    if "saudacao" in acoes:
        resposta_final.append("Olá! Posso te ajudar com suas finanças 💰")

    # RESPOSTA IA
    if "responder" in acoes and dados_ia.get("resposta"):
        resposta_final.append(dados_ia["resposta"])

    if not resposta_final:
        return "Não consegui entender 😅"

    return "\n".join(resposta_final)

# ================== LOOP ==================

print("💰 Chat Financeiro Inteligente iniciado! Digite 'sair'\n")

while True:
    user_input = input("Você: ").lower()

    if user_input == "sair":
        print("Chatbot: Até mais!")
        break

    resposta = processar(user_input)
    print(f"Chatbot: {resposta}")