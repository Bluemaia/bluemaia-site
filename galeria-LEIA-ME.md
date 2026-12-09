# Galeria – como juntar fotos sem pedir ao Claude

1. Põe as imagens (jpg, png, webp) numa pasta dentro de `public\assets\galeria\`:
   - `site` – o site, `faturacao` – programa de faturação, `equipamentos` – registo de equipamentos, `programa` – programa da BlueMaia.
   - Pasta nova = secção nova (o nome da pasta é o título).
2. Opcional: ficheiro `legendas.txt` na mesma pasta, uma linha por imagem: `ficheiro.png | PT | DE | EN | ES`. A ordem das linhas é a ordem na galeria.
3. Duplo clique em `Atualizar galeria.bat` (a primeira vez instala o Pillow).
4. No Orange Pi: `bash publicar.sh "fotos novas na galeria"`.

Notas: nunca mostrar dados de clientes (nomes, moradas, IBAN, telefones). Pasta ou ficheiro que começa por `_` fica de fora.
