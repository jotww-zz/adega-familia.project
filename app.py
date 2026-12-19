from flask import Flask, render_template, request, jsonify, Response
import json
import os
import uuid
from datetime import datetime

app = Flask(__name__)

# Arquivo onde os pedidos serão salvos
PEDIDOS_FILE = "pedidos.json"

# Senha para ver os pedidos. Pode ser trocada pela variável de ambiente SENHA_ADMIN.
SENHA_ADMIN = os.environ.get("SENHA_ADMIN", "adega2026")

# Produtos da Adega Família
PRODUTOS = [
    # Cervejas
    {"id": 1, "nome": "Heineken 600ml", "descricao": "Cerveja premium holandesa, sabor equilibrado", "preco": 12.90, "categoria": "Cervejas"},
    {"id": 2, "nome": "Brahma Duplo Malte 600ml", "descricao": "Cerveja brasileira com sabor intenso de malte", "preco": 9.90, "categoria": "Cervejas"},
    {"id": 3, "nome": "Original 600ml", "descricao": "A clássica cerveja brasileira, puro malte", "preco": 10.50, "categoria": "Cervejas"},
    {"id": 4, "nome": "Stella Artois 275ml", "descricao": "Cerveja belga premium, refrescante", "preco": 8.90, "categoria": "Cervejas"},
    {"id": 5, "nome": "Corona Extra 330ml", "descricao": "Cerveja mexicana com limão, leve e fresca", "preco": 9.50, "categoria": "Cervejas"},
    {"id": 6, "nome": "Budweiser 350ml", "descricao": "Cerveja americana clássica", "preco": 7.90, "categoria": "Cervejas"},
    {"id": 7, "nome": "Eisenbahn Pilsen 600ml", "descricao": "Cerveja artesanal brasileira de qualidade", "preco": 11.90, "categoria": "Cervejas"},
    {"id": 8, "nome": "Spaten 600ml", "descricao": "Cerveja alemã de trigo, sabor único", "preco": 13.50, "categoria": "Cervejas"},

    # Vinhos
    {"id": 9, "nome": "Vinho Tinto Seco Casa Valduga", "descricao": "Vinho tinto brasileiro, harmonioso e encorpado", "preco": 49.90, "categoria": "Vinhos"},
    {"id": 10, "nome": "Vinho Branco Chardonnay", "descricao": "Vinho branco fresco e frutado", "preco": 42.90, "categoria": "Vinhos"},
    {"id": 11, "nome": "Vinho Rosé Suave", "descricao": "Vinho rosado leve e agradável", "preco": 38.90, "categoria": "Vinhos"},
    {"id": 12, "nome": "Espumante Brut", "descricao": "Espumante brasileiro ideal para celebrações", "preco": 55.00, "categoria": "Vinhos"},
    {"id": 13, "nome": "Vinho Tinto Cabernet Sauvignon", "descricao": "Vinho tinto intenso com notas de frutas vermelhas", "preco": 59.90, "categoria": "Vinhos"},
    {"id": 14, "nome": "Vinho Suave Bordô", "descricao": "Vinho suave tradicional brasileiro", "preco": 29.90, "categoria": "Vinhos"},

    # Drinks
    {"id": 15, "nome": "Whisky Red Label 1L", "descricao": "Whisky escocês blended, clássico e versátil", "preco": 89.90, "categoria": "Drinks"},
    {"id": 16, "nome": "Vodka Smirnoff 1L", "descricao": "Vodka premium, ideal para drinks", "preco": 49.90, "categoria": "Drinks"},
    {"id": 17, "nome": "Gin Tanqueray 750ml", "descricao": "Gin inglês de alta qualidade", "preco": 119.90, "categoria": "Drinks"},
    {"id": 18, "nome": "Rum Bacardi Carta Blanca 980ml", "descricao": "Rum branco ideal para caipirinhas e mojitos", "preco": 54.90, "categoria": "Drinks"},
    {"id": 19, "nome": "Cachaça 51 965ml", "descricao": "Cachaça tradicional brasileira", "preco": 19.90, "categoria": "Drinks"},
    {"id": 20, "nome": "Tequila José Cuervo 750ml", "descricao": "Tequila mexicana clássica", "preco": 79.90, "categoria": "Drinks"},
    {"id": 21, "nome": "Licor 43 700ml", "descricao": "Licor espanhol doce e aromático", "preco": 99.90, "categoria": "Drinks"},

    # Sem Álcool
    {"id": 22, "nome": "Água Mineral 500ml", "descricao": "Água mineral natural sem gás", "preco": 3.50, "categoria": "Sem Álcool"},
    {"id": 23, "nome": "Refrigerante Coca-Cola 2L", "descricao": "Refrigerante clássico gelado", "preco": 9.90, "categoria": "Sem Álcool"},
    {"id": 24, "nome": "Suco de Laranja Natural 1L", "descricao": "Suco natural de laranja", "preco": 12.90, "categoria": "Sem Álcool"},
    {"id": 25, "nome": "Energético Red Bull 250ml", "descricao": "Energético para dar aquele up", "preco": 9.50, "categoria": "Sem Álcool"},
    {"id": 26, "nome": "Água Tônica 350ml", "descricao": "Água tônica para combinar com gin", "preco": 5.90, "categoria": "Sem Álcool"},
    {"id": 27, "nome": "Refrigerante Guaraná Antarctica 2L", "descricao": "O sabor brasileiro do guaraná", "preco": 8.90, "categoria": "Sem Álcool"},
]

