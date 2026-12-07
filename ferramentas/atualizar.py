#!/usr/bin/env python3
"""
ELECBRA — atualiza a navegação entre capítulos.

Uso (na pasta do projeto):
    python3 ferramentas/atualizar.py

O que faz, para cada livro (pasta com index.html):
  1. Lê a ordem dos capítulos no sumário do index.html
     (os links entre <!-- sumario --> e <!-- /sumario -->).
  2. Em cada capítulo, reescreve:
       - o <title> (título do capítulo + nome do livro);
       - os links "anterior" e "próximo" (no <head> e no fim da página).
  3. Avisa sobre capítulos que existem na pasta mas não estão no sumário.
  4. Cria o arquivo imagens-embutidas.js com uma cópia das imagens dos capítulos.
     Ele só é baixado quando o leitor gera um PDF ou uma apresentação, e permite
     incluir as imagens mesmo com o site aberto direto do computador (file://).
  5. Prepara o site para buscadores e agentes de IA (veja ferramentas/agentes.py):
     link canônico, versão Markdown de cada página, sitemap.xml e llms.txt.

Só usa a biblioteca padrão do Python 3. Não altera o texto dos capítulos.
"""
import base64
import html
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IGNORAR = {'assets', 'ferramentas', 'modelo', '.git'}


def sem_tags(trecho):
    texto = re.sub(r'<[^>]+>', ' ', trecho)
    return re.sub(r'\s+', ' ', html.unescape(texto)).strip()


def bloco(conteudo, nome):
    m = re.search(r'<!-- %s -->(.*?)<!-- /%s -->' % (nome, nome), conteudo, re.S)
    return m.group(1) if m else None


def trocar_bloco(conteudo, nome, novo):
    padrao = re.compile(r'(<!-- %s -->)(.*?)(<!-- /%s -->)' % (nome, nome), re.S)
    return padrao.sub(lambda m: m.group(1) + novo + m.group(3), conteudo, count=1)


def titulo_do_capitulo(conteudo):
    m = re.search(r'<article[^>]*id="texto"[^>]*>.*?<h1[^>]*>(.*?)</h1>', conteudo, re.S)
    return sem_tags(m.group(1)) if m else None


def link_pagina(classe, href, rotulo, titulo, rel):
    return ('\n    <a class="%s" href="%s" rel="%s"><small>%s</small>%s</a>'
            % (classe, href, rel, rotulo, html.escape(titulo, quote=False)))


def processar_livro(pasta):
    indice = os.path.join(pasta, 'index.html')
    conteudo = open(indice, encoding='utf-8').read()
    trecho = bloco(conteudo, 'sumario')
    if trecho is None:
        return []
    m = re.search(r'<h1[^>]*>(.*?)</h1>', conteudo, re.S)
    livro = sem_tags(m.group(1)) if m else os.path.basename(pasta)

    ordem = []
    for href in re.findall(r'href="([^"#?]+\.html)"', trecho):
        if '/' not in href and href != 'index.html' and href not in ordem:
            if os.path.exists(os.path.join(pasta, href)):
                ordem.append(href)
            else:
                print('  ! %s: o sumário aponta para %s, que não existe' % (rel(pasta), href))

    titulos = {}
    for nome in ordem:
        texto = open(os.path.join(pasta, nome), encoding='utf-8').read()
        titulos[nome] = titulo_do_capitulo(texto) or nome

    avisos = []
    existentes = sorted(f for f in os.listdir(pasta)
                        if f.endswith('.html') and f != 'index.html')
    for nome in existentes:
        caminho = os.path.join(pasta, nome)
        texto = open(caminho, encoding='utf-8').read()
        if '<!-- paginacao -->' not in texto:
            continue
        titulo = titulos.get(nome) or titulo_do_capitulo(texto) or nome
        if nome in ordem:
            i = ordem.index(nome)
            ant = ordem[i - 1] if i > 0 else None
            prox = ordem[i + 1] if i + 1 < len(ordem) else None
        else:
            ant = prox = None
            avisos.append(nome)

        cabeca = '\n<link rel="prev" href="%s">\n<link rel="next" href="%s">\n' % (
            ant or 'index.html', prox or 'index.html')
        pag = '\n<nav class="paginacao" aria-label="Navegação entre capítulos">'
        if ant:
            pag += link_pagina('anterior', ant, 'Anterior', titulos[ant], 'prev')
        else:
            pag += link_pagina('anterior', 'index.html', 'Voltar', 'Sumário', 'prev')
        if prox:
            pag += link_pagina('proximo', prox, 'Próximo', titulos[prox], 'next')
        else:
            pag += link_pagina('proximo', 'index.html', 'Fim', 'Voltar ao sumário', 'next')
        pag += '\n</nav>\n'

        novo = trocar_bloco(texto, 'navegacao', cabeca)
        novo = trocar_bloco(novo, 'paginacao', pag)
        novo = re.sub(r'<title>.*?</title>',
                      lambda m: '<title>%s | %s | ELECBRA</title>' % (
                          html.escape(titulo, quote=False), html.escape(livro, quote=False)),
                      novo, count=1, flags=re.S)
        if novo != texto:
            open(caminho, 'w', encoding='utf-8').write(novo)
    return [(rel(pasta), ordem, avisos)]


