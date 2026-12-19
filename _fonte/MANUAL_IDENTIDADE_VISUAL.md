<!-- Cópia do manual aprovado pelo autor (pacote SF_Etapa10_Pacote_Implementacao, 8/12/2026). Regra permanente desde 10/12/2026: todo artigo novo segue este manual. A pasta _fonte/ não vai para o servidor. -->

# Serras & Formas — Manual de identidade visual e editorial

**Versão 2.0 · 12 de dezembro de 2026 · Revisão fotográfica e contato; pacote de teste**

## 1. Conceito e escopo
Revista editorial contemporânea na home, fotografia contemplativa e didática nos conteúdos, livro técnico ilustrado nos artigos. Referências: leveza dos livros de Vic Tesolin, iluminação de Ishitani, clareza de JSK-koubou e autenticidade da oficina brasileira de Alexandre em Petrópolis. Não copiar a composição de obras de terceiros nem utilizar fotografias desses canais sem autorização. Os artigos, não o autor, são protagonistas. A música fica fora desta implementação.

## 2. Identidade cromática — Carvalho e Papel
| Token | Hex | Uso |
|---|---|---|
| Papel | #FCFBF7 | Fundo principal |
| Areia | #E7D8BF | Divisórias e áreas secundárias leves |
| Carvalho | #C6A477 | Linhas e detalhes |
| Nogueira | #806044 | Rótulos, subtítulos e acentos |
| Grafite | #292923 | Texto principal |

Predominância de papel e branco quente. Não usar verde ou dourado como grandes fundos. Para diagramas, complementar com madeira clara #D6B68B, aço #CDD0CB e terracota #A34E3C (pontos críticos). Carvalho claro não deve ser usado como cor de texto pequeno sobre papel sem validação de contraste. Sem sombras pesadas, gradientes, texturas artificiais ou bordas volumosas.

## 3. Tipografia — combinação A+B
EB Garamond para títulos editoriais, manchetes, subtítulos em itálico e corpo de artigos; Inter para marca tipográfica, menus, rótulos, metadados, tabelas e legendas. Utilizar fontes com licenças verificadas, fallback Georgia/serif e Arial/sans-serif. Não distribuir arquivos de fontes deste pacote.

| Elemento | Desktop | Mobile |
|---|---|---|
| Marca | 29–34 px | 22–25 px |
| Manchete | 48–56 px | 32–38 px |
| Título de artigo | 40–55 px, adaptável | 30–38 px |
| Títulos de seção | 30–34 px | 24–30 px |
| Subtítulos | 24 px | 22 px |
| Corpo de artigo | 22 px | 21 px |
| Menu | 14–15 px | 15 px |
| Legendas | 14 px | 14 px |
| Metadados | 12 px | 12 px |

As faixas reconciliam os primeiros estudos tipográficos com os protótipos posteriores aprovados. O protótipo responsivo é a referência de composição; ajustar por comprimento do título. Corpo alinhado à esquerda, entrelinha desktop ~1,7 e mobile ~1,62. Coluna de leitura de até 740 px. Evitar justificação, caixa alta em textos longos e pesos excessivos.

## 4. Cabeçalho — combinação A+B
Marca tipográfica centralizada em Inter, espaçamento entre letras, subtítulo “A arte de trabalhar a madeira” em EB Garamond itálico, linhas finas carvalho e fundo papel. Marca leva ao início. Menu desktop: Biblioteca, Escolas e cursos, Referências, Galeria, Contato, Buscar. Largura máxima 1280 px. Cabeçalho não fixo inicialmente. Preservar os arquivos do logotipo original; não excluir nem substituir o favicon sem aprovação. A busca deve utilizar o mecanismo real do acervo; a ligação à biblioteca nos protótipos é somente demonstrativa.

## 5. Home — Revista Editorial Dinâmica
Uma matéria selecionada com foto grande, categoria, manchete, resumo curto e link de leitura. Sem carrossel automático. Destacar artigos novos ou antigos, com seleção simples de editar no gerador. Após a matéria, três publicações recentes ordenadas por data real, sem duplicar o destaque se houver alternativa. A fotografia tem prioridade sobre a primeira dobra: não comprimir, esticar ou recortar a imagem para mostrar mais títulos na tela. Não reintroduzir o grande mosaico de categorias, a foto pessoal ou contadores dominantes na abertura.

Ordem aprovada: cabeçalho → matéria em destaque → Novos no acervo → Comece por aqui (plainas de metal, formão, espiga e furo, escolher madeira) → Explore por assunto → Aprender com quem faz → Da oficina → Sobre o projeto (foto com Morito) → rodapé.

