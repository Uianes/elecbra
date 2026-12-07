# ELECBRA — Electronic Brain

Destinado a publicação de conteúdos educacionais em Computação.
Acessibilidade é um diferencial.

O **ELECBRA** é um projeto pessoal e autoral que reúne **meus livros, materiais didáticos e produções educacionais** em um único espaço digital, com o compromisso de **democratizar o acesso ao conhecimento**, valorizar a educação pública e fortalecer o uso de **tecnologias livres**.

🔗 elecbra.site/

---

## 🧠 Princípios do projeto

O ELECBRA é guiado por alguns princípios fundamentais:

- **Conhecimento como bem público**
- **Educação pública, gratuita e de qualidade**
- **Acesso aberto e licenças livres**
- **Tecnologia como meio de emancipação**
- **Produção acadêmica aplicada à realidade escolar**

---

## ✍️ Autoria

**Uianes Luiz Rockenbach Biondo**  
Professor de Computação • Educador • Pesquisador

---

## 🛠️ Tecnologias utilizadas

O projeto é desenvolvido com foco em simplicidade, longevidade e independência tecnológica:

- HTML5
- CSS3 (uma única folha: `assets/elecbra.css`)
- JavaScript ES5 (um único script: `assets/elecbra.js`), que funciona até em aparelhos antigos, como o iPad 2

✔️ Arquitetura 100% client-side  
✔️ Sem dependência de backend, frameworks ou fontes externas  
✔️ Cada capítulo pesa poucos KB; as bibliotecas de PDF e de apresentação só são baixadas quando o leitor pede  
✔️ Fácil manutenção e preservação a longo prazo

---

## 🗂️ Organização das pastas

```
index.html                  Página inicial (estante de livros)
assets/
  elecbra.css               Visual de todo o site
  elecbra.js                Ferramentas de leitura (texto, contraste, voz, PDF, slides)
  images/                   Capas, figuras dos capítulos e logo
  icons/                    Ícones do site
  vendor/                   Bibliotecas de terceiros (html2pdf, PptxGenJS)
  originais/                Imagens em alta resolução (não usadas pelas páginas)
<livro>/                    Uma pasta por livro
  index.html                Apresentação e sumário do livro
  1.html, 2.html, …         Capítulos
modelo/capitulo.html        Modelo para criar um capítulo novo
ferramentas/atualizar.py    Atualiza títulos, botões "Anterior/Próximo" e imagens-embutidas.js
ferramentas/agentes.py      Canônico, JSON-LD, versões .md, sitemap.xml e llms.txt (chamado pelo atualizar.py)
ferramentas/mysql-livro/     Fontes e montador do livro MySQL (exemplos testados de verdade)
```

---

## ✏️ Como publicar um capítulo novo

1. Copie `modelo/capitulo.html` para a pasta do livro (ex.: `licoes-de-logica/4.html`).
2. Escreva o texto dentro de `<article id="texto">`.
3. No `index.html` do livro, transforme o item do sumário em link (`<a href="4.html">…</a>`).
4. Rode `python3 ferramentas/atualizar.py`. Ele preenche o título da aba e os botões "Anterior" e "Próximo" de todos os capítulos, seguindo a ordem do sumário.

O script usa só o Python 3 que já vem no Linux e no macOS; no Windows, instale o Python pelo site oficial.

---

## 📄 Licenças e uso

Os conteúdos disponibilizados seguem, sempre que indicado, **licenças Creative Commons**, permitindo:

- uso educacional
- adaptação
- compartilhamento

Desde que respeitada a autoria.

Consulte cada obra para verificar a licença específica.

---

## 🤝 Contribuições e contato

O ELECBRA é um projeto vivo.

Sugestões, relatos de uso educacional e contribuições são bem-vindos, especialmente quando fortalecem a educação pública e o conhecimento livre.

---


Funcionalidades:

- [x] Aumentar e diminuir o texto (A+ / A−). A escolha fica salva entre os capítulos.
- [x] Alto contraste. A escolha fica salva entre os capítulos.
- [x] Navegar para o capítulo anterior e o próximo, inclusive pelas setas ← e → do teclado.
- [x] Imprimir o capítulo (com estilo próprio para impressão).
- [x] Gerar PDF do capítulo (o contraste e o zoom são desligados automaticamente durante a geração).
- [ ] Testar o .pdf em todas as plataformas.
- [ ] PDF pode cortar algumas coisas na divisão de páginas. Observar isso.
- [x] Data de última atualização do texto.
- [ ] Adicionar simulados para cada capítulo.
- [ ] Adicionar simulador para testar os comandos do capítulo.
- [x] Ler o texto em voz alta (SpeechSynthesis), em português, com pausar/continuar e velocidade.
- [ ] Testar funcionalidades de voz em outros navegadores.
- [x] Integração com o V-LIBRAS.
- [x] Navegação por teclado: todos os controles são botões de verdade, com foco visível e link "Pular para o texto".
- [x] Layout responsivo (o menu lateral, que falhava no Safari do celular, foi substituído por uma barra no topo).
- [x] Gerar .pptx. O slide gerado é um ponto de partida e vai requerer ajustes.
- [x] Meta description e meta author nas páginas.
- [x] Corrigido: ao sair de uma página de exercícios, o "voltar" ia para o capítulo errado.
- [x] Corrigido: capítulos inexistentes (ex.: MySQL 33, 35, 43, 45, 46) não quebram mais a navegação.
- [ ] Adicionar botão para mudar o idioma do texto.
- [ ] Adicionar botão para modo daltônico, alterando o padrão de cores.
- [ ] Para que o slide receba cor, é necessário adicionar CSS inline; talvez dê para fazer algo assim no gerador de slides.
- [ ] Quando copiar algo do texto, ir formatado com referência ABNT.
- [ ] Gerar .doc das páginas.

## Buscadores e agentes de IA

O `ferramentas/atualizar.py` também mantém, a cada execução: o link canônico e os dados estruturados (JSON-LD)
de cada página, uma versão Markdown de cada página (`.md` ao lado do `.html`), o `sitemap.xml` e o `llms.txt`.
O `robots.txt` (com a preferência de uso por IA, em `Content-Signal`) e o `.htaccess` são editados à mão.
O `.htaccess` entrega a versão `.md` a quem pede `Accept: text/markdown` e envia o cabeçalho `Link` para o `llms.txt`.
