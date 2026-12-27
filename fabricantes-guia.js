/* Filtros locais; as fichas e links continuam acessíveis sem JavaScript. */
(() => {
 const root=document.getElementById('guia-fabricantes');
 if(!root)return;
 const at=id=>document.getElementById(id);
 const fields=['fab-q','fab-pais','fab-cat','fab-br'].map(at);
 const cards=[...root.querySelectorAll('.fab-cartao')];
 const sections=[...root.querySelectorAll('.fab-pais')];
 const nav=[...root.querySelectorAll('.fab-paises a')];
 const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 const bar=root.querySelector('.fab-atalhos');
 let product='';
 if(bar){
  bar.hidden=false;
  bar.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{
   product=product===b.dataset.produto?'':b.dataset.produto;
   filter();
  }));
 }
 const index=cards.map(c=>[c,norm(c.dataset.busca)]);
 at('fab-filtros').hidden=false;
 function filter(){
  const [q,p,cat,br]=fields.map(f=>f.value);
  const terms=norm(q.trim()).split(/\s+/).filter(Boolean);
  let n=0;
  bar?.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(product===b.dataset.produto)));
  index.forEach(([c,hay])=>{
   c.hidden=!((!product||(c.dataset.produtos||'').split(' ').includes(product))&&terms.every(t=>hay.includes(t))&&(!p||c.dataset.pais===p)&&(!cat||c.dataset.cat===cat)&&(!br||c.dataset.br===br));
   if(!c.hidden)n++;
  });
  sections.forEach((s,i)=>{s.hidden=!s.querySelector('.fab-cartao:not([hidden])');nav[i].hidden=s.hidden;});
  at('fab-status').textContent=n+(n===1?' ficha encontrada':' fichas encontradas');
  at('fab-sem-resultado').hidden=n>0;
 }
 function clear(){product="";fields.forEach(f=>f.value='');filter();}
 fields.forEach((f,i)=>f.addEventListener(i?'change':'input',filter));
 at('fab-limpar').addEventListener('click',()=>{clear();fields[0].focus();});
 function openHash(){
  const target=document.getElementById(location.hash.slice(1));
  if(!target?.classList.contains('fab-cartao'))return;
  if(target.hidden){clear();target.scrollIntoView();}
  const details=target.querySelector('details');if(details)details.open=true;
 }
 window.addEventListener('hashchange',openHash);
 openHash();
})();