Índice em três famílias: Na oficina (Oficina, Ferramentas manuais, Máquinas, Afiação, Acabamento); Da madeira à peça (Madeiras, Técnicas e encaixes, Projetos, Glossário); Cultura e aprendizado (Mestres e leituras, História, Formação, Traduções). Mapear aos identificadores existentes no repositório atual e incluir quaisquer categorias novas; não renomear slugs arbitrariamente. Guias essenciais permanentes, recentes automáticos e destaque semanal/quinzenal por configuração simples. Usar imagens retangulares, espaçamento generoso, sem textos sobrepostos e sem sombra. Fotos autênticas existentes antes de imagens genéricas.

## 6. Artigos — livro técnico ilustrado
Abertura com categoria, título, resumo, metadados e capa quando disponível. Corpo de até 740 px; sumário lateral sticky nos artigos longos, recolhível no mobile. Fotografias grandes, pares comparativos e sequências didáticas conforme o conteúdo. Legendas abaixo das figuras com FIG. 01 etc., texto explicativo, crédito e origem. Tabelas com linhas discretas e rolagem localizada no celular. Destaques sem excesso: Dica de oficina, Atenção à segurança, O que dizem os mestres, Nota técnica. Segurança não deve depender só de cor; incluir rótulo explícito. Referências e três artigos relacionados ao final, sem inventar links. Preservar texto, autoria, fontes, data, URLs e metadados. Não criar novas alegações técnicas para completar o layout.

**Perfis de designers e marcenarias (19/12/2026).** Use de 4 a 8 fotografias distintas no artigo, incluindo a capa. A maioria deve mostrar obras reais com autoria confirmada. Use a capa para uma dessas obras e evite repeti-la no corpo. Reserve no máximo duas fotos para contexto, sempre em minoria e com menor destaque visual. Quando houver duas, prefira colocá-las lado a lado. Identifique cada peça e a fonte na legenda. Confira a autoria no catálogo, no portfólio ou no perfil oficial. Diagramas e ilustrações ficam fora da contagem fotográfica.

Regra editorial para os demais artigos: 4 a 8 fotografias ou diagramas didáticos efetivamente distintos no corpo, além da capa; excluir logos, miniaturas de PDF e vídeo, ícones e elementos ornamentais. Uma composição com painéis pode ser contabilizada por figuras independentes claramente identificáveis; não inflar o total com subpartes decorativas de um único SVG. Auditar também qualidade, posicionamento, carregamento, licença e fidelidade técnica. Não substituir imagens válidas só para padronizar quantidade. Registrar exceções e pendências.

**Extensão:** até duas páginas A4. Confira a prévia de impressão. Quando o tema não couber com legibilidade e as imagens úteis, organize duas matérias autônomas com títulos próprios.

## 7. Fotografia — B+C
Contemplativa: luz natural lateral e difusa, sombras suaves, temperatura neutra levemente quente, valorização das fibras e textura. Didática: ângulos úteis, componentes visíveis, mãos e ferramentas corretas, detalhe nítido. Documental como complemento: preservar os registros reais da oficina. Não transformar a oficina em cenário estrangeiro; conservar alvenaria clara, piso de concreto, conduítes aparentes, bancadas e máquinas usadas. Evitar filtros pesados, HDR, saturação alaranjada e teatralização. Imagens de IA devem ser identificadas como ilustrativas, não como documentação de trabalho realizado. Revisar mecanicamente as operações, proteção e segurança. Imagens externas somente com licença compatível ou autorização comprovada; crédito sozinho não basta.

| Uso | Proporção e alvo |
|---|---|
| Destaque | 4:3, recorte real a partir do original ou proporção original |
| Card e guias | 3:2, recorte real; proporção original se o corte eliminar informação |
| Capa de artigo e galeria | Proporção original, sem corte |
| Oficina | 4:3 ou proporção original |
| Horizontal didática | 4:3, 1200 × 900 |
| Vertical | 3:4, 900 × 1200 |
| Macro | Conforme detalhe, ~1200 px lado maior |
| Sequência | 4:3, ~800 × 600 por foto |

Preferir WebP, sem ampliar artificialmente a resolução de originais pequenos. O recorte editorial é aplicado uma única vez ao arquivo original e identificado no nome do derivado pela proporção e ponto focal. A imagem renderizada segue sua proporção intrínseca (`width/height` automáticos), sem moldura bege, `object-fit: contain` em caixa fixa ou segundo recorte. `preservar_capa: true` conserva a fotografia completa também nos cartões; `enquadramento_capa` define o foco quando houver recorte. Em `_fonte/inicio.json`, usar `preservar` e `enquadramento`. Não apagar derivados antigos automaticamente. Manter proporção quando o recorte eliminar informação técnica. Usar dimensões explícitas, srcset/sizes quando útil, carregamento tardio abaixo da dobra e prioridade adequada para a imagem principal.

