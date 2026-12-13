// Uma prévia externa indisponível não deve deixar um quadro quebrado.
for (const foto of document.querySelectorAll('img.escola-foto')) {
  const remover = () => foto.remove();
  foto.addEventListener('error', remover, {once:true});
  if (foto.complete && !foto.naturalWidth) remover();
}
