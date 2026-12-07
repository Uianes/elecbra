# Relatório de revisão — MySQL por Uianes (dezembro de 2026)

Base: PDF completo da 1ª edição (2023, 65 páginas). Todos os exemplos foram executados no
**MySQL 8.0.46** (modo estrito, configuração padrão) e no **MariaDB 10.11** (mesma família do
MariaDB 10.4 que acompanha o XAMPP 8.2). Nenhum exemplo dá erro inesperado nos dois servidores.

## Capítulos que faltavam no site
33 (JOINS), 35 (LEFT JOIN), 43 (ANY e ALL), 45 (CASE) e 46 (funções para nulos) foram criados a
partir do PDF. O capítulo 3 (que só tinha "Windows:") e o 7 (incompleto) foram completados.

## Correções de conteúdo
| Cap. | O que estava | Como ficou |
|---|---|---|
| 2 | XAMPP traz o MySQL; Workbench tratado como servidor | XAMPP traz o MariaDB desde 2015; Workbench é só um cliente |
| 3 | Incompleto | Passo a passo com as 3 capturas de tela e a aba SQL do phpMyAdmin |
| 4 | Silêncio sobre acentos em nomes | Aceitos, mas não recomendados |
| 5 | Diagrama com VARCHAR(100) e código com VARCHAR(50) | Os dois com VARCHAR(50) |
| 6 | DECIMAL "de 0 a 9.9"; FLOAT(p) como casas decimais; VARCHAR em caracteres | DECIMAL(tamanho, d) explicado; FLOAT/DOUBLE aproximados; limite em bytes (≈16.383 caracteres em utf8mb4); INT(4) é só largura de exibição (obsoleto) |
| 7 | "Toda tabela deve ter somente uma PK"; "chave primária" no lugar de "estrangeira"; valor em FLOAT(2); exemplos que falhavam em sequência | Uma PK por tabela, que pode ser composta; erro de digitação corrigido; DECIMAL(10,2); exemplos executáveis; como achar o nome automático da FK |
| 8 | Texto contraditório sobre inserir valor no AUTO_INCREMENT | Pode, mas não deve |
| 9 | "Gravar sem valor" sempre vira NULL | Usa o DEFAULT, senão NULL; exemplo real de MODIFY com aviso |
| 10 | UNIQUE composto descrito como "vários valores únicos"; "só dá para apagar UNIQUE com nome" | A combinação é que não se repete; UNIQUE sem nome usa o nome da coluna |
| 11 | — | Aviso: tabela referenciada por FK não pode ser apagada |
| 12 | Segundo CREATE com `PRIMARY KEY(id)` (coluna inexistente); aspas duplas | `cliente_id`; aspas simples como padrão; erros mostrados de verdade |
| 13 | — | TRUNCATE zera o AUTO_INCREMENT e falha em tabela referenciada por FK |
| 14 | Exemplo de MODIFY usava ADD | Exemplo correto de MODIFY |
| 15 | INDEX como restrição | Índice não é restrição (exceto UNIQUE INDEX) |
| 16 | Sem aviso de versão | CHECK só vale a partir do MySQL 8.0.16; DROP CONSTRAINT a partir do 8.0.19 |
| 17 | `DEFAULT CURRENT_DATE()` (falha); exemplos na tabela Cliente | `DEFAULT (CURRENT_DATE)`; exemplos na tabela Aluno |
| 18 | "CUIADO", "dois os registros", "registros da tela"; exemplo destrutivo sem WHERE | Corrigidos; exemplo sem WHERE dentro de transação com ROLLBACK |
| 19 | DELETE sem WHERE "equivale" ao TRUNCATE | Diferenças explicadas |
| 21 | "Bita-Bit"; operadores compostos (+=, ^-=, \|*=) que não existem no MySQL; definições de BETWEEN, IN, EXISTS, NOT | Corrigido; seção explica que não há operadores compostos; DIV incluído |
| 23 | Exemplo de NOT corrompido no PDF | `WHERE NOT cidade_aluno = 'Santo Augusto'`; seção sobre AND antes de OR |
| 24 | `ORDER BY a, b ASC` sugeria ASC para as duas | ASC/DESC vale só para a coluna anterior |
| 25 | "Nunca um registro ficará vazio" | Texto ajustado; aviso de que `= NULL` não funciona |
| 26 | LIMIT sem ORDER BY | Aviso sobre ordem não garantida; OFFSET |
| 27–28 | Coluna `preço_produto` com cedilha; "WHERE na última linha" | `preco_produto`; WHERE vem logo depois do FROM; COUNT(*) × COUNT(coluna) |
| 29 | "cláusula Wildcards"; `'s_n_o%'` "termina com o" | Caracteres curinga; descrição correta; maiúsculas/acentos |
| 30 | IN com subconsulta "cria uma tabela" | Apenas filtra |
| 31 | `id_produito`; intervalo de texto na coluna de preço e com a ordem invertida | `id_produto`; `nome_produto BETWEEN 'Borracha' AND 'Caneta'`; BETWEEN inclui as extremidades |
| 32 | `CONCAT_WS(',', …)` | `CONCAT_WS(', ', …)` |
| 33 | CROSS JOIN "todos os registros das duas tabelas" | Produto cartesiano; não existe FULL OUTER JOIN no MySQL; diagramas redesenhados |
| 34 | Tabela `Médias`, coluna `Média` | `Medias`, `media`; exemplo com três tabelas |
| 36 | "empregados" | "responsáveis"; colunas sem acento |
| 37 | "WHERE transforma em INNER JOIN" | Dá o mesmo resultado; prefira INNER JOIN |
| 38 | `<>` prometia "sem repetir" | `<>` gera 20 pares; `<` gera 10 pares únicos |
| 39 | — | Tipos compatíveis; nome da coluna vem do 1º SELECT; ORDER BY no final |
| 40–42, 49 | `Alunos` e `alunos` misturados (falha no Linux) | Nome sempre igual; aviso sobre ONLY_FULL_GROUP_BY (MySQL recusa, MariaDB aceita com resultado sem sentido) |
| 41 | "pois adicionada" | "foi adicionada"; erro real de WHERE com COUNT |
| 42 | Texto solto no exemplo | Removido; NOT EXISTS |
| 43 | ANY "igual a"; SELECT ALL confundido com o operador ALL | ANY/ALL com qualquer comparação; `<> ALL` com exemplo |
| 44 | "Copia a tabela" | Copia registros; colunas compatíveis |
| 45 | `;` depois do END; rótulos falavam em "pedidos" | Sem `;`; rótulos em unidades; ordem das condições |
| 46 | "Trocado por 0" (o exemplo usava texto) | Corrigido; COALESCE é padrão e aceita vários valores |
| 47 | Traço longo "–-" | `-- ` com espaço; `#` também comenta |
| 48 | UNIQUE "evita índice duplicado"; criação repetida do mesmo índice | UNIQUE INDEX impede valores repetidos; erros reais mostrados |
| 49 | — | `SELECT * FROM nomesAlunos` mostrado |
| 50 | Descrições erradas de EXP, LOG, TRUNCATE, *_USER, LOCALTIME, WEEKDAY, MAKEDATE, IFNULL, CONVERT, LAST_DAY | Lista reescrita com exemplo e resultado real de cada função |

## Padrões adotados
- Texto entre aspas simples; apelidos com espaço entre aspas duplas.
- Nomes de tabelas e colunas sem acento (`preco_produto`, `responsavel`, `cliente_pais`).
- Duas bases de exemplo: escola (Alunos, Produto, Cidades, Medias, Nota) e loja (cliente, responsavel, transportadora, produto, pedido, cidade).

## Pontos para o autor decidir
- **Direitos autorais:** o PDF diz "Baseado em w3schools.com/mysql". A estrutura e, principalmente, a lista
  de funções do capítulo 50 seguiam o original de perto. A lista foi reescrita com descrições e exemplos
  próprios, e o crédito foi mantido na página do livro. Não sou advogado: se for republicar, vale conferir.
- **ISBN:** o ISBN 978-65-00-82430-8 é da 1ª edição em PDF. Se esta revisão for publicada como novo PDF
  (nova edição), as regras da Agência Brasileira do ISBN podem exigir um novo número.
- **Imagens:** as capturas de tela do XAMPP foram mantidas (reduzidas). Os diagramas de JOIN do PDF foram
  substituídos por desenhos próprios em SVG.
