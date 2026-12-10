# Serras & Formas

Biblioteca de marcenaria em língua portuguesa. Site estático (HTML, CSS e um pouco de JavaScript), publicado na hospedagem de Rodrigo Sampaio a partir deste repositório: cada push no ramo `main` dispara o workflow "Publicar no servidor (FTP)" (`.github/workflows/publicar-ftp.yml`), que envia o site por FTP e o coloca no ar automaticamente.

## Como publicar um artigo novo

1. Acrescente o artigo no início da lista em `_fonte/artigos.json` (campos: `slug`, `titulo`, `secao`, `tipo`, `data` AAAA-MM-DD, `resumo`, `corpo` em HTML, `fontes`).
2. Fotos e vídeos novos vão em `media/` (fotos com até 1600 px, vídeos em MP4 720p). Para a galeria, acrescente uma entrada em `_fonte/fotos.json`.
3. Na raiz do repositório, rode `python3 _fonte/gerar.py`.
4. Faça commit e push no `main`.

Seções válidas: afiacao, ferramentas, maquinas, encaixes, madeiras, acabamento, oficina, projetos, traducoes, formacao, historia, glossario, cronicas.

## Identidade visual (Carvalho e Papel, dez/2026)

O visual segue o *Manual de identidade visual e editorial* v1.0 (8/12/2026): fundo papel, linhas carvalho, rótulos nogueira, texto grafite; EB Garamond nos títulos e no corpo dos artigos, Inter na marca, menus, rótulos, tabelas e legendas. Tudo sai do gerador, então os artigos novos já nascem no padrão.

- `_fonte/estilo.css`: tokens de cor e tipografia, cabeçalho, rodapé, páginas internas e o modelo de artigo (livro técnico ilustrado).
- `_fonte/inicio.css`: a página inicial (revista editorial).
- `_fonte/inicio.json`: **destaque da página inicial** (troque o `slug` e gere de novo), os 4 guias de "Comece por aqui" e as 3 fotos de "Da oficina". "Novos no acervo" sai sozinho, pela data.
- `_fonte/site.js`: busca do cabeçalho, menu do celular, sumário e visualizador de diagramas (copiado para a raiz como `site.js`).
- `media/fontes/`: EB Garamond e Inter (SIL Open Font License 1.1, licenças junto), servidas do próprio site.
- Na geração, o corpo dos artigos recebe numeração das figuras (FIG. 01…), âncoras para o sumário, tabelas com rolagem própria no celular, destaque das notas de segurança e as cores e fontes da identidade nos diagramas. O texto em `artigos.json` não é alterado.
- O fundo de madeira com amostras (`_fonte/xiloteca.py`) não é mais aplicado; o arquivo continua na pasta.

Outros arquivos em `_fonte/`:
- `escolas.json`: a lista "Onde aprender" da página inicial.
- `pautas.json`: os próximos artigos ("Em preparação"). Quando um deles for publicado, retire-o daqui.
- `gerar.py`: monta todas as páginas.
Referências por país ficam em `_fonte/referencias.json`.
A pasta `_fonte/` não é servida ao público (`.htaccess`).
