/* ELECBRA — script único do site.
   Escrito em JavaScript ES5 para funcionar também em aparelhos antigos
   (iPad 2 / iOS 9). As bibliotecas pesadas (PDF e apresentação) só são
   baixadas quando o leitor clica no botão correspondente. */
(function (window, document) {
  'use strict';

  var raiz = document.documentElement;
  var CHAVE_ZOOM = 'elecbra-zoom';
  var CHAVE_CONTRASTE = 'elecbra-contraste';
  var NIVEIS = [0.85, 1, 1.15, 1.3, 1.5, 1.75, 2];
  var TAMANHO_BASE = 106.25; /* % — igual ao elecbra.css */

  /* ---------- Endereço da pasta assets (para achar vendor/ e images/) ---------- */
  var base = (function () {
    var scripts = document.getElementsByTagName('script');
    for (var i = scripts.length - 1; i >= 0; i--) {
      var src = scripts[i].getAttribute('src') || '';
      if (/elecbra\.js(\?.*)?$/.test(src)) {
        return scripts[i].src.replace(/elecbra\.js(\?.*)?$/, '');
      }
    }
    return 'assets/';
  })();

  /* ---------- Preferências salvas (zoom e contraste) ---------- */
  function ler(chave) {
    try { return window.localStorage.getItem(chave); } catch (e) { return null; }
  }
  function gravar(chave, valor) {
    try { window.localStorage.setItem(chave, valor); } catch (e) { /* modo privado */ }
  }

  var nivel = parseInt(ler(CHAVE_ZOOM), 10);
  if (isNaN(nivel) || nivel < 0 || nivel >= NIVEIS.length) { nivel = 1; }

  function aplicarZoom() {
    raiz.style.fontSize = (TAMANHO_BASE * NIVEIS[nivel]) + '%';
  }
  function contrasteAtivo() { return /(^|\s)contraste(\s|$)/.test(raiz.className); }
  function definirContraste(ativo) {
    raiz.className = raiz.className.replace(/(^|\s)contraste(\s|$)/g, ' ').replace(/^\s+|\s+$/g, '');
    if (ativo) { raiz.className += (raiz.className ? ' ' : '') + 'contraste'; }
  }

  /* Aplicado antes de a página aparecer, para não piscar. */
  aplicarZoom();
  definirContraste(ler(CHAVE_CONTRASTE) === '1');

  /* ---------- Utilidades ---------- */
  function $(id) { return document.getElementById(id); }

  function botao(id, texto, rotulo, extraClasse) {
    var b = document.createElement('button');
    b.type = 'button';
    b.id = id;
    b.className = 'botao' + (extraClasse ? ' ' + extraClasse : '');
    b.innerHTML = texto;
    if (rotulo) { b.setAttribute('aria-label', rotulo); b.title = rotulo; }
    return b;
  }

  function grupo(rotulo, itens) {
    var g = document.createElement('div');
    g.className = 'grupo';
    g.setAttribute('role', 'group');
    g.setAttribute('aria-label', rotulo);
    for (var i = 0; i < itens.length; i++) { g.appendChild(itens[i]); }
    return g;
  }

  function avisar(msg) {
    var a = $('aviso');
    if (a) { a.innerHTML = ''; a.appendChild(document.createTextNode(msg)); }
  }

  var carregados = {};
  function carregarScript(nome, pronto) {
    if (carregados[nome] === true) { pronto(); return; }
    if (carregados[nome]) { carregados[nome].push(pronto); return; }
    carregados[nome] = [pronto];
    var s = document.createElement('script');
    s.src = base + 'vendor/' + nome;
    s.onload = function () {
      var fila = carregados[nome];
      carregados[nome] = true;
      for (var i = 0; i < fila.length; i++) { fila[i](); }
    };
    s.onerror = function () {
      carregados[nome] = null;
      avisar('Não foi possível carregar o recurso. Verifique a conexão e tente de novo.');
    };
    document.body.appendChild(s);
  }

  function tituloCapitulo() {
    var h = document.querySelector('#texto h1') || document.querySelector('#texto h2');
    return h ? (h.innerText || h.textContent).replace(/^\s+|\s+$/g, '') : document.title;
  }

  /* ---------- Leitura em voz alta ---------- */
  var voz = {
    trechos: [], indice: 0, falando: false, pausado: false, rapidez: 1, geracao: 0
  };

  function vozPortugues() {
    if (!window.speechSynthesis || !window.speechSynthesis.getVoices) { return null; }
    var lista = window.speechSynthesis.getVoices();
    for (var i = 0; i < lista.length; i++) {
      if (/^pt[-_]BR/i.test(lista[i].lang)) { return lista[i]; }
    }
    for (var j = 0; j < lista.length; j++) {
      if (/^pt/i.test(lista[j].lang)) { return lista[j]; }
    }
    return null;
  }

  function prepararTrechos() {
    var texto = $('texto');
    var bruto = texto ? (texto.innerText || texto.textContent) : '';
    var partes = bruto.split(/\n+/);
    var saida = [];
    for (var i = 0; i < partes.length; i++) {
      var p = partes[i].replace(/^\s+|\s+$/g, '');
      if (p) { saida.push(p); }
    }
    return saida;
  }

  function falarDe(indice) {
    var sintese = window.speechSynthesis;
    voz.geracao++;
    var minha = voz.geracao;
    sintese.cancel();
    if (indice >= voz.trechos.length) { pararVoz(); return; }
    voz.indice = indice;
    var u = new window.SpeechSynthesisUtterance(voz.trechos[indice]);
    u.lang = 'pt-BR';
    u.rate = voz.rapidez;
    var v = vozPortugues();
    if (v) { u.voice = v; }
    u.onend = function () {
      if (minha === voz.geracao && voz.falando && !voz.pausado) { falarDe(voz.indice + 1); }
    };
    sintese.speak(u);
  }

  function atualizarBotoesVoz() {
    var ouvir = $('b-ouvir'), pausar = $('b-pausar');
    if (!ouvir) { return; }
    ouvir.innerHTML = voz.falando ? 'Parar' : 'Ouvir';
    ouvir.setAttribute('aria-pressed', voz.falando ? 'true' : 'false');
    pausar.disabled = !voz.falando;
    pausar.innerHTML = voz.pausado ? 'Continuar' : 'Pausar';
  }

  function pararVoz() {
    voz.geracao++;
    voz.falando = false;
    voz.pausado = false;
    if (window.speechSynthesis) { window.speechSynthesis.cancel(); }
    atualizarBotoesVoz();
  }

  function alternarOuvir() {
    if (voz.falando) { pararVoz(); return; }
    voz.trechos = prepararTrechos();
    voz.falando = true;
    voz.pausado = false;
    atualizarBotoesVoz();
    falarDe(0);
  }

  function alternarPausa() {
    if (!voz.falando) { return; }
    if (voz.pausado) {
      voz.pausado = false;
      /* Retomar recomeçando o trecho atual é mais confiável que resume() em vários navegadores. */
      falarDe(voz.indice);
    } else {
      voz.pausado = true;
      voz.geracao++;
      window.speechSynthesis.cancel();
    }
    atualizarBotoesVoz();
  }

  function mudarRapidez(delta) {
    voz.rapidez = Math.max(0.5, Math.min(2, Math.round((voz.rapidez + delta) * 100) / 100));
    avisar('Velocidade da voz: ' + String(voz.rapidez).replace('.', ',') + 'x');
    if (voz.falando && !voz.pausado) { falarDe(voz.indice); }
  }

  /* ---------- Sem contraste e sem zoom durante a exportação ---------- */
  function semPreferencias(acao) {
    var tinhaContraste = contrasteAtivo();
    var nivelAntes = nivel;
    definirContraste(false);
    nivel = 1; aplicarZoom();
    function restaurar() {
      definirContraste(tinhaContraste);
      nivel = nivelAntes; aplicarZoom();
    }
    try { acao(restaurar); } catch (e) { restaurar(); throw e; }
  }

  /* A biblioteca de PDF corta a página em fatias de altura fixa, sem olhar o texto.
     Antes de gerar, montamos uma cópia do capítulo na largura exata da página e
     empurramos para a página seguinte cada parágrafo, item, código ou tabela que
     ficaria dividido entre duas páginas. */
  var NAO_CORTAR = 'p, li, h2, h3, dt, dd, pre, .code, img, tr, caption, .modelo, .venn, figure, blockquote, #autor, .saida-erro';
  var MARGEM_MM = 20, LARGURA_MM = 210 - 2 * MARGEM_MM, ALTURA_MM = 297 - 2 * MARGEM_MM;

  function topoRelativo(el, raizEl) {
    return el.getBoundingClientRect().top - raizEl.getBoundingClientRect().top;
  }

  function paginar(copia) {
    var regua = document.createElement('div');
    regua.style.height = ALTURA_MM + 'mm';
    copia.parentNode.appendChild(regua);
    var H = regua.getBoundingClientRect().height;
    regua.parentNode.removeChild(regua);
    var folga = 6; /* px de segurança para arredondamentos */
    var itens = copia.querySelectorAll(NAO_CORTAR);
    for (var i = 0; i < itens.length; i++) {
      var el = itens[i];
      for (var tentativa = 0; tentativa < 4; tentativa++) {
        var topo = topoRelativo(el, copia);
        var alt = el.getBoundingClientRect().height;
        /* títulos e frases como "Exemplo:" ficam na mesma página do bloco seguinte */
        var prox = el.nextElementSibling;
        if (prox && (el.tagName === 'H2' || el.tagName === 'H3' || el.tagName === 'DT' ||
            (el.tagName === 'P' && /:\s*$/.test(el.textContent) && el.textContent.length < 200))) {
          var junto = topoRelativo(prox, copia) + Math.min(prox.getBoundingClientRect().height, H / 3) - topo;
          if (junto < H - folga) { alt = junto; }
        }
        if (alt <= 0 || alt > H - folga) { break; }          /* maior que uma página: deixa cortar */
        var pagina = Math.floor(topo / H);
        var fimDaPagina = (pagina + 1) * H - folga;
        if (topo + alt <= fimDaPagina) { break; }             /* cabe: nada a fazer */
        var falta = (pagina + 1) * H - topo + 1;
        if (el.tagName === 'TR') {                             /* linhas de tabela: espaço dentro das células */
          var cel = el.children;
          for (var c = 0; c < cel.length; c++) {
            cel[c].style.paddingTop = (parseFloat(window.getComputedStyle(cel[c]).paddingTop) + falta) + 'px';
          }
        } else {
          var atual = parseFloat(window.getComputedStyle(el).marginTop) || 0;
          el.style.marginTop = (atual + falta) + 'px';
        }
      }
    }
  }

  /* ---------- Imagens e diagramas para o PDF e a apresentação ----------
     Ao abrir o site direto do computador (file://), o navegador não deixa os scripts
     copiarem as imagens. Por isso cada livro tem um imagens-embutidas.js (criado pelo
     ferramentas/atualizar.py) com uma cópia delas, baixado só quando é preciso. */
  var imagensCarregadas = false;
  function carregarImagensEmbutidas(pronto) {
    if (imagensCarregadas || window.ELECBRA_IMAGENS) { pronto(); return; }
    var s = document.createElement('script');
    s.src = 'imagens-embutidas.js';
    s.onload = s.onerror = function () { imagensCarregadas = true; pronto(); };
    document.getElementsByTagName('head')[0].appendChild(s);
  }

  /* Devolve { data, w, h } com a imagem em data URL, ou null se não for possível */
  function dadosDaImagem(img) {
    var mapa = window.ELECBRA_IMAGENS || {};
    var src = img.getAttribute('src');
    if (mapa[src]) {
      return { data: mapa[src], w: img.naturalWidth || img.width || 400, h: img.naturalHeight || img.height || 300 };
    }
    try {
      if (!img.naturalWidth) { return null; }
      var c = document.createElement('canvas');
      c.width = img.naturalWidth; c.height = img.naturalHeight;
      var ctx = c.getContext('2d');
      ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, c.width, c.height);
      ctx.drawImage(img, 0, 0);
      return { data: c.toDataURL('image/png'), w: img.naturalWidth, h: img.naturalHeight };
    } catch (e) {
      return null;
    }
  }

  /* Transforma um desenho SVG da página em imagem PNG, com as cores aplicadas */
  var PROPS_SVG = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'opacity', 'font-family', 'font-size', 'font-weight'];
  function svgParaPng(svg, pronto) {
    try {
      var r = svg.getBoundingClientRect();
      var w = Math.round(r.width) || 200, h = Math.round(r.height) || 120, escala = 3;
      var copia = svg.cloneNode(true);
      var de = svg.getElementsByTagName('*'), para = copia.getElementsByTagName('*');
      for (var i = 0; i < de.length; i++) {
        var cs = window.getComputedStyle(de[i]);
        for (var p = 0; p < PROPS_SVG.length; p++) {
          var v = cs.getPropertyValue(PROPS_SVG[p]);
          if (v) { para[i].setAttribute(PROPS_SVG[p], v); }
        }
        para[i].removeAttribute('class');
      }
      copia.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
      copia.setAttribute('width', w);
      copia.setAttribute('height', h);
      var xml = new window.XMLSerializer().serializeToString(copia);
      var im = new window.Image();
      im.onload = function () {
        try {
          var c = document.createElement('canvas');
          c.width = w * escala; c.height = h * escala;
          var ctx = c.getContext('2d');
          ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, c.width, c.height);
          ctx.drawImage(im, 0, 0, c.width, c.height);
          pronto({ data: c.toDataURL('image/png'), w: w, h: h });
        } catch (e) { pronto(null); }
      };
      im.onerror = function () { pronto(null); };
      im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(xml);
    } catch (e) { pronto(null); }
  }

  /* Converte todos os SVG de um trecho; guarda o resultado em svg.elecbraPng */
  function converterSvgs(raizEl, pronto) {
    var svgs = raizEl.getElementsByTagName('svg');
    var lista = [];
    for (var i = 0; i < svgs.length; i++) { lista.push(svgs[i]); }
    var faltam = lista.length;
    if (!faltam) { pronto(); return; }
    function um(svg) {
      svgParaPng(svg, function (res) {
        svg.elecbraPng = res;
        faltam--;
        if (!faltam) { pronto(); }
      });
    }
    for (var j = 0; j < lista.length; j++) { um(lista[j]); }
  }

  /* ---------- PDF ---------- */
  function gerarPdf() {
    avisar('Preparando o PDF…');
    carregarScript('html2pdf.bundle.min.js', function () {
      carregarImagensEmbutidas(function () {
        semPreferencias(function (restaurar) {
          var original = $('texto');
          var caixa = document.createElement('div');
          caixa.setAttribute('aria-hidden', 'true');
          caixa.style.cssText = 'position:absolute;left:-10000px;top:0;width:' + LARGURA_MM + 'mm;background:#fff';
          var copia = original.cloneNode(true);
          copia.className = (copia.className ? copia.className + ' ' : '') + 'copia-pdf';
          caixa.appendChild(copia);
          /* a cópia precisa dos mesmos estilos do capítulo: ela usa o id enquanto o PDF é gerado */
          original.id = 'texto-original';
          document.body.appendChild(caixa);
          var semImagem = 0;

          function limpar() {
            if (caixa.parentNode) { caixa.parentNode.removeChild(caixa); }
            original.id = 'texto';
            restaurar();
          }

          /* imagens: usa a cópia embutida; se não houver, deixa um aviso no lugar */
          var imgsOrig = original.getElementsByTagName('img'), imgs = copia.getElementsByTagName('img');
          for (var i = imgs.length - 1; i >= 0; i--) {
            var dados = dadosDaImagem(imgsOrig[i]);
            if (dados) {
              imgs[i].src = dados.data;
            } else {
              var aviso = document.createElement('p');
              aviso.appendChild(document.createTextNode('[Imagem: ' + (imgs[i].alt || 'veja o livro no site') + ']'));
              imgs[i].parentNode.replaceChild(aviso, imgs[i]);
              semImagem++;
            }
          }

          /* diagramas em SVG: a biblioteca de PDF não os desenha, então viram imagens */
          converterSvgs(copia, function () {
            var svgs = copia.getElementsByTagName('svg');
            for (var s = svgs.length - 1; s >= 0; s--) {
              var svg = svgs[s], png = svg.elecbraPng;
              var r = svg.getBoundingClientRect();
              if (png) {
                var img = document.createElement('img');
                img.src = png.data;
                img.alt = '';
                img.style.width = r.width + 'px';
                img.style.height = r.height + 'px';
                img.style.display = 'inline-block';
                img.style.margin = '0';
                svg.parentNode.replaceChild(img, svg);
              }
            }
            try { paginar(copia); } catch (e) { /* se falhar, gera assim mesmo */ }

            var opcoes = {
              margin: MARGEM_MM,
              filename: tituloCapitulo() + '.pdf',
              image: { type: 'jpeg', quality: 0.95 },
              html2canvas: { scale: 2 },
              jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }
            };
            window.html2pdf().set(opcoes).from(copia).save().then(function () {
              limpar();
              avisar('PDF baixado.' + (semImagem ? ' Algumas imagens não puderam ser incluídas.' : ''));
            }, function () {
              limpar();
              avisar('Não foi possível gerar o PDF neste navegador. Use “Imprimir” e escolha “Salvar como PDF”.');
            });
          });
        });
      });
    });
  }

  /* ---------- Apresentação (.pptx) ---------- */
  var LOGO_PPTX = 'data:image/png;base64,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';

  function texto(el) { return (el.innerText || el.textContent || '').replace(/^\s+|\s+$/g, ''); }

  function linhasDaTabela(tabela) {
    var linhas = [], trs = tabela.querySelectorAll('tr');
    for (var r = 0; r < trs.length && r < 14; r++) {
      var linha = [], cel = trs[r].querySelectorAll('td, th');
      for (var c = 0; c < cel.length; c++) {
        linha.push({ text: texto(cel[c]), options: r === 0 && cel[c].tagName === 'TH' ? { bold: true, fill: { color: 'F1EDFC' } } : {} });
      }
      linhas.push(linha);
    }
    return linhas;
  }

  /* Coloca uma imagem dentro de uma área, sem distorcer */
  function imagemNaArea(slide, img, x, y, w, h) {
    var esc = Math.min(w / img.w, h / img.h);
    slide.addImage({ data: img.data, x: x + (w - img.w * esc) / 2, y: y + (h - img.h * esc) / 2, w: img.w * esc, h: img.h * esc });
  }

  /* Modelo relacional (caixas com nome da tabela e campos) vira uma tabela editável */
  function modeloComoTabela(slide, modelo, x, y, w) {
    var ps = modelo.getElementsByTagName('p'), linhas = [];
    for (var i = 0; i < ps.length; i++) {
      var t = texto(ps[i]);
      if (i === 0) {
        linhas.push([{ text: t, options: { bold: true, color: 'FFFFFF', fill: { color: '5B2BD6' }, align: 'center' } }]);
      } else {
        linhas.push([{ text: t, options: { fontFace: 'Courier New', underline: /^PK/.test(t) } }]);
      }
    }
    slide.addTable(linhas, { x: x, y: y, w: w, fontSize: 14, border: { type: 'solid', color: '16161D', pt: 1.5 } });
  }

  function gerarApresentacao() {
    avisar('Preparando a apresentação…');
    carregarScript('pptxgen.bundle.js', function () {
      carregarImagensEmbutidas(function () {
        semPreferencias(function (restaurar) {
          converterSvgs($('texto'), function () {
            try { montarApresentacao(); } catch (e) { avisar('Não foi possível gerar a apresentação: ' + (e && e.message || e)); }
            restaurar();
          });
        });
      });
    });
  }

  function montarApresentacao() {
    var titulo = tituloCapitulo();
    var semImagem = 0;
    var pptx = new window.PptxGenJS();
    pptx.layout = 'LAYOUT_WIDE';
    pptx.defineSlideMaster({
      title: 'ELECBRA',
      background: { color: 'FFFFFF' },
      objects: [
        { rect: { x: 0, y: 0, w: '100%', h: 0.12, fill: { color: '5B2BD6' } } },
        { image: { x: 12.4, y: 6.8, w: 0.5, h: 0.5, data: LOGO_PPTX } }
      ],
      slideNumber: { x: 0.3, y: '92%', color: '5E5E6E', fontSize: 10 }
    });
    var capa = pptx.addSlide({ masterName: 'ELECBRA' });
    capa.addText(titulo, { x: 0.8, y: 2.4, w: 11.7, h: 1.8, fontSize: 40, bold: true, color: '16161D' });
    capa.addText(document.title.split('|').slice(1, 2).join('').replace(/^\s+|\s+$/g, ''), { x: 0.8, y: 4.2, w: 11.7, h: 0.6, fontSize: 18, color: '5B2BD6' });

    var pendente = '';            /* frase que apresenta o bloco seguinte ("Exemplo:") */
    function novoSlide() {
      var sl = pptx.addSlide({ masterName: 'ELECBRA' });
      var y = 0.5;
      if (pendente) {
        sl.addText(pendente, { x: 0.8, y: 0.4, w: 11.7, h: 0.8, fontSize: 20, color: '5E5E6E', fit: 'shrink' });
        y = 1.3; pendente = '';
      }
      return { s: sl, y: y };
    }

    var elementos = document.querySelectorAll('#texto > *');
    for (var i = 0; i < elementos.length; i++) {
      var el = elementos[i];
      var tag = el.tagName.toLowerCase();
      var cls = ' ' + (el.className || '') + ' ';
      if (tag === 'br' || tag === 'h1' || el.id === 'autor' || tag === 'script') { continue; }
      var t = texto(el);
      if (tag === 'p' && (cls.indexOf(' rot-resultado ') > -1 || (/:$/.test(t) && t.length < 200))) {
        pendente = pendente ? pendente + ' ' + t : t;
        continue;
      }
      if (tag === 'h2' || tag === 'h3') {
        var sec = pptx.addSlide({ masterName: 'ELECBRA' });
        sec.addText(t, { x: 0.8, y: 2.8, w: 11.7, h: 1.2, fontSize: 32, bold: true, color: '5B2BD6' });
        pendente = '';
        continue;
      }
      var tabela = tag === 'table' ? el : el.querySelector('table');
      var imgs = tag === 'img' ? [el] : el.querySelectorAll('img');
      var svgs = tag === 'svg' ? [el] : el.querySelectorAll('svg');
      var modelos = cls.indexOf(' modelo ') > -1 ? [el] : el.querySelectorAll('.modelo');
      var codigo = cls.indexOf(' code ') > -1 && el.querySelector('pre');
      var n = novoSlide();
      var altura = 6.6 - n.y;
      if (codigo) {
        var tc = texto(codigo), nl = tc.split('\n').length;
        n.s.addText(tc, { x: 0.8, y: n.y, w: 11.7, h: Math.min(altura, 0.5 + nl * 0.36), fontSize: 18, fontFace: 'Courier New',
          color: '16161D', fill: { color: 'F1EDFC' }, valign: 'top', fit: 'shrink', margin: 12 });
      } else if (modelos.length) {
        /* uma ou duas tabelas do modelo, lado a lado, com a relação entre elas */
        var larg = modelos.length > 1 ? 4.8 : 6;
        var rel = el.querySelector('.modelo-rel');
        for (var m = 0; m < modelos.length; m++) {
          modeloComoTabela(n.s, modelos[m], 0.8 + m * (larg + 2.1), n.y + 0.3, larg);
        }
        if (rel && modelos.length > 1) {
          n.s.addText(texto(rel), { x: 0.8 + larg, y: n.y + 0.3, w: 2.1, h: 0.6, fontSize: 18, align: 'center', fontFace: 'Courier New' });
        }
      } else if (svgs.length) {
        /* diagramas: em grade, com a legenda de cada figura embaixo */
        var cols = svgs.length > 1 ? 2 : 1, filas = Math.ceil(svgs.length / cols);
        var cw = 11.7 / cols, ch = altura / filas;
        for (var g = 0; g < svgs.length; g++) {
          var cx = 0.8 + (g % cols) * cw, cy = n.y + Math.floor(g / cols) * ch;
          var fig = svgs[g].parentNode, leg = fig && fig.getElementsByTagName('figcaption')[0];
          if (svgs[g].elecbraPng) {
            imagemNaArea(n.s, svgs[g].elecbraPng, cx + 0.2, cy, cw - 0.4, ch - (leg ? 0.5 : 0.1));
          } else {
            semImagem++;
            var tt = svgs[g].getElementsByTagName('title')[0];
            n.s.addText('[' + (tt ? texto(tt) : 'Diagrama') + ']', { x: cx, y: cy, w: cw, h: ch - 0.5, fontSize: 14, italic: true, color: '5E5E6E' });
          }
          if (leg) { n.s.addText(texto(leg), { x: cx, y: cy + ch - 0.5, w: cw, h: 0.45, fontSize: 16, bold: true, align: 'center' }); }
        }
      } else if (tabela) {
        var cap = tabela.querySelector('caption');
        if (cap) { n.s.addText(texto(cap), { x: 0.6, y: n.y - 0.1, w: 12, h: 0.5, fontSize: 16, bold: true }); n.y += 0.5; }
        n.s.addTable(linhasDaTabela(tabela), { x: 0.6, y: n.y, w: 12.1, fontSize: 14, border: { type: 'solid', color: '16161D', pt: 1 }, autoPage: false });
      } else if (imgs.length) {
        var im = dadosDaImagem(imgs[0]);
        if (im) {
          imagemNaArea(n.s, im, 0.8, n.y, 11.7, altura);
        } else {
          semImagem++;
          n.s.addText('[Imagem: ' + (imgs[0].alt || 'veja o livro') + ']', { x: 0.8, y: n.y, w: 11.7, h: 2, fontSize: 18, italic: true, color: '5E5E6E' });
        }
      } else if (tag === 'ul' || tag === 'ol' || tag === 'dl') {
        var itens = [], lis = el.querySelectorAll(tag === 'dl' ? 'dt, dd' : 'li');
        for (var k = 0; k < lis.length; k++) {
          var ehDt = lis[k].tagName === 'DT';
          itens.push({ text: texto(lis[k]).replace(/\s+/g, ' '), options: { bullet: tag === 'ol' ? { type: 'number' } : (tag === 'dl' ? (ehDt ? true : false) : true), bold: ehDt, indentLevel: tag === 'dl' && !ehDt ? 1 : 0, breakLine: true } });
        }
        n.s.addText(itens, { x: 0.8, y: n.y, w: 11.7, h: altura, fontSize: 20, color: '16161D', valign: 'top', fit: 'shrink' });
      } else if (t) {
        n.s.addText(t, { x: 0.8, y: n.y, w: 11.7, h: altura, fontSize: 22, color: '16161D', valign: 'top', fit: 'shrink' });
      }
    }
    var fim = function () {
      avisar('Apresentação baixada. Ela é um ponto de partida: revise os slides antes de usar.' +
        (semImagem ? ' Algumas imagens não puderam ser incluídas.' : ''));
    };
    var r = pptx.writeFile({ fileName: titulo + '.pptx' });
    if (r && r.then) { r.then(fim, function (e) { avisar('Não foi possível gerar a apresentação: ' + (e && e.message || e)); }); }
    else { fim(); }
  }

  /* ---------- Barra de ferramentas ---------- */
  function montarFerramentas(lugar) {
    var interno = document.createElement('div');
    interno.className = 'ferramentas-interno';

    var menos = botao('b-menos', 'A−', 'Diminuir o tamanho do texto');
    var mais = botao('b-mais', 'A+', 'Aumentar o tamanho do texto');
    var contraste = botao('b-contraste', 'Alto contraste');
    contraste.setAttribute('aria-pressed', contrasteAtivo() ? 'true' : 'false');
    interno.appendChild(grupo('Texto', [menos, mais, contraste]));

    var temVoz = !!(window.speechSynthesis && window.SpeechSynthesisUtterance);
    if (temVoz) {
      var ouvir = botao('b-ouvir', 'Ouvir', null, 'botao-forte');
      ouvir.setAttribute('aria-pressed', 'false');
      var pausar = botao('b-pausar', 'Pausar');
      pausar.disabled = true;
      var lento = botao('b-lento', 'Voz −', 'Diminuir a velocidade da voz');
      var rapido = botao('b-rapido', 'Voz +', 'Aumentar a velocidade da voz');
      interno.appendChild(grupo('Leitura em voz alta', [ouvir, pausar, lento, rapido]));
    }

    var maisOpcoes = botao('b-opcoes', 'Mais opções');
    maisOpcoes.setAttribute('aria-expanded', 'false');
    maisOpcoes.setAttribute('aria-controls', 'painel-opcoes');
    interno.appendChild(grupo('Outras ações', [maisOpcoes]));

    var painel = document.createElement('div');
    painel.id = 'painel-opcoes';
    painel.className = 'painel';
    painel.hidden = true;
    painel.setAttribute('hidden', '');
    painel.appendChild(grupo('Salvar e compartilhar', [
      botao('b-imprimir', 'Imprimir'),
      botao('b-pdf', 'Baixar PDF'),
      botao('b-pptx', 'Gerar apresentação', 'Gerar apresentação de slides (.pptx)')
    ]));
    var dica = document.createElement('p');
    dica.className = 'aviso';
    dica.innerHTML = 'Atalhos: as setas ← e → do teclado levam ao capítulo anterior e ao próximo.';
    painel.appendChild(dica);
    interno.appendChild(painel);

    var aviso = document.createElement('p');
    aviso.id = 'aviso';
    aviso.className = 'aviso';
    aviso.setAttribute('role', 'status');
    aviso.setAttribute('aria-live', 'polite');
    interno.appendChild(aviso);

    lugar.appendChild(interno);
    var barra = document.createElement('div');
    barra.className = 'progresso';
    barra.id = 'progresso';
    barra.setAttribute('aria-hidden', 'true');
    lugar.appendChild(barra);

    menos.onclick = function () {
      if (nivel > 0) { nivel--; aplicarZoom(); gravar(CHAVE_ZOOM, nivel); }
      avisar('Tamanho do texto: ' + Math.round(NIVEIS[nivel] * 100) + '%');
    };
    mais.onclick = function () {
      if (nivel < NIVEIS.length - 1) { nivel++; aplicarZoom(); gravar(CHAVE_ZOOM, nivel); }
      avisar('Tamanho do texto: ' + Math.round(NIVEIS[nivel] * 100) + '%');
    };
    contraste.onclick = function () {
      var ativo = !contrasteAtivo();
      definirContraste(ativo);
      gravar(CHAVE_CONTRASTE, ativo ? '1' : '0');
      contraste.setAttribute('aria-pressed', ativo ? 'true' : 'false');
    };
    if (temVoz) {
      $('b-ouvir').onclick = alternarOuvir;
      $('b-pausar').onclick = alternarPausa;
      $('b-lento').onclick = function () { mudarRapidez(-0.25); };
      $('b-rapido').onclick = function () { mudarRapidez(0.25); };
      window.addEventListener('pagehide', pararVoz);
    }
    maisOpcoes.onclick = function () {
      var aberto = maisOpcoes.getAttribute('aria-expanded') === 'true';
      maisOpcoes.setAttribute('aria-expanded', aberto ? 'false' : 'true');
      if (aberto) { painel.setAttribute('hidden', ''); } else { painel.removeAttribute('hidden'); }
    };
    $('b-imprimir').onclick = function () { window.print(); };
    $('b-pdf').onclick = gerarPdf;
    $('b-pptx').onclick = gerarApresentacao;
  }

  /* ---------- Barra de progresso da leitura ---------- */
  function acompanharLeitura() {
    var barra = $('progresso');
    if (!barra) { return; }
    var agendado = false;
    function atualizar() {
      agendado = false;
      var doc = document.documentElement;
      var total = doc.scrollHeight - window.innerHeight;
      var pos = window.pageYOffset || doc.scrollTop;
      barra.style.width = (total > 0 ? Math.min(100, (pos / total) * 100) : 100) + '%';
    }
    window.addEventListener('scroll', function () {
      if (!agendado) {
        agendado = true;
        if (window.requestAnimationFrame) { window.requestAnimationFrame(atualizar); }
        else { window.setTimeout(atualizar, 16); }
      }
    });
    atualizar();
  }

  /* ---------- Atalhos de teclado ---------- */
  function atalhos() {
    document.addEventListener('keydown', function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) { return; }
      var alvo = e.target || {};
      var tag = (alvo.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || alvo.isContentEditable) { return; }
      var tecla = e.key || e.keyCode;
      var rel = null;
      if (tecla === 'ArrowLeft' || tecla === 'Left' || tecla === 37) { rel = 'prev'; }
      if (tecla === 'ArrowRight' || tecla === 'Right' || tecla === 39) { rel = 'next'; }
      if (!rel) { return; }
      var link = document.querySelector('link[rel="' + rel + '"]');
      if (link) { window.location.href = link.href; }
    });
  }

  /* ---------- Imagem ampliada ----------
     Links com a classe "isbn-link" ou "ampliar" abrem a imagem por cima da página,
     com botão "Fechar". Sem JavaScript, o link abre a imagem normalmente. */
  function ampliarImagens() {
    var links = document.querySelectorAll('a.isbn-link, a.ampliar');
    if (!links.length) { return; }
    var caixa = null, foto = null, fechar = null, origem = null;

    function montar() {
      caixa = document.createElement('div');
      caixa.className = 'ampliada';
      caixa.setAttribute('role', 'dialog');
      caixa.setAttribute('aria-modal', 'true');
      caixa.setAttribute('aria-label', 'Imagem ampliada');
      caixa.hidden = true;
      fechar = document.createElement('button');
      fechar.type = 'button';
      fechar.className = 'ampliada-fechar';
      fechar.innerHTML = '<span aria-hidden="true">&#x2715;</span> Fechar';
      foto = document.createElement('img');
      foto.alt = '';
      var dica = document.createElement('p');
      dica.className = 'ampliada-dica';
      dica.appendChild(document.createTextNode('Toque fora da imagem ou pressione Esc para fechar.'));
      caixa.appendChild(fechar);
      caixa.appendChild(foto);
      caixa.appendChild(dica);
      document.body.appendChild(caixa);
      fechar.addEventListener('click', esconder);
      caixa.addEventListener('click', function (e) {
        if (e.target === caixa || e.target === dica) { esconder(); }
      });
      document.addEventListener('keydown', function (e) {
        if (caixa.hidden) { return; }
        var t = e.key || e.keyCode;
        if (t === 'Escape' || t === 'Esc' || t === 27) { e.preventDefault(); esconder(); }
        if (t === 'Tab' || t === 9) { e.preventDefault(); fechar.focus(); } /* o foco fica no botão */
      });
    }

    function mostrar(link) {
      if (!caixa) { montar(); }
      origem = link;
      var img = link.querySelector('img');
      foto.src = link.getAttribute('href');
      foto.alt = img ? img.alt.replace(/\s*Abre a imagem em tamanho maior\.?/, '') : '';
      caixa.hidden = false;
      document.body.className += ' sem-rolagem';
      fechar.focus();
    }

    function esconder() {
      caixa.hidden = true;
      document.body.className = document.body.className.replace(/\s*sem-rolagem/g, '');
      if (origem) { origem.focus(); }
    }

    for (var i = 0; i < links.length; i++) {
      links[i].setAttribute('aria-haspopup', 'dialog');
      links[i].addEventListener('click', function (e) {
        e.preventDefault();
        mostrar(this);
      });
    }
  }

  /* ---------- Início ---------- */
  function iniciar() {
    ampliarImagens();
    var lugar = $('ferramentas');
    if (lugar && $('texto')) {
      montarFerramentas(lugar);
      acompanharLeitura();
      atalhos();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', iniciar);
  } else {
    iniciar();
  }
})(window, document);
