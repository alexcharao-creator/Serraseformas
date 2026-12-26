# Pinterest — automação editorial (26/12/2026)

Feed exclusivo: https://www.serraseformas.com.br/pinterest.xml

A conta business deve ter o domínio reivindicado. Em Configurações > Importar conteúdo / Criar Pins em massa, conectar o feed RSS e selecionar a pasta pública Biblioteca de Marcenaria. O Pinterest pode levar até 24 horas para importar. Não conectar o feed geral do acervo.

A fila inicial tem sete artigos, um por dia de 26/12/2026 a 01/01/2027. O workflow existente executa diariamente às 08h de Brasília (horário aproximado; GitHub pode atrasar) e durante as publicações normais. Somente os itens cuja data de liberação já chegou entram no feed. Todos os itens publicados permanecem estáveis para reduzir risco de republicação.

Ao adicionar novos artigos: acrescente a fila `pinterest-fila.json` com data inédita, link de artigo, imagem local própria ou de direitos comprovados para redistribuição, título de até 100 caracteres, chamada e crédito. Verifique a foto e sua licença. Não usar automaticamente todo o acervo. O script converte para JPEG sem cortar a foto; proporções são preservadas. Após 01/01/2027, a fila deve receber novas entradas; a automação não inventa publicações.

Referência: https://help.pinterest.com/pt-br/business/article/auto-publish-pins-from-your-rss-feed
