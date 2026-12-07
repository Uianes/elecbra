"""
ELECBRA — arquivos para buscadores e agentes de IA.

Chamado pelo atualizar.py. Para cada página .html do site:
  - garante o <link rel="canonical"> e o <link rel="alternate"> para a versão Markdown;
  - grava a versão Markdown (mesmo nome, com .md), servida a quem pede Accept: text/markdown;
e, na raiz do site, gera o sitemap.xml e o llms.txt.

Só usa a biblioteca padrão do Python 3.
"""
import datetime
import html
import json
import os
import re
from html.parser import HTMLParser

DOMINIO = 'https://elecbra.site'
FORA = {'assets', 'ferramentas', 'modelo', '.git', '.well-known'}


# ---------------------------------------------------------------- páginas

def paginas(raiz):
    lista = []
    for atual, pastas, arquivos in os.walk(raiz):
        pastas[:] = sorted(p for p in pastas if p not in FORA and not p.startswith('.'))
        for nome in sorted(arquivos):
            if nome.endswith('.html'):
                lista.append(os.path.relpath(os.path.join(atual, nome), raiz).replace(os.sep, '/'))
    return lista


def endereco(rel):
    """index.html vira a pasta (/, /livro/); as demais páginas mantêm o nome."""
    if rel == 'index.html':
        return DOMINIO + '/'
    if rel.endswith('/index.html'):
        return DOMINIO + '/' + rel[:-len('index.html')]
    return DOMINIO + '/' + rel


def campo(conteudo, padrao):
    m = re.search(padrao, conteudo, re.S)
    return html.unescape(m.group(1)).strip() if m else ''


# ---------------------------------------------------------------- dados estruturados (JSON-LD)

EMAIL = 'elecbrasite@gmail.com'
AUTOR = {
    '@type': 'Person', '@id': DOMINIO + '/sobre.html#autor',
    'name': 'Uianes Luiz Rockenbach Biondo', 'jobTitle': 'Professor de Computação',
    'url': DOMINIO + '/sobre.html',
    'alumniOf': ['Instituto Federal Farroupilha', 'Universidade Federal de Santa Maria'],
    'sameAs': ['https://github.com/Uianes'],
}
ORGANIZACAO = {
    '@type': 'Organization', '@id': DOMINIO + '/#organizacao',
    'name': 'ELECBRA', 'alternateName': 'Electronic Brain', 'url': DOMINIO + '/',
    'logo': DOMINIO + '/assets/images/logo-elecbra.png', 'email': EMAIL,
    'description': 'Portal de livros abertos e gratuitos para aprender e ensinar Computação.',
    'founder': {'@id': AUTOR['@id']},
    'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': EMAIL,
                     'availableLanguage': 'pt-BR'},
    'sameAs': ['https://github.com/Uianes/elecbra'],
}
SITE = {'@type': 'WebSite', '@id': DOMINIO + '/#site', 'name': 'ELECBRA', 'url': DOMINIO + '/',
        'inLanguage': 'pt-BR', 'publisher': {'@id': ORGANIZACAO['@id']}}


def dados_livro(pasta, raiz):
    indice = open(os.path.join(raiz, pasta, 'index.html'), encoding='utf-8').read()
    nome = re.sub(r'<[^>]+>', '', campo(indice, r'<h1>(.*?)</h1>'))
    livro = {'@type': 'Book', '@id': DOMINIO + '/' + pasta + '/#livro', 'name': nome,
             'url': DOMINIO + '/' + pasta + '/', 'inLanguage': 'pt-BR', 'bookFormat': 'https://schema.org/EBook',
             'isAccessibleForFree': True, 'author': {'@id': AUTOR['@id']}, 'publisher': {'@id': ORGANIZACAO['@id']},
             'description': campo(indice, r'<meta name="description" content="(.*?)">')}
    isbn = re.search(r'ISBN (978[-\d]+)', indice)
    if isbn:
        livro['isbn'] = isbn.group(1)
    capa = re.search(r'<img class="capa" src="\.\./([^"]+)"', indice)
    if capa:
        livro['image'] = DOMINIO + '/' + capa.group(1)
    return livro


