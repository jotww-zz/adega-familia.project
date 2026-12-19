// Carrinho de compras, guardado no navegador para não sumir ao recarregar
let carrinho = JSON.parse(localStorage.getItem("carrinho") || "[]");

function salvarCarrinho() {
    localStorage.setItem("carrinho", JSON.stringify(carrinho));
}

// Evita que um nome com símbolos quebre o HTML
function escapar(texto) {
    const div = document.createElement("div");
    div.textContent = texto;
    return div.innerHTML;
}

// Filtro de categorias sem recarregar a página
function filtrarCategoria(categoria) {
    document.querySelectorAll(".card").forEach(card => {
        const mostrar = categoria === "Todas" || card.dataset.categoria === categoria;
        card.style.display = mostrar ? "" : "none";
    });
    document.querySelectorAll(".filtros a").forEach(a => {
        a.classList.toggle("ativo", a.dataset.categoria === categoria);
    });
}

document.querySelectorAll(".filtros a").forEach(a => {
    a.addEventListener("click", function (e) {
        e.preventDefault();
        filtrarCategoria(this.dataset.categoria);
    });
});

function adicionarItem(id, nome, preco) {
    const itemExistente = carrinho.find(item => item.id === id);

    if (itemExistente) {
        itemExistente.quantidade += 1;
    } else {
        carrinho.push({
            id: id,
            nome: nome,
            preco: preco,
            quantidade: 1
        });
    }

    atualizarCarrinho();
}

function alterarQuantidade(id, delta) {
    const item = carrinho.find(item => item.id === id);
    if (!item) return;

    item.quantidade += delta;

    if (item.quantidade <= 0) {
        carrinho = carrinho.filter(i => i.id !== id);
    }

    atualizarCarrinho();
}

function removerItem(id) {
    carrinho = carrinho.filter(item => item.id !== id);
    atualizarCarrinho();
}

function atualizarCarrinho() {
    salvarCarrinho();

    const lista = document.getElementById("lista-carrinho");
    const totalEl = document.getElementById("total-carrinho");

    if (carrinho.length === 0) {
        lista.innerHTML = '<p class="carrinho-vazio">Nenhum item adicionado ainda.</p>';
        totalEl.textContent = "R$ 0,00";
        return;
    }

    let html = "";
    let total = 0;

    carrinho.forEach(item => {
        const subtotal = item.preco * item.quantidade;
        total += subtotal;

        html += `
            <div class="item-carrinho">
                <div class="item-info">
                    <strong>${escapar(item.nome)}</strong>
                    <span>R$ ${item.preco.toFixed(2).replace(".", ",")} un.</span>
                </div>
                <div class="item-qtd">
                    <button type="button" onclick="alterarQuantidade(${item.id}, -1)">−</button>
                    <span>${item.quantidade}</span>
                    <button type="button" onclick="alterarQuantidade(${item.id}, 1)">+</button>
                    <button type="button" class="btn-remover" onclick="removerItem(${item.id})" title="Remover">×</button>
                </div>
            </div>
        `;
    });

    lista.innerHTML = html;
    totalEl.textContent = "R$ " + total.toFixed(2).replace(".", ",");
}

// Enviar pedido
document.getElementById("form-pedido").addEventListener("submit", async function (e) {
    e.preventDefault();

    const aviso = document.getElementById("aviso");
    const btn = this.querySelector(".btn-enviar");

    if (carrinho.length === 0) {
        aviso.className = "aviso erro";
        aviso.textContent = "Adicione pelo menos um item ao carrinho.";
        return;
    }

    const cliente = document.getElementById("cliente").value.trim();
    const endereco = document.getElementById("endereco").value.trim();
    const maiorIdade = document.getElementById("maior-idade").checked;

    if (!cliente || !endereco) {
        aviso.className = "aviso erro";
        aviso.textContent = "Preencha nome e endereço.";
        return;
    }

    if (!maiorIdade) {
        aviso.className = "aviso erro";
        aviso.textContent = "Confirme que você tem 18 anos ou mais.";
        return;
    }

    btn.disabled = true;
    btn.textContent = "Enviando...";

    try {
        const response = await fetch("/pedido", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                cliente: cliente,
                endereco: endereco,
                maior_de_idade: maiorIdade,
                itens: carrinho.map(i => ({ id: i.id, quantidade: i.quantidade }))
            })
        });

        const data = await response.json();

        if (data.sucesso) {
            aviso.className = "aviso sucesso";
            aviso.textContent = data.mensagem;

            // Limpa o carrinho e o formulário
            carrinho = [];
            atualizarCarrinho();
            document.getElementById("cliente").value = "";
            document.getElementById("endereco").value = "";
            document.getElementById("maior-idade").checked = false;
        } else {
            aviso.className = "aviso erro";
            aviso.textContent = data.mensagem || "Erro ao enviar pedido.";
        }
    } catch (err) {
        aviso.className = "aviso erro";
        aviso.textContent = "Erro de conexão. Tente novamente.";
    }

    btn.disabled = false;
    btn.textContent = "Finalizar Pedido";
});

// Mostra o carrinho salvo ao abrir a página
atualizarCarrinho();