PRODUTOS_POR_ID = {p["id"]: p for p in PRODUTOS}


def carregar_pedidos():
    if os.path.exists(PEDIDOS_FILE):
        with open(PEDIDOS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def salvar_pedido(pedido):
    pedidos = carregar_pedidos()
    pedidos.append(pedido)
    with open(PEDIDOS_FILE, "w", encoding="utf-8") as f:
        json.dump(pedidos, f, ensure_ascii=False, indent=2)


@app.route("/")
def index():
    categoria = request.args.get("categoria", "Todas")
    # Mandamos todos os produtos; o filtro é feito no navegador (script.js)
    return render_template(
        "index.html",
        produtos=PRODUTOS,
        categoria_ativa=categoria
    )


@app.route("/pedido", methods=["POST"])
def receber_pedido():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"sucesso": False, "mensagem": "Dados inválidos"}), 400

    cliente = str(data.get("cliente", "")).strip()
    endereco = str(data.get("endereco", "")).strip()
    itens_recebidos = data.get("itens", [])
    maior_de_idade = data.get("maior_de_idade") is True

    if not cliente or not endereco or not itens_recebidos:
        return jsonify({"sucesso": False, "mensagem": "Preencha todos os campos e adicione itens"}), 400

    if not maior_de_idade:
        return jsonify({"sucesso": False, "mensagem": "É preciso confirmar que você tem 18 anos ou mais"}), 400

    if not isinstance(itens_recebidos, list):
        return jsonify({"sucesso": False, "mensagem": "Itens inválidos"}), 400

    # O preço vem SEMPRE do servidor, nunca do navegador
    itens = []
    total = 0
    for item in itens_recebidos:
        try:
            produto = PRODUTOS_POR_ID[int(item["id"])]
            quantidade = int(item["quantidade"])
        except (KeyError, ValueError, TypeError):
            return jsonify({"sucesso": False, "mensagem": "Item inválido no pedido"}), 400

        if quantidade < 1 or quantidade > 99:
            return jsonify({"sucesso": False, "mensagem": "Quantidade inválida"}), 400

        itens.append({
            "id": produto["id"],
            "nome": produto["nome"],
            "preco": produto["preco"],
            "quantidade": quantidade
        })
        total += produto["preco"] * quantidade

    pedido = {
        "id": uuid.uuid4().hex[:12],
        "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "cliente": cliente[:100],
        "endereco": endereco[:200],
        "itens": itens,
        "total": round(total, 2)
    }

    salvar_pedido(pedido)

    return jsonify({
        "sucesso": True,
        "mensagem": f"Pedido realizado com sucesso! Total: R$ {total:.2f}".replace(".", ","),
        "pedido_id": pedido["id"]
    })


@app.route("/pedidos")
def listar_pedidos():
    """Só o dono da adega vê os pedidos: usuário qualquer e a senha de admin."""
    auth = request.authorization
    if not auth or auth.password != SENHA_ADMIN:
        return Response(
            "Acesso restrito",
            401,
            {"WWW-Authenticate": 'Basic realm="Pedidos da Adega"'}
        )
    return jsonify(carregar_pedidos())


if __name__ == "__main__":
    # debug desligado: com debug ligado qualquer pessoa na rede pode executar código
    app.run(debug=False, host="127.0.0.1", port=5000)
