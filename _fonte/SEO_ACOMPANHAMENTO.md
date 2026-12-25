# Serras & Formas: acompanhamento de busca

Primeiro lote em 20/12/2026. Sem compras, anúncios, venda de posição no guia, inscrições comerciais nem mudanças na escolha de cookies.

## Medição inicial a preencher com exportações reais

- Google Search Console, propriedade `https://www.serraseformas.com.br/`: **Desempenho > Resultados da pesquisa**, tipo Web, últimos 28 e 90 dias. Exportar as abas Consultas, Páginas e Datas. Para diagnosticar consultas por página, exportar também com filtro de página nos endereços abaixo, quando houver volume. Não cruzar agregados de abas diferentes para inventar pares consulta/página.
- Bing Webmaster Tools, propriedade equivalente: exportar **Search Performance** nos mesmos períodos ou no mais próximo disponível, registrando o intervalo real. Consultar **AI Performance** apenas se estiver disponível. Para Google, verificar o relatório de IA generativa apenas se aparecer na propriedade.
- Acompanhar cliques, impressões, CTR e posição média por página. Comparar janelas equivalentes e usar dias completos. Não confundir sitemap válido ou envio IndexNow recebido com indexação, e não confundir impressões/citações com cliques ou receita.
- Primeira leitura de cobertura: sitemap principal, URL canônica escolhida pelo Google nas páginas pertinentes, alerta anterior de alternativa canônica e erro anterior de dados estruturados da página de perfil. Não iniciar validação de erros sem identificar primeiro se as URLs são as corretas.
- Experimento editorial inicial, escolhido pelo assunto e sem afirmar volume ou posição: Makita 2012NB, duas guias Harvey HW616, qual plaina comprar e guia de plainas. A Biblioteca também recebeu caminhos para serra de fita, afiação e madeira.
- Desempenho: avaliar home, Biblioteca e pelo menos dois artigos no PageSpeed/Lighthouse, anotando data e se o dado é de laboratório ou de usuários reais. Não dar nota quando não houver resultado.
- Mensurar cliques de parcerias/afiliados somente se houver piloto autorizado e com tratamento de dados revisado. Os guias e downloads da Harvey continuam fora da monetização. Nenhum `ads.txt` de exemplo ou conta publicitária fictícia.

Ao ter os relatórios, priorizar cinco páginas com impressões e oportunidade de CTR/relevância; criar pauta de conteúdo original e revisar resultados sem prometer classificação. Não repetir cadastro de Search Console, Bing, Analytics ou IndexNow.


## Nomes das fotografias — 25/12/2026

- Cada imagem nova deve receber um nome curto e descritivo em português, com a ferramenta, técnica, móvel ou assunto efetivamente fotografado; use hífens, evite acentos e mantenha os créditos e a legenda.
- Não repita palavras-chave sem necessidade e não altere o nome de arquivos já claramente identificados apenas para inserir "marcenaria".
- A migração de arquivos existentes é versionada em `_fonte/imagens-seo-nomes.json`. Antes do FTP, `.github/renomear_imagens_seo.py` cria aliases byte a byte, atualiza referências locais (incluindo srcset, sitemap de imagens, Open Graph e dados estruturados) e gera redirecionamentos permanentes. Os originais permanecem disponíveis como salvaguarda.
- Novas fotos devem ser nomeadas de forma semântica ao incorporar os arquivos. Acrescente ao mapa somente quando houver informação suficiente para nomear corretamente, sem modificar aliases publicados.