TIPOS = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.svg': 'image/svg+xml'}


def embutir_imagens(pasta):
    """Grava <livro>/imagens-embutidas.js com as imagens usadas no texto dos capítulos."""
    imagens = {}
    for nome in sorted(os.listdir(pasta)):
        if not nome.endswith('.html') or nome == 'index.html':
            continue
        conteudo = open(os.path.join(pasta, nome), encoding='utf-8').read()
        m = re.search(r'<article id="texto">(.*?)</article>', conteudo, re.S)
        conteudo = m.group(1) if m else ''
        for src in re.findall(r'<img[^>]+src="([^"]+)"', conteudo):
            if src in imagens or re.match(r'^(https?:|data:)', src):
                continue
            arquivo = os.path.normpath(os.path.join(pasta, src))
            tipo = TIPOS.get(os.path.splitext(arquivo)[1].lower())
            if tipo and os.path.isfile(arquivo):
                dados = base64.b64encode(open(arquivo, 'rb').read()).decode('ascii')
                imagens[src] = 'data:%s;base64,%s' % (tipo, dados)
    destino = os.path.join(pasta, 'imagens-embutidas.js')
    if not imagens:
        if os.path.exists(destino):
            os.remove(destino)
        return 0
    js = ('/* Gerado por ferramentas/atualizar.py. Não edite: rode o script de novo. */\n'
          'window.ELECBRA_IMAGENS = %s;\n' % json.dumps(imagens, indent=0))
    if not os.path.exists(destino) or open(destino, encoding='utf-8').read() != js:
        open(destino, 'w', encoding='utf-8').write(js)
    return len(imagens)


def rel(caminho):
    return os.path.relpath(caminho, RAIZ)


def main():
    resultados = []
    for atual, pastas, arquivos in os.walk(RAIZ):
        pastas[:] = sorted(p for p in pastas if p not in IGNORAR and not p.startswith('.'))
        if atual != RAIZ and 'index.html' in arquivos:
            resultados += processar_livro(atual)
            embutir_imagens(atual)
    for pasta, ordem, avisos in resultados:
        print('%-45s %3d capítulo(s) no sumário' % (pasta, len(ordem)))
        for nome in avisos:
            print('    - %s não está no sumário (fica só com o link para o sumário)' % nome)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import agentes
    print('%d páginas com versão Markdown; sitemap.xml e llms.txt atualizados.' % agentes.gerar(RAIZ))
    print('Pronto.')


if __name__ == '__main__':
    sys.exit(main())
