# Montador do livro "MySQL por Uianes"

Os capítulos 1 a 50 de `mysql-por-uianes/` são gerados a partir dos arquivos em `fontes/`.
Para corrigir um capítulo, edite a fonte e rode o montador; depois rode `python3 ferramentas/atualizar.py`.

Cada exemplo de código é executado de verdade, em uma base limpa por capítulo. As tabelas de
resultado do livro são as que o servidor devolveu. Se um exemplo der erro inesperado, o montador avisa.

Requisitos: Python 3, `pip install pymysql` e um servidor MySQL ou MariaDB (o do XAMPP serve).
Ajuste a conexão no início de `montador.py`. **O montador apaga todas as bases de dados do servidor
(exceto as do sistema) antes de cada capítulo: use um servidor só para isso.**

## Marcações das fontes

- `# 12. Título` começa um capítulo.
- `## Subtítulo`, `- item de lista`, `**negrito**`, `` `código` `` e `[texto](https://link)`.
- `!Cuidado!  texto` ou `!Atenção!  texto`: aviso destacado.
- Blocos de código com três crases e `sql`, seguidos de um modo:
  - sem modo: executa e só mostra o código;
  - `resultado`: executa e mostra a tabela de resultado;
  - `erro`: o comando precisa falhar; mostra a mensagem do servidor;
  - `erro_mysql`: falha no MySQL 8, mas funciona no MariaDB;
  - `sintaxe`: modelo de comando, não é executado.
- `::: preparo alunos loja` … `:::` executa preparos nomeados de `fontes/preparos.sql`
  (ou o SQL escrito dentro do bloco), sem mostrar nada.
- `::: tabela Nome` … `:::` mostra o conteúdo atual da tabela.
- `::: funcoes` … `:::` lista de funções no formato `NOME | descrição | exemplo`
  (`~` antes do exemplo: muda a cada execução; `@`: depende do servidor).
- `::: html` … `:::` HTML colado sem alteração (imagens, diagramas).
