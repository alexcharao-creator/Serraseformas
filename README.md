# Serras & Formas

**Site:** [www.serraseformas.com.br](https://www.serraseformas.com.br/) · [Biblioteca de artigos](https://www.serraseformas.com.br/biblioteca.html) · [Marcenaria para iniciantes](https://www.serraseformas.com.br/marcenaria-para-iniciantes.html)

Biblioteca de marcenaria em língua portuguesa. Site estático (HTML, CSS e um pouco de JavaScript), publicado na hospedagem de Rodrigo Sampaio a partir deste repositório: cada push no ramo `main` dispara o workflow "Publicar no servidor (FTP)" (`.github/workflows/publicar-ftp.yml`), que envia o site por FTP e o coloca no ar automaticamente.

## Como publicar um artigo novo

1. Acrescente o artigo no início da lista em `_fonte/artigos.json` (campos: `slug`, `titulo`, `secao`, `tipo`, `data` AAAA-MM-DD, `resumo`, `corpo` em HTML, `fontes`).
2. Fotos e vídeos novos vão em `media/` (fotos com até 1600 px, vídeos em MP4 720p). Para a galeria, acrescente uma entrada em `_fonte/fotos.json`.
3. Na raiz do repositório, rode `python3 _fonte/gerar.py`.
4. Faça commit e push no `main`.

Seções válidas: afiacao, ferramentas, maquinas, encaixes, madeiras, acabamento, oficina, projetos, traducoes, formacao, historia, glossario, cronicas.

## Regra permanente — serra de fita Harvey (19/12/2026)

Todo artigo novo, revisão ou republicação que trate da serra de fita Harvey HW616 da oficina, do modelo HW614 (manual compartilhado), de suas regulagens, manutenção ou que remeta à documentação destes modelos deve incluir um aviso visível de créditos e tradução independente (classe `nota`, id `credito-manual-harvey`), mesmo quando o artigo se basear também em outras fontes. Não atribuir a terceiros textos ou fotografias de autoria própria nem apresentar como tradução oficial os trechos adaptados. O manual original só pode ser compartilhado ou disponibilizado para download para fins não comerciais, mantendo seus créditos e o link da fabricante, conforme autorização recebida por Alexandre Charão.

Aviso-padrão: © Harvey Industries Co., Ltd. — Manual original em inglês: Instruction Manual — Woodworking Band Saw, modelos HW614 e HW616. As traduções livres e adaptações do manual publicadas no Serras & Formas foram preparadas de forma independente por Alexandre Charão, não constituem uma versão oficial da Harvey e estão sujeitas a eventuais erros de tradução ou interpretação. A fabricante autorizou o compartilhamento e a disponibilização do manual exclusivamente para fins não comerciais, com preservação dos créditos de direitos autorais e do link oficial. Em caso de dúvidas, consulte o manual original em inglês e a fabricante antes de operar, regular ou realizar manutenção na máquina. Incluir links clicáveis para [Harvey Woodworking](https://www.harveywoodworking.com/) e [Central oficial de manuais e suporte](https://harveyindustriesintl.freshdesk.com/support/solutions/folders/72000570574). Registrar no campo `corpo` de `_fonte/artigos.json` e confirmar sua presença no HTML publicado. Na ficha da fabricante, manter o mesmo crédito e aviso de tradução. Disponibilizar o PDF original em inglês, sem alterações, em `media/harvey-hw614-hw616-manual-original-en.pdf` (20 páginas), com links de abertura e download em todos os artigos relacionados e na ficha da Harvey, exclusivamente para fins não comerciais. Não remover o copyright original.

## Regra permanente para artigos novos (desde 10/12/2026)

Todo artigo novo, com texto, capa, fotos e diagramas, segue o **Manual de identidade visual e editorial** v2.0, revisão fotográfica e contato (cópia em `_fonte/MANUAL_IDENTIDADE_VISUAL.md`; no projeto do Claude, doc 14). Antes de publicar, confira:

- **Nada da identidade antiga:** nenhum fundo verde-floresta e nenhum elemento dourado (molduras, lupas, letreiros, filetes), em capa, foto tratada, desenho ou diagrama, nem como detalhe.
- **Paleta Carvalho e Papel:** Papel #FCFBF7, Areia #E7D8BF, Carvalho #C6A477, Nogueira #806044 e Grafite #292923. Nos diagramas também entram Madeira clara #D6B68B, Aço #CDD0CB e Terracota #A34E3C. A Terracota fica só para cotas, ângulos e pontos críticos.
- **Fotografia:**
  - Contemplativa: luz natural lateral e difusa, fibra e textura da madeira, fundo calmo.
  - Didática: ângulo útil, peças e mãos visíveis, detalhe nítido.
  - Documental: a oficina real.
  - Sem filtros pesados, HDR, saturação alaranjada ou teatralização.
  - Destaque 4:3, cartões 3:2 quando adequado e capas internas na proporção original; sem molduras ou recorte duplo. `preservar_capa: true` para miniaturas sem recorte.
  - Desenho ou imagem gerada leva na legenda que é ilustração ("Desenho do projeto, não foto").
- **Diagramas:**
  - Ficam em `_fonte/diagramas_sf_visual.py`, com `frame_cp()` e os tokens da paleta escritos na própria fonte (modelo: os do martelo, chaves `mt-`).
  - Em pé, com cerca de 400 px de largura.
  - Título em EB Garamond; rótulos e medidas em Inter, no sistema métrico.
  - `nota="sem escala"` nos esquemas novos que não seguem escala.
  - A ampliação no computador e no celular sai sozinha do gerador.
- **Diagramação:**
  - **Regra editorial: oito imagens distintas em cada artigo, incluindo a capa.** Priorize fotos reais próprias, licenciadas ou autorizadas por quem detém os direitos. Se não houver foto adequada, use imagem de IA claramente identificada como ilustração; por último, use diagrama didático. Não conte logos, ícones, miniaturas, versões responsivas nem repetições.
  - **Perfis de designers e marcenarias:** fotografe ou selecione obras reais de autoria confirmada; priorize uma delas na capa. Use poucas fotos de contexto. Mantenha legenda, autoria, fonte e licença. Não preencha a cota com figuras genéricas nem retire conteúdo técnico necessário só para ajustar a contagem. Registre as pendências.
  - Legenda com explicação, crédito e origem.
  - A numeração FIG. é automática.
- **Extensão:** planeje cada artigo para até duas páginas A4. Confira na prévia de impressão; se não couber sem sacrificar a legibilidade, divida em matérias autônomas com títulos próprios, preservando fotos úteis e créditos.
- **Precisão e direitos:**
  - Nada de medida, ângulo ou afirmação técnica sem fonte.
  - Imagem de terceiros só com licença compatível, conferida na página do arquivo, ou com autorização registrada; crédito sozinho não basta.
  - Créditos com autor, licença e fonte.
- **Capas desenhadas por código:** o script fica em `_fonte/` (exemplo: `capa_martelo.py`, que gera `media/martelo-madeira-capa.webp`).

## Identidade visual (Carvalho e Papel, dez/2026)

O visual segue o *Manual de identidade visual e editorial* v2.0 (12/12/2026): fundo papel, linhas carvalho, rótulos nogueira, texto grafite; EB Garamond nos títulos e no corpo dos artigos, Inter na marca, menus, rótulos, tabelas e legendas. Tudo sai do gerador, então os artigos novos já nascem no padrão.

- `_fonte/estilo.css`: tokens de cor e tipografia, cabeçalho, rodapé, páginas internas e o modelo de artigo (livro técnico ilustrado).
- `_fonte/inicio.css`: a página inicial (revista editorial).
- `_fonte/inicio.json`: **curadoria da homepage** — fila de seis capas semanais, guias fixos e artigos para redescobrir. `_fonte/atualizar_home.py` roda antes de cada publicação e todo domingo, às 08h de Brasília. Atualiza as três publicações mais recentes pela data original (não pela revisão), excluindo a capa, e conta os artigos efetivamente listados na Biblioteca. A fila é um calendário editorial de reserva: revise-a periodicamente ou edite a ordem pautada. A capa dura sete dias e não muda a cada push. Em caso de empate de data, vale a ordem da Biblioteca, salvo desempate explícito para as publicações de 20/12/2026.
- **Mais lidos**: a classificação só é exibida se houver relatório de visualizações reais de 30 dias do GA4, ao menos três artigos com visualizações e pelo menos 30 visualizações somadas (limiar editorial mínimo). O fluxo opcional de leitura requer configurar a variável GitHub Actions `SF_GA4_PROPERTY_ID` (ID numérico da propriedade) e o segredo `SF_GA4_READER_JSON` de conta de serviço com acesso somente de leitura à propriedade, além de habilitar a Google Analytics Data API. Não inserir a credencial no repositório. Sem configuração, sem dados suficientes ou em falha, o bloco permanece oculto; "Do nosso acervo" é uma seleção editorial independente. O relatório agregado fica em `_fonte/`, excluído do FTP. Dados brutos e credenciais não serão publicados.
- `media/derivadas/`: versões reduzidas (WebP de 480, 800 e 1200 px) e recortes editoriais únicos 4:3 ou 3:2 a partir das imagens originais, para o navegador baixar só o tamanho de que precisa (`srcset`). O gerador cria as que faltam, sem apagar os derivados antigos; precisa da biblioteca Pillow (`pip install pillow`). Sem ela, o site sai com as fotos originais.
- `busca.json`: índice da busca da Biblioteca, carregado só quando alguém começa a buscar. A ordem dos resultados é: palavra no título, nas palavras-chave (campo opcional `palavras` do artigo, endereço, seção e intertítulos), na descrição e no corpo; empate pela data.
- "Leia também": os 3 artigos mais próximos pelo assunto (título, descrição, intertítulos e texto), com um bônus quando um artigo cita o outro.
- `_fonte/site.js`: busca do cabeçalho, menu do celular, sumário e visualizador de diagramas (copiado para a raiz como `site.js`).
- `media/fontes/`: EB Garamond e Inter (SIL Open Font License 1.1, licenças junto), servidas do próprio site.
- Na geração, o corpo dos artigos recebe numeração das figuras (FIG. 01…), âncoras para o sumário, tabelas com rolagem própria no celular, destaque das notas de segurança e as cores e fontes da identidade nos diagramas antigos (as cores verdes antigas viram as da paleta). O texto em `artigos.json` não é alterado. Diagramas novos não devem depender dessa conversão: já nascem com `frame_cp()` e os tokens da paleta.
- O fundo de madeira com amostras (`_fonte/xiloteca.py`) não é mais aplicado; o arquivo continua na pasta.

Outros arquivos em `_fonte/`:
- `escolas.json`: a lista "Onde aprender" da página inicial.
- `atualizar_indice_busca.py`: reconstrói a busca pela URL de cada artigo, incluindo páginas feitas diretamente em HTML. Roda na geração e antes da publicação.
- `pautas.json`: os próximos artigos ("Em preparação"). Quando um deles for publicado, retire-o daqui.
- `gerar.py`: monta todas as páginas.
Referências por país ficam em `_fonte/referencias.json`.
- `fabricantes.json`: cada marca tem `br` (presença no Brasil): `nac` fabricante brasileiro, `loja` loja brasileira, `vende` estrangeira à venda no Brasil (com `br_nota`: fábrica, filial ou lojas, conferido em 18/12/2026), `ext` compra no exterior. A página de fabricantes mostra o selo e os botões de filtro.

**Atenção (dez/2026):** vários perfis de design (Lina Bo Bardi, Tenreiro, Zalszupin, Sergio Rodrigues, Jean Gillon, Anna Maria Niemeyer, Bernardo Figueiredo, Dos Shakers a Nakashima, jacarandá-da-bahia) foram feitos direto em HTML e não estão em `artigos.json`. Rodar `gerar.py` inteiro refaz Biblioteca, seções e página inicial sem eles. Até esses perfis entrarem no `artigos.json`, mude essas páginas com scripts pontuais (a página de fabricantes pode ser refeita só pelo trecho `# ---- fabricantes ----`).

**Biblioteca:** os itens levam `data-s` (seção) e, nos artigos de design, `data-d` (`design-br` ou `design-ext`), usados pelos botões "Designers brasileiros" e "Designers estrangeiros". Designer brasileiro = quem construiu a obra no Brasil, inclusive os imigrantes (Lina, Tenreiro, Zalszupin, Gillon).

**Calendário (regra de 18/12/2026):** depois da série de designers brasileiros, alternar os temas: um artigo de design nunca vem logo depois de outro de design. Exemplo de sequência: design → técnica → ferramenta → design → encaixe → máquina (serra de fita). Continua valendo: datas só em segunda, quarta ou sexta, e nunca dois artigos no mesmo dia.
A pasta `_fonte/` não é servida ao público (`.htaccess`).

## SEO, GEO e AEO (dez/2026)

`_fonte/seo.py` faz a revisão final de busca em todas as páginas prontas. Roda sozinho no fim do `gerar.py` e outra vez no GitHub Actions, antes do FTP, então também alcança páginas feitas ou editadas à mão. Pode rodar quantas vezes quiser (`python3 _fonte/seo.py .`): o resultado não muda.

- Completa metadados que faltam (robots, Open Graph, Twitter, datas do artigo) e padroniza os dados estruturados (autor, editora, site, datas e trilha de navegação).
- Corrige títulos e descrições fora do tamanho ideal pelas listas `TITULOS` e `DESCRICOES` (título até ~60 caracteres; descrição entre ~110 e 160).
- Preenche o texto alternativo vazio das fotos com a legenda.
- Gera `feed.xml` (RSS dos artigos), `llms.txt` (mapa do site para assistentes de IA) e `robots.txt`.
- `.htaccess` na raiz: leva `serraseformas.com.br` e `http://` para `https://www.serraseformas.com.br/` (301) e usa a `404.html`.

Ao criar uma página à mão, inclua ao menos `<title>`, `<meta name="description">`, `<link rel="canonical">` e um JSON-LD `Article` com `headline`, `datePublished` e `image`; o resto o `seo.py` completa.

## Contato e teste local

`contato.html` é gerada automaticamente; não exige servidor de formulário. Use `python3 -m http.server 8000` na raiz e abra `http://localhost:8000`. O formulário prepara a mensagem no cliente de e-mail ou WhatsApp; não há armazenamento nem envio automático pelo site.

**Pacote de revisão:** não publique no ramo `main` sem a decisão de implantação. O workflow FTP é acionado por push em `main`.