## 8. Diagramas — A+B+C
A: desenho técnico clássico para anatomia e componentes. B: perspectivas e vistas explodidas para encaixes e montagem. C: cortes, esquemas funcionais e comparações geométricas. Produzir SVG original com PNG alternativo quando necessário. Títulos EB Garamond; medidas e legendas Inter, português brasileiro, sistema métrico, linha fina e marca discreta. Indicar “sem escala” onde aplicável. Não usar ângulos ou medidas não confirmados; verificar manual do fabricante ou fonte técnica para procedimentos de máquina. Legendas legíveis no mobile e ampliação individual com controles acessíveis. Estudos conceituais anteriores não constituem aprovação mecânica para publicação.

## 9. Mobile — proposta A
Mesma identidade e conteúdo em coluna única; margem lateral ~20 px; cabeçalho com Biblioteca, Buscar e Menu expansível. Links e botões principais com alvo de toque de 44 px. Imagens proporcionais, tabelas com contêiner de rolagem, sumário expansível, diagramas em visualizador ampliável e retorno ao ponto de leitura. Cabeçalho sem fixação permanente; evitar animações e intersticiais. A versão mobile anterior já era funcional; não retirar funcionalidades. Testar 320, 390, 430, 768, 1440 px e laptop de 1366 × 768, zoom 200%, teclado, foco, Escape em modal, leitores de tela, Safari iOS e Android Chrome em aparelhos quando possível.

## 10. Implantação
Este manual e os protótipos são referências de implementação, não uma versão nova do site pronto para subir. Trabalhar sobre HEAD atualizado do GitHub, não sobre o ZIP de 06/12. No ZIP antigo verificado, existiam `_fonte/gerar.py`, `_fonte/artigos.json`, `_fonte/estilo.css`, `_fonte/inicio.css` e `style.css`; confirmar nomes e fluxo na versão atual. Aplicar mudanças nas fontes/gerador e regenerar os HTMLs, não apenas editá-los manualmente. Preservar workflow, hospedagem, links e conteúdo publicado. Fazer branch de revisão, apresentar prévias e diferenças e pedir autorização antes de merge/publicação. Ver o arquivo INSTRUCOES_CLAUDE.md para critérios de aceite.

## 11. Contato
Link no cabeçalho desktop, menu móvel, rodapé e página de fabricantes. Canais diretos de e-mail e WhatsApp; formulário local prepara a mensagem para envio pelo aplicativo escolhido, sem backend ou armazenamento no site. Não prometer que a mensagem foi enviada. Acolher dúvidas, críticas, sugestões, fabricantes, correções e questões de créditos/licenças.


### Refinamento da homepage e rodapé
Busca visível sob a chamada do destaque, encaminhando a palavra-chave à Biblioteca. Novos no acervo: miniaturas 3:2. Da oficina: miniaturas 4:3. As duas grades usam `object-fit: cover` e pontos focais quando necessário, sem barras nem distorção. Originais permanecem íntegros em artigos e galeria. Aviso de segurança com fundo claro e moldura terracota, créditos separados. Rodapé com fundo carvalho suave, três colunas em desktop, marca à esquerda, navegação e retorno ao topo no centro geométrico e autoria com assinatura ampliada à direita; no celular, marca, navegação e autoria em coluna centralizada.

### Mestres e escolas — apresentação na página inicial
Preservar a fotografia documental de Morito Ebine (Rafael Mollica). Ao lado, apresentar seis mestres e cinco instituições de ensino, sem repetir os mesmos nomes nas duas listas. Perfis e cursos do mesmo mestre são associados por links; não duplicar biografias. Rodapé: assinatura reduzida em 20%, de 190/195 px para 152/156 px; manter o restante da identidade.


### Protocolo de fotografia e auditoria contínua
Preferir fotografia própria e acervo CC0/domínio público, com registro da origem mesmo quando não exigido. Pinterest é apenas referência: não republicar sem comprovação. Em novos artigos, aplicar luz lateral difusa e neutra levemente quente, enquadramento contextual e detalhe macro, profundidade de campo suficiente, lado longo preferencial de 1600 px sem ampliação artificial, WebP responsivo e créditos junto de cada figura. Não trocar diagramas cotados ou de segurança por imagens geradas. Identificar visualização de IA como ilustração; nunca fingir documentação de peça construída ou mestre real. Ver relatório `_fonte/AUDITORIA_FOTOGRAFICA_2026-12-12.md` para triagem dos 71 artigos.
