"""Monta os capítulos 1 a 50 do livro MySQL por Uianes a partir das fontes em fontes/*.txt.

Cada exemplo SQL marcado como executável roda no MySQL 8 e no MariaDB.
As tabelas de resultado exibidas vêm da execução no MySQL 8.
"""
import re, os, sys, html, glob, json
AQUI = os.path.dirname(os.path.abspath(__file__))
import pymysql

# Ajuste a conexão conforme o seu computador. No XAMPP, use apenas o MariaDB:
# 'mariadb': dict(host='127.0.0.1', port=3306, colacao='utf8mb4_general_ci')
SERVIDORES = {
    'mysql': dict(unix_socket='/tmp/my/s.sock', colacao='utf8mb4_0900_ai_ci'),
    'mariadb': dict(unix_socket='/tmp/mdb.sock', colacao='utf8mb4_general_ci'),
}
SAIDA = os.path.join(AQUI, '..', '..', 'mysql-por-uianes')
DATA = '06 dez. 2026'

PALAVRAS = sorted(set('''SELECT FROM WHERE INSERT INTO VALUES UPDATE SET DELETE CREATE TABLE DATABASE DATABASES DROP ALTER ADD
COLUMN MODIFY PRIMARY KEY FOREIGN REFERENCES CONSTRAINT UNIQUE CHECK DEFAULT NOT NULL AUTO_INCREMENT INDEX VIEW REPLACE OR AND
ORDER BY GROUP HAVING LIMIT ASC DESC DISTINCT AS ON INNER LEFT RIGHT CROSS JOIN UNION ALL ANY SOME EXISTS IN BETWEEN LIKE IS
CASE WHEN THEN ELSE END SHOW TABLES USE TRUNCATE COUNT AVG SUM MIN MAX CONCAT_WS IFNULL COALESCE CURRENT_DATE INT VARCHAR
DATE DATETIME DECIMAL FLOAT CHAR TEXT CONSTRAINT CURRENT_TIMESTAMP'''.split()), key=len, reverse=True)
RE_PAL = re.compile(r"\b(%s)\b" % '|'.join(PALAVRAS))

PREPAROS = {}
ERROS = []
DIFERENCAS = []


def ler_preparos():
    txt = open(os.path.join(AQUI, 'fontes', 'preparos.sql'), encoding='utf-8').read()
    for bloco in re.split(r'^-- @', txt, flags=re.M)[1:]:
        nome, corpo = bloco.split('\n', 1)
        PREPAROS[nome.strip()] = corpo


def comandos(sql):
    """Divide um bloco em comandos, respeitando aspas."""
    out, atual, aspas = [], '', None
    for ch in sql:
        atual += ch
        if aspas:
            if ch == aspas:
                aspas = None
        elif ch in '\'"`':
            aspas = ch
        elif ch == ';':
            out.append(atual.strip())
            atual = ''
    if atual.strip():
        out.append(atual.strip())
    return [c for c in out if c.strip(' ;\n') and not all(
        l.strip().startswith(('--', '#')) or not l.strip() for l in c.split('\n'))]


class Sessao:
    def __init__(self, nome):
        cfg = SERVIDORES[nome]
        self.nome = nome
        self.col = cfg['colacao']
        con = {k: v for k, v in cfg.items() if k != 'colacao'}
        self.con = pymysql.connect(user='root', charset='utf8mb4', autocommit=True, **con)

    def novo(self):
        c = self.con.cursor()
        c.execute('SHOW DATABASES')
        for (d,) in c.fetchall():
            if d not in ('mysql', 'information_schema', 'performance_schema', 'sys'):
                c.execute('DROP DATABASE `%s`' % d)
        c.execute('CREATE DATABASE livro CHARACTER SET utf8mb4 COLLATE %s' % self.col)
        c.execute('USE livro')

    def rodar(self, sql):
        """Executa e devolve (colunas, linhas) do último comando com resultado, ou erro."""
        c = self.con.cursor()
        res = None
        for cmd in comandos(sql):
            c.execute(cmd)
            if c.description:
                res = ([d[0] for d in c.description], c.fetchall())
        return res


def destacar(codigo):
    partes = re.split(r"('[^']*'|\"[^\"]*\"|`[^`]*`|--[^\n]*|#[^\n]*|/\*.*?\*/)", codigo, flags=re.S)
    out = ''
    for i, p in enumerate(partes):
        if i % 2:
            cls = 'c' if p.startswith(('--', '/*', '#')) else 's'
            out += '<span class="%s">%s</span>' % (cls, html.escape(p, quote=False))
        else:
            out += RE_PAL.sub(r'<span class="k">\1</span>', html.escape(p, quote=False))
    return out


