# Crescimento editorial do Serras & Formas — 26/12/2026

## Objetivo
Aumentar a descoberta orgânica, o interesse de leitura e o compartilhamento sem clickbait, sem anúncios pagos e sem publicar em contas sociais não conectadas. As melhorias de arquitetura devem ser permanentes no gerador, não um remendo em HTML.

### Referência mensurada
Search Console, pesquisa Web, 13–24/12/2026: celular 2.083 impressões/12 cliques, desktop 490/10, tablet 6/0. A amostra é inicial e não representa todas as visitas. Acesso de leitura ao GA4 no GSC Wizard ainda não conectado; não inferir sessões ou visualizações de visitas diretas.

## 15 práticas aplicáveis sem depender de gravações ou novas contas

| # | Prática | Aplicação no Serras & Formas |
|---:|---|---|
| 1 | Chamadas editoriais informativas | Separar resumo e crédito, chamadas próprias para 20 novos artigos e resumo automático por metadados/chamadas nos demais. |
| 2 | Navegação mobile-first | Títulos alinhados à esquerda, leitura sem truncar no celular, cartões em coluna, controles utilizáveis ao toque. |
| 3 | Facilitar abertura de matéria | Foto, título e resumo na mesma âncora HTML rastreável, sem obrigar a procurar um botão. |
| 4 | Reduzir peso de imagens | Gerar srcset de resoluções adequadas à vitrine no build; reservar dimensões e manter fotos originais. |
| 5 | Priorizar imagem acima da dobra | Manter fetchpriority=high para capa e lazy loading para novidades abaixo da capa; aferir LCP, INP, CLS antes de prometer ganho. |
| 6 | Compartilhamento direto | WhatsApp, copiar URL canônica, Web Share quando suportado, sem scripts externos automáticos. |
| 7 | Retenção via RSS | Link no rodapé das páginas com script compartilhado e feed regenerado pelo build. |
| 8 | Preparação para Discover | Manter max-image-preview:large, OG e fotos relevantes; avaliar largura >=1200 px quando existir original adequado, sem ampliar artificialmente ou esconder crédito. |
| 9 | Títulos honestos | Promessa clara, comparação específica, correção de “Furo e espiga” mantendo URL; evitar clickbait. |
| 10 | Descrições exclusivas | Utilizar descrição própria em cada artigo, distinta de legenda; monitorar CTR após o ajuste. |
| 11 | Coleções temáticas | Manter guias de madeiras/acabamento em suas páginas de seção e cruzar artigos com links naturais; novos conteúdos entram na Biblioteca. |
| 12 | SEO de imagens | Manter nomes descritivos, alt contextual, sitemap de imagens e atribuição no artigo e expansão de crédito na vitrine. |
| 13 | Dados estruturados e rastreabilidade | Manter Article/BreadcrumbList, canônica, sitemap, robots, feed, llms; pré-voo do deploy. Não prometer rich results ou citação por IA. |
| 14 | Experiência e fontes | Continuar com fotografias documentais autorizadas, experiência real de oficina, fontes técnicas, referências de fabricantes e respostas diretas quando úteis. |
| 15 | Revisão contínua de buscas reais | Medir por dispositivo, comparar janelas consolidadas, identificar oportunidade de CTR, evitar repetir otimização antes de maturação. |

## Distribuição complementar
Pinterest: preparar Pins verticais 2:3 com fotografias próprias/autorizadas e destinação ao artigo. A publicação exige perfil conectado; não criar conta nem publicar automaticamente sem acesso autorizado.

## Fontes oficiais consultadas
- Google Search Central — Discover: https://developers.google.com/search/docs/appearance/google-discover
- Google Search Central — SEO Starter Guide: https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- Google — Conteúdo útil e centrado em pessoas: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Google — Títulos: https://developers.google.com/search/docs/appearance/title-link
- Google — SEO para imagens: https://developers.google.com/search/docs/appearance/google-images
- Google — Links: https://developers.google.com/search/docs/crawling-indexing/links-crawlable
- Google — Dados estruturados: https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
- Google — IA generativa: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- web.dev — Imagens responsivas: https://web.dev/learn/design/responsive-images
- web.dev — Core Web Vitals: https://web.dev/articles/vitals
- Google Analytics — Visão geral de tecnologia: https://support.google.com/analytics/answer/13820344?hl=pt-BR
- Pinterest Business — Pins: https://business.pinterest.com/how-to-make-pins/
- Pinterest Business — Criativos: https://business.pinterest.com/pt-br/creative-best-practices/

Não existe garantia de viralização. Os novos elementos são implementados no código com regressão automatizada; práticas já presentes são preservadas e as editoriais/analíticas demandam continuidade. Não se retiram direitos autorais nem créditos necessários: atribuição visível por ação em ícone da fotografia e na página do artigo.
