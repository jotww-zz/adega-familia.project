let carrinho = [];

function formatar(valor) {
  return "R$ " + valor.toFixed(2).replace(".", ",");
}

function adicionarItem(id, nome, preco) {
  const existente = carrinho.find(function (i) { return i.id === id; });
  if (existente) {
    existente.qtd += 1;
  } else {
    carrinho.push({ id: id, nome: nome, preco: preco, qtd: 1 });
  }
  desenharCarrinho();
}

function alterarQtd(id, delta) {
  const item = carrinho.find(function (i) { return i.id === id; });
  if (!item) return;
  item.qtd += delta;
  if (item.qtd <= 0) {
    carrinho = carrinho.filter(function (i) { return i.id !== id; });
  }
  desenharCarrinho();
}

function desenharCarrinho() {
  const lista = document.getElementById("lista-carrinho");
  const totalEl = document.getElementById("total-carrinho");
  lista.innerHTML = "";
  let total = 0;

  if (carrinho.length === 0) {
    lista.innerHTML = '<p class="carrinho-vazio">Nenhum item adicionado ainda.</p>';
  }

  carrinho.forEach(function (item) {
    total += item.preco * item.qtd;
    const linha = document.createElement("div");
    linha.className = "item-carrinho";
    linha.innerHTML =
      "<span>" + item.qtd + "x " + item.nome + "</span>" +
      "<span>" + formatar(item.preco * item.qtd) +
      ' <button type="button" data-id="' + item.id + '" data-d="-1">-</button>' +
      ' <button type="button" data-id="' + item.id + '" data-d="1">+</button>' +
      "</span>";
    lista.appendChild(linha);
  });

  totalEl.textContent = formatar(total);
}

document.getElementById("lista-carrinho").addEventListener("click", function (e) {
  const btn = e.target.closest("button");
  if (!btn) return;
  alterarQtd(Number(btn.dataset.id), Number(btn.dataset.d));
});

document.getElementById("form-pedido").addEventListener("submit", function (e) {
  e.preventDefault();
  const aviso = document.getElementById("aviso");

  if (carrinho.length === 0) {
    aviso.className = "aviso erro";
    aviso.textContent = "Adicione pelo menos um item ao pedido.";
    return;
  }

  const nome = document.getElementById("cliente").value;
  aviso.className = "aviso ok";
  aviso.textContent = "Pedido enviado com sucesso, " + nome + "! Obrigado pela preferencia.";
  carrinho = [];
  desenharCarrinho();
  e.target.reset();
});