def valor(v):
    if v is None:
        return '<i>NULL</i>'
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else repr(v)
    if hasattr(v, 'isoformat'):
        return v.isoformat(sep=' ') if hasattr(v, 'hour') else v.isoformat()
    return html.escape(str(v), quote=False)


def tabela(cols, linhas, legenda=None):
    cap = '<caption>%s</caption>' % html.escape(legenda) if legenda else ''
    cab = ''.join('<th scope="col">%s</th>' % html.escape(c) for c in cols)
    corpo = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % valor(v) for v in l) for l in linhas)
    if not linhas:
        corpo = '<tr><td colspan="%d" class="vazio">(nenhum registro)</td></tr>' % len(cols)
    return '<div class="tabela-sql"><table>%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cap, cab, corpo)


def tabela_funcoes(num, corpo, sess):
    linhas = []
    for l in corpo.strip().split('\n'):
        nome, desc, ex = [x.strip() for x in l.split('|')]
        varia = ex[:1] if ex[:1] in '~@' and ex else ''
        ex = ex.lstrip('~@').strip()
        res = ''
        if ex:
            rs = {}
            for n, s in sess.items():
                try:
                    r = s.rodar('SELECT ' + ex)
                    rs[n] = r[1][0][0]
                except pymysql.MySQLError as e:
                    rs[n] = 'ERRO %s' % (e.args,)
            if str(rs['mysql']).startswith('ERRO'):
                ERROS.append('cap %s função %s: %s' % (num, nome, rs['mysql']))
            if not varia and str(rs['mysql']) != str(rs['mariadb']):
                DIFERENCAS.append('cap %s função %s (%s): MySQL=%r MariaDB=%r' % (num, nome, ex, rs['mysql'], rs['mariadb']))
            res = {'~': '<i>muda a cada execução</i>', '@': '<i>depende do servidor e da conexão</i>'}.get(varia) or valor(rs['mysql'])
            exh = '<code>%s</code>' % html.escape(ex, quote=False)
        else:
            exh = ''
        ex_html = '<span class="fn-ex">%s <span class="fn-seta" aria-hidden="true">→</span><span class="sr"> resulta em </span> <span class="fn-res">%s</span></span>' % (exh, res) if ex else ''
        linhas.append('<dt><code>%s</code></dt><dd>%s%s</dd>' % (nome, inline(desc), ex_html))
    return '<dl class="funcoes">%s</dl>' % ''.join(linhas)


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', t)
    return t


def montar_capitulo(num, fonte, sess):
    linhas = fonte.split('\n')
    titulo = linhas[0].lstrip('# ').strip()
    for s in sess.values():
        s.novo()
    out = []
    par = []
    lista = []

    def fechar_par():
        if par:
            texto = ' '.join(par)
            m = re.match(r'^!([^!]+)!\s*(.*)$', texto)
            if m:
                out.append('<p><span class="alerta">%s</span> %s</p>' % (inline(m.group(1)), inline(m.group(2))))
            else:
                out.append('<p>%s</p>' % inline(texto))
            par.clear()
        if lista:
            out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(x) for x in lista))
            lista.clear()

    i = 1
    while i < len(linhas):
        l = linhas[i]
        if l.startswith('```sql'):
            fechar_par()
            modos = l[6:].split()
            j = i + 1
            while not linhas[j].startswith('```'):
                j += 1
            codigo = '\n'.join(linhas[i + 1:j])
            out.append('<div class="code"><pre><code>%s</code></pre></div>' % destacar(codigo))
            if 'sintaxe' not in modos:
                resultados = {}
                for nome, s in sess.items():
                    if 'desfazer' in modos:
                        s.con.cursor().execute('START TRANSACTION')
                    try:
                        r = s.rodar(codigo)
                        resultados[nome] = ('ok', r)
                    except pymysql.MySQLError as e:
                        resultados[nome] = ('erro', e.args)
                    if 'desfazer' in modos:
                        s.con.cursor().execute('ROLLBACK')
                for nome, (st, r) in resultados.items():
                    esp = 'erro' if 'erro' in modos or ('erro_mysql' in modos and nome == 'mysql') else 'ok'
                    if st != esp:
                        ERROS.append('cap %s [%s] esperado %s, veio %s: %s\n%s' % (num, nome, esp, st, r, codigo))
                st, r = resultados.get('mysql') or next(iter(resultados.values()))
                if ('erro' in modos or 'erro_mysql' in modos) and st == 'erro':
                    out.append('<p class="saida-erro" role="note"><span class="rot-saida">Mensagem do MySQL</span> <code>ERROR %s: %s</code></p>' % (r[0], html.escape(r[1], quote=False)))
                if 'resultado' in modos and st == 'ok':
                    if r is None:
                        ERROS.append('cap %s: sem resultado: %s' % (num, codigo))
                    else:
                        out.append('<p class="rot-resultado">Resultado:</p>' + tabela(*r))
                # compara MySQL x MariaDB
                rm, rb = resultados.get('mysql'), resultados.get('mariadb')
                if rm and rb and rm[0] == rb[0] == 'ok' and rm[1] and rb[1]:
                    a = [tuple(map(str, x)) for x in rm[1][1]]
                    b = [tuple(map(str, x)) for x in rb[1][1]]
                    if a != b and 'resultado' in modos:
                        DIFERENCAS.append('cap %s: %s\n  MySQL: %s\n  MariaDB: %s' % (num, codigo.strip(), a[:6], b[:6]))
            i = j + 1
            continue
        if l.startswith(':::'):
            fechar_par()
            arg = l[3:].strip().split(None, 1)
            tipo = arg[0]
            j = i + 1
            while not linhas[j].startswith(':::'):
                j += 1
            corpo = '\n'.join(linhas[i + 1:j])
            if tipo == 'preparo':
                sql = '\n'.join(PREPAROS[n] for n in arg[1].split()) if len(arg) > 1 else corpo
                for nome, s in sess.items():
                    try:
                        s.rodar(sql)
                    except pymysql.MySQLError as e:
                        ERROS.append('cap %s [%s] preparo: %s' % (num, nome, e.args))
            elif tipo == 'tabela':
                nome_t = arg[1].strip()
                r = next(iter(sess.values())).rodar(corpo.strip() or 'SELECT * FROM %s' % nome_t)
                out.append(tabela(r[0], r[1], 'Tabela %s' % nome_t))
            elif tipo == 'funcoes':
                out.append(tabela_funcoes(num, corpo, sess))
            elif tipo == 'html':
                out.append(corpo)
            i = j + 1
            continue
        if l.startswith('## '):
            fechar_par()
            out.append('<h2>%s</h2>' % inline(l[3:].strip()))
        elif l.startswith('- '):
            if par:
                fechar_par()
            lista.append(l[2:].strip())
        elif not l.strip():
            fechar_par()
        elif lista and l.startswith('  '):
            lista[-1] += ' ' + l.strip()
        else:
            if lista:
                fechar_par()
            par.append(l.strip())
        i += 1
    fechar_par()
    return titulo, '\n'.join(out)