def json_ld(conteudo, rel, raiz):
    titulo = campo(conteudo, r'<title>(.*?)</title>')
    descricao = campo(conteudo, r'<meta name="description" content="(.*?)">')
    pagina = {'@type': 'WebPage', '@id': endereco(rel) + '#pagina', 'url': endereco(rel), 'name': titulo,
              'description': descricao, 'inLanguage': 'pt-BR', 'isPartOf': {'@id': SITE['@id']}}
    grafo = [pagina]
    if rel == 'index.html':
        itens = []
        for i, href in enumerate(re.findall(r'<li class="livro"><a href="([^"]+)/index.html"', conteudo)):
            itens.append({'@type': 'ListItem', 'position': i + 1, 'item': dados_livro(href, raiz)})
        pagina['about'] = {'@id': ORGANIZACAO['@id']}
        grafo = [ORGANIZACAO, SITE, AUTOR, pagina,
                 {'@type': 'ItemList', 'name': 'Livros do ELECBRA', 'itemListElement': itens}]
    elif rel == 'sobre.html':
        pagina['@type'] = ['WebPage', 'AboutPage', 'ContactPage']
        grafo = [pagina, ORGANIZACAO, AUTOR]
    elif '/' in rel:
        pasta = os.path.dirname(rel)
        if os.path.exists(os.path.join(raiz, pasta, 'index.html')):
            livro = dados_livro(pasta, raiz)
            if rel.endswith('/index.html'):
                pagina['mainEntity'] = {'@id': livro['@id']}
                grafo = [pagina, livro]
            else:
                h1 = re.sub(r'<[^>]+>', '', campo(conteudo, r'<h1>(.*?)</h1>'))
                pagina['mainEntity'] = {'@type': 'Chapter', 'name': h1, 'url': endereco(rel),
                                        'isPartOf': {'@id': livro['@id'], '@type': 'Book', 'name': livro['name']},
                                        'author': {'@type': 'Person', 'name': AUTOR['name']}}
    dados = {'@context': 'https://schema.org', '@graph': grafo}
    return '<script type="application/ld+json">\n%s\n</script>' % json.dumps(dados, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


# ---------------------------------------------------------------- cabeçalho

def ajustar_head(conteudo, rel, raiz):
    nome_md = os.path.basename(rel)[:-5] + '.md'
    bloco = ('<!-- agentes -->\n<link rel="canonical" href="%s">\n'
             '<link rel="alternate" type="text/markdown" href="%s">\n%s\n<!-- /agentes -->'
             % (endereco(rel), nome_md, json_ld(conteudo, rel, raiz)))
    if '<!-- agentes -->' in conteudo:
        return re.sub(r'<!-- agentes -->.*?<!-- /agentes -->', lambda m: bloco, conteudo, count=1, flags=re.S)
    conteudo = re.sub(r'\n<link rel="canonical"[^>]*>', '', conteudo)
    return conteudo.replace('<link rel="icon"', bloco + '\n<link rel="icon"', 1)


# ---------------------------------------------------------------- HTML -> Markdown

class Markdown(HTMLParser):
    BLOCOS = {'p', 'div', 'section', 'figure', 'figcaption', 'ul', 'ol', 'dl', 'table', 'pre',
              'h1', 'h2', 'h3', 'h4', 'blockquote', 'nav', 'header', 'article', 'main'}
    IGNORAR = {'script', 'style', 'svg', 'button', 'noscript'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.saida = []
        self.linha = ''
        self.ignorando = None
        self.listas = []
        self.pre = False
        self.link = None
        self.tabela = None
        self.celula = None
        self.spans = []

    # utilidades
    def escrever(self, t):
        if self.celula is not None:
            self.celula.append(t)
        else:
            self.linha += t

    def quebrar(self, vazia=True):
        if self.linha.strip():
            self.saida.append(re.sub(r'(?<=\S) {2,}(?=\S)', ' ', self.linha.rstrip()))
        self.linha = ''
        if vazia and self.saida and self.saida[-1] != '':
            self.saida.append('')

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.ignorando:
            if tag == self.ignorando[0]:
                self.ignorando[1] += 1
            return
        if tag in self.IGNORAR or a.get('aria-hidden') == 'true':
            if tag not in ('img', 'br', 'input'):
                self.ignorando = [tag, 1]
            return
        if tag == 'span':
            cls = a.get('class') or ''
            self.spans.append(cls)
            if cls == 'livro-desc':
                self.escrever(' — ')
            elif cls == 'livro-estado':
                self.escrever(' (')
            elif cls == 'fn-ex':
                self.escrever(' Exemplo: ')
            elif cls in ('rot', 'rot-saida', 'alerta'):
                self.escrever('**')
            return
        if tag in ('h1', 'h2', 'h3', 'h4'):
            self.quebrar()
            self.escrever('#' * int(tag[1]) + ' ')
        elif tag == 'p' or tag == 'figcaption':
            self.quebrar()
        elif tag in ('ul', 'ol'):
            self.quebrar(vazia=not self.listas)
            self.listas.append([tag, 0])
        elif tag == 'li':
            self.quebrar(vazia=False)
            nivel = len(self.listas) - 1
            if self.listas and self.listas[-1][0] == 'ol':
                self.listas[-1][1] += 1
                self.escrever('   ' * nivel + '%d. ' % self.listas[-1][1])
            else:
                self.escrever('  ' * max(nivel, 0) + '- ')
        elif tag == 'dt':
            self.quebrar()
            self.escrever('**')
        elif tag == 'dd':
            self.quebrar(vazia=False)
            self.escrever(': ')
        elif tag == 'pre':
            self.quebrar()
            self.saida.append('```')
            self.pre = True
        elif tag == 'code' and not self.pre:
            self.escrever('`')
        elif tag in ('strong', 'b'):
            self.escrever('**')
        elif tag in ('em', 'i'):
            self.escrever('*')
        elif tag == 'br':
            if self.pre:
                self.escrever('\n')
            else:
                self.escrever('  \n')
        elif tag == 'a':
            self.link = a.get('href', '')
            self.escrever('[')
        elif tag == 'img':
            alt = (a.get('alt') or '').strip()
            if alt:
                self.escrever('![%s](%s)' % (alt, a.get('src', '')))
        elif tag == 'table':
            self.quebrar()
            self.tabela = {'linhas': [], 'legenda': ''}
        elif tag == 'caption':
            self.celula = []
        elif tag == 'tr' and self.tabela is not None:
            self.tabela['linhas'].append([])
        elif tag in ('td', 'th') and self.tabela is not None:
            self.celula = []
        elif tag in self.BLOCOS:
            self.quebrar()

    def handle_endtag(self, tag):
        if self.ignorando:
            if tag == self.ignorando[0]:
                self.ignorando[1] -= 1
                if not self.ignorando[1]:
                    self.ignorando = None
            return
        if tag == 'span':
            cls = self.spans.pop() if self.spans else ''
            if cls == 'livro-estado':
                self.escrever(')')
            elif cls in ('rot', 'rot-saida', 'alerta'):
                self.escrever(':** ')
            return
        if tag in ('h1', 'h2', 'h3', 'h4', 'p', 'figcaption', 'dd', 'blockquote'):
            self.quebrar()
        elif tag == 'dt':
            self.escrever('**')
            self.quebrar(vazia=False)
        elif tag == 'li':
            self.quebrar(vazia=False)
        elif tag in ('ul', 'ol'):
            if self.listas:
                self.listas.pop()
            self.quebrar(vazia=not self.listas)
        elif tag == 'pre':
            self.saida.append(self.linha.rstrip('\n'))
            self.saida.append('```')
            self.saida.append('')
            self.linha = ''
            self.pre = False
        elif tag == 'code' and not self.pre:
            self.escrever('`')
        elif tag in ('strong', 'b'):
            self.escrever('**')
        elif tag in ('em', 'i'):
            self.escrever('*')
        elif tag == 'a':
            href = self.link or ''
            if href.endswith('.html'):
                href = href[:-5] + '.md'
            self.escrever('](%s)' % href)
            self.link = None
        elif tag == 'caption' and self.tabela is not None:
            self.tabela['legenda'] = ''.join(self.celula).strip()
            self.celula = None
        elif tag in ('td', 'th') and self.tabela is not None and self.celula is not None:
            t = re.sub(r'\s+', ' ', ''.join(self.celula)).strip().replace('|', '\\|')
            if self.tabela['linhas']:
                self.tabela['linhas'][-1].append(t)
            self.celula = None
        elif tag == 'table' and self.tabela is not None:
            linhas = [l for l in self.tabela['linhas'] if l]
            if self.tabela['legenda']:
                self.saida.append('**%s**' % self.tabela['legenda'])
                self.saida.append('')
            if linhas:
                n = max(len(l) for l in linhas)
                linhas = [l + [''] * (n - len(l)) for l in linhas]
                self.saida.append('| ' + ' | '.join(linhas[0]) + ' |')
                self.saida.append('|' + '---|' * n)
                for l in linhas[1:]:
                    self.saida.append('| ' + ' | '.join(l) + ' |')
                self.saida.append('')
            self.tabela = None
        elif tag in self.BLOCOS:
            self.quebrar()

    def handle_data(self, data):
        if self.ignorando:
            return
        if self.pre:
            self.escrever(data)
        else:
            self.escrever(re.sub(r'\s+', ' ', data) if self.linha or self.celula is not None else re.sub(r'\s+', ' ', data).lstrip())

    def resultado(self):
        self.quebrar()
        texto = '\n'.join(self.saida)
        return re.sub(r'\n{3,}', '\n\n', texto).strip() + '\n'


def para_markdown(conteudo, rel):
    titulo = campo(conteudo, r'<title>(.*?)</title>')
    descricao = campo(conteudo, r'<meta name="description" content="(.*?)">')
    m = re.search(r'<article id="texto">(.*?)</article>', conteudo, re.S) or \
        re.search(r'<main[^>]*>(.*?)</main>', conteudo, re.S)
    miolo = m.group(1) if m else ''
    miolo = re.sub(r'<!--.*?-->', '', miolo, flags=re.S)
    conv = Markdown()
    conv.feed(miolo)
    corpo = conv.resultado()
    cabeca = '---\ntitle: "%s"\nurl: %s\n' % (titulo.replace('"', "'"), endereco(rel))
    if descricao:
        cabeca += 'description: "%s"\n' % descricao.replace('"', "'")
    cabeca += 'author: Uianes Luiz Rockenbach Biondo\nsite: ELECBRA\n---\n\n'
    return cabeca + corpo


# ---------------------------------------------------------------- sitemap e llms.txt

def data_arquivo(caminho):
    return datetime.date.fromtimestamp(os.path.getmtime(caminho)).isoformat()


def gravar_se_mudou(caminho, texto):
    if os.path.exists(caminho) and open(caminho, encoding='utf-8').read() == texto:
        return
    open(caminho, 'w', encoding='utf-8').write(texto)


def sitemap(raiz, lista):
    itens = []
    for rel in lista:
        prioridade = '1.0' if rel == 'index.html' else ('0.8' if rel.endswith('index.html') else '0.6')
        itens.append('  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>'
                     % (html.escape(endereco(rel)), data_arquivo(os.path.join(raiz, rel)), prioridade))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join(itens))


def llms(raiz):
    inicio = open(os.path.join(raiz, 'index.html'), encoding='utf-8').read()
    linhas = ['# ELECBRA', '',
              '> ELECBRA (Electronic Brain) publica livros abertos e gratuitos, em português do Brasil, '
              'para aprender e ensinar Computação. Autor: Uianes Luiz Rockenbach Biondo, professor de Computação. '
              'Cada página tem uma versão em Markdown (troque .html por .md, ou envie Accept: text/markdown).', '']
    for estado, secao in (('publicados', 'Livros publicados'), ('andamento', 'Livros em escrita')):
        m = re.search(r'aria-labelledby="%s".*?</ul>' % estado, inicio, re.S)
        if not m:
            continue
        linhas += ['## ' + secao, '']
        for li in re.findall(r'<li class="livro">(.*?)</li>', m.group(0), re.S):
            href = campo(li, r'<a href="([^"]+)"')
            nome = campo(li, r'<span class="livro-titulo">(.*?)</span>')
            desc = campo(li, r'<span class="livro-desc">(.*?)</span>')
            if not href:
                continue
            pasta = os.path.dirname(href)
            linhas.append('- [%s](%s/%s/index.md): %s' % (nome, DOMINIO, pasta, desc))
            indice = open(os.path.join(raiz, href), encoding='utf-8').read()
            sumario = re.search(r'<!-- sumario -->(.*?)<!-- /sumario -->', indice, re.S)
            for cap_href, cap in re.findall(r'<a href="([^"#]+\.html)"[^>]*>(.*?)</a>', sumario.group(1) if sumario else '', re.S):
                cap_nome = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', cap))).strip()
                cap_nome = re.sub(r'^(\d+) ', r'\1. ', cap_nome)
                linhas.append('  - [%s](%s/%s/%s)' % (cap_nome, DOMINIO, pasta, cap_href[:-5] + '.md'))
        linhas.append('')
    linhas += ['## Sobre', '',
               '- [Sobre o ELECBRA e contato](%s/sobre.md)' % DOMINIO,
               '- [Termos de uso, direitos autorais e privacidade](%s/termos.md)' % DOMINIO,
               '- [Mapa do site](%s/sitemap.xml)' % DOMINIO, '']
    return '\n'.join(linhas)


def gerar(raiz):
    lista = paginas(raiz)
    for rel in lista:
        caminho = os.path.join(raiz, rel)
        conteudo = open(caminho, encoding='utf-8').read()
        novo = ajustar_head(conteudo, rel, raiz)
        if novo != conteudo:
            open(caminho, 'w', encoding='utf-8').write(novo)
        gravar_se_mudou(caminho[:-5] + '.md', para_markdown(novo, rel))
    gravar_se_mudou(os.path.join(raiz, 'sitemap.xml'), sitemap(raiz, lista))
    gravar_se_mudou(os.path.join(raiz, 'llms.txt'), llms(raiz))
    return len(lista)
