/* Busca da Biblioteca: resultados ligados ao endereço do artigo, não à posição na lista. */
{
let I = null, pedido = null;
const carrega = () => pedido || (pedido = fetch("busca.json?v=2")
  .then(r => { if (!r.ok) throw new Error("Índice indisponível"); return r.json(); })
  .then(j => { if (!j || Array.isArray(j) || typeof j !== "object") throw new Error("Índice incompatível"); return (I = j); })
  .catch(() => (pedido = null)));
const q = document.getElementById("q"), ul = document.getElementById("todos"), lis = [...ul.children], chips = document.getElementById("chips");
let sec = "", desenho = 0;
const norm = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
// formão/formões, afiação/afiações: o singular acha o plural e vice-versa; a palavra casa pelo começo
function variantes(t) { const v = [t];
  if (/[^c]ao$/.test(t)) v.push(t.slice(0, -2) + "oes", t.slice(0, -2) + "aes");
  if (/cao$/.test(t)) v.push(t.slice(0, -3) + "coes");
  if (/(oes|aes)$/.test(t)) v.push(t.slice(0, -3) + "ao");
  const rs = v.map(x => new RegExp("(^|[^a-z0-9])" + esc(x)));
  rs.exata = new RegExp("(^|[^a-z0-9])" + esc(t) + "([^a-z0-9]|$)");   // a palavra exata no título vale 1 ponto a mais
  return rs; }
function nota(li, termos, frase) {
  const a = li.querySelector("a[href]");
  const href = a ? a.getAttribute("href") : "";
  const dados = (I && Object.hasOwn(I, href) && I[href]) || {
    t: norm(li.querySelector("h2")?.textContent || ""), k: norm(href.replaceAll("-", " ")),
    d: norm(li.querySelector("p")?.textContent || ""), c: ""
  };
  let total = 0;
  for (const rs of termos) {
    const tem = campo => rs.some(r => r.test(dados[campo]));
    const n = (tem("t") ? 8 + (rs.exata.test(dados.t) ? 1 : 0) : 0) + (tem("k") ? 4 : 0) + (tem("d") ? 2 : 0) + (tem("c") ? 1 : 0);
    if (!n) return 0;               // todas as palavras precisam aparecer
    total += n;
  }
  if (frase && dados.t.includes(frase)) total += 16;
  return total;
}
async function desenha() {
  const atual = ++desenho;
  const t = norm(q.value.trim()).replace(/[^a-z0-9 \-]/g, " ").trim();
  const palavras = t.split(/\s+/).filter(x => x.length > 1);
  if (palavras.length && !I) await carrega();
  if (atual !== desenho) return;
  const termos = palavras.map(variantes), frase = palavras.length > 1 ? palavras.join(" ") : "";
  const notas = lis.map(li => (!sec || li.dataset.s === sec || li.dataset.d === sec) ? (palavras.length ? nota(li, termos, frase) : 1) : 0);
  const ordem = lis.map((li, i) => i).sort((a, b) => palavras.length ? (notas[b] - notas[a]) || (a - b) : a - b);
  let n = 0;
  ordem.forEach(i => { const ok = notas[i] > 0; lis[i].hidden = !ok; if (ok) n++; ul.appendChild(lis[i]); });
  document.getElementById("cont").textContent = n + (n === 1 ? " artigo" : " artigos") + (t ? " para “" + q.value.trim() + "”, do mais relevante ao menos relevante" : "");
  document.getElementById("vazio").hidden = n > 0;
}
chips.addEventListener("click", ev => { const b = ev.target.closest("button"); if (!b) return; sec = b.dataset.s; chips.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); desenha(); });
q.addEventListener("input", desenha);
q.addEventListener("focus", carrega, { once: true });
const p = new URLSearchParams(location.search).get("q"); if (p) { q.value = p; desenha(); }
if (location.hash === "#q") q.focus();
}