MODELO = open(os.path.join(AQUI, '..', '..', 'modelo', 'capitulo.html'), encoding='utf-8').read()


def pagina(num, titulo, corpo):
    h = MODELO
    h = re.sub(r'<!--\n  MODELO DE CAPÍTULO.*?-->\n', '', h, flags=re.S)
    h = h.replace('<link rel="stylesheet" href="../assets/elecbra.css">', '<link rel="stylesheet" href="../assets/elecbra.css">\n<link rel="stylesheet" href="livro.css">')
    h = h.replace('<title>Título do capítulo</title>', '<title>%s</title>' % html.escape(titulo))
    h = h.replace('Uma frase sobre o livro ou o capítulo.', 'Uma introdução ao MySQL, uma das linguagens SQL mais conhecidas do mundo.')
    h = h.replace('<a href="index.html">Nome do livro</a>', '<a href="index.html">MySQL por Uianes</a>')
    a = h.index('<article id="texto">') + len('<article id="texto">')
    b = h.index('</article>')
    miolo = '''
  <h1>%d. %s</h1>
  <div id="autor">
    <small>Escrito por Uianes Luiz Rockenbach Biondo.<br>Revisado em %s.</small>
  </div>
%s
''' % (num, html.escape(titulo, quote=False), DATA, corpo)
    return h[:a] + miolo + h[b:]


def main(apenas=None):
    ler_preparos()
    sess = {n: Sessao(n) for n in SERVIDORES}
    fontes = {}
    for f in sorted(glob.glob(os.path.join(AQUI, 'fontes', 'cap*.txt'))):
        txt = open(f, encoding='utf-8').read()
        for bloco in re.split(r'^(?=# \d+\. )', txt, flags=re.M):
            if bloco.strip():
                n = int(re.match(r'# (\d+)\.', bloco).group(1))
                fontes[n] = re.sub(r'^# \d+\. ', '# ', bloco)
    titulos = {}
    for n in sorted(fontes):
        if apenas and n not in apenas:
            continue
        t, corpo = montar_capitulo(n, fontes[n], sess)
        titulos[n] = t
        open(os.path.join(SAIDA, '%d.html' % n), 'w', encoding='utf-8').write(pagina(n, t, corpo))
    print('capítulos:', len(titulos))
    print('ERROS (%d):' % len(ERROS))
    for e in ERROS:
        print(' -', e)
    print('DIFERENÇAS MySQL x MariaDB (%d):' % len(DIFERENCAS))
    for d in DIFERENCAS:
        print(' -', d)


if __name__ == '__main__':
    main([int(x) for x in sys.argv[1:]] or None)
