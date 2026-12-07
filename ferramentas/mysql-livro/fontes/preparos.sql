-- @alunos
CREATE TABLE Alunos(
  id_aluno INT NOT NULL AUTO_INCREMENT,
  nome_aluno VARCHAR(100),
  cidade_aluno VARCHAR(100),
  PRIMARY KEY(id_aluno)
);
INSERT INTO Alunos (nome_aluno, cidade_aluno) VALUES
  ('Uianes', 'Santo Augusto'), ('Maria', 'Três Passos'), ('José', 'Santo Augusto'),
  ('Antônio', 'Santo Augusto'), ('João', 'Tenente Portela');
-- @alunos_vianes
CREATE TABLE Alunos(
  id_aluno INT NOT NULL AUTO_INCREMENT,
  nome_aluno VARCHAR(100),
  cidade_aluno VARCHAR(100),
  PRIMARY KEY(id_aluno)
);
INSERT INTO Alunos (nome_aluno, cidade_aluno) VALUES
  ('Vianes', 'Santo Augusto'), ('Maria', 'Três Passos'), ('José', 'Crissiumal'),
  ('Antônio', 'Santo Augusto'), ('João', 'Tenente Portela');
-- @alunos_bairro
CREATE TABLE Alunos(
  id_aluno INT NOT NULL AUTO_INCREMENT,
  nome_aluno VARCHAR(100),
  cidade_aluno VARCHAR(100),
  bairro_aluno VARCHAR(100),
  PRIMARY KEY(id_aluno)
);
INSERT INTO Alunos (nome_aluno, cidade_aluno, bairro_aluno) VALUES
  ('Uianes', 'Santo Augusto', 'São Francisco'), ('Maria', 'Três Passos', 'Pindorama'),
  ('José', 'Santo Augusto', 'São Francisco'), ('Antônio', 'Santo Augusto', 'Glória'),
  ('João', 'Tenente Portela', 'Centro');
-- @produto_escola
CREATE TABLE Produto(
  id_produto INT NOT NULL AUTO_INCREMENT,
  nome_produto VARCHAR(100) NOT NULL,
  preco_produto DECIMAL(10,2),
  PRIMARY KEY(id_produto)
);
INSERT INTO Produto (nome_produto, preco_produto) VALUES
  ('Caneta', 5.00), ('Caderno', 18.00), ('Borracha', 3.00), ('Lápis', 1.50);
-- @cidades
CREATE TABLE Cidades(
  id_cidade INT NOT NULL AUTO_INCREMENT,
  nome_cidade VARCHAR(100) NOT NULL,
  PRIMARY KEY(id_cidade)
);
INSERT INTO Cidades (nome_cidade) VALUES ('Santo Augusto'), ('Campo Novo'), ('Três Passos'), ('Chiapetta');
-- @medias
CREATE TABLE Medias(
  id_media INT NOT NULL AUTO_INCREMENT,
  id_aluno INT NOT NULL,
  media DECIMAL(4,2) NOT NULL,
  PRIMARY KEY(id_media),
  FOREIGN KEY(id_aluno) REFERENCES Alunos(id_aluno)
);
INSERT INTO Medias (id_aluno, media) VALUES (1, 9.12), (2, 8.20), (3, 8.75), (4, 6.00), (5, 10.00);
-- @nota
CREATE TABLE Nota(
  nota_id INT NOT NULL AUTO_INCREMENT,
  id_aluno INT NOT NULL,
  disciplina_nome VARCHAR(100) NOT NULL,
  nota DECIMAL(4,2) NOT NULL,
  PRIMARY KEY(nota_id),
  FOREIGN KEY(id_aluno) REFERENCES Alunos(id_aluno)
);
INSERT INTO Nota (id_aluno, disciplina_nome, nota) VALUES
  (1, 'Programação Web', 10), (5, 'História', 9), (2, 'Banco de Dados', 7), (5, 'Programação Web', 6);
-- @loja
CREATE TABLE cliente(
  cliente_id INT NOT NULL AUTO_INCREMENT,
  cliente_nome VARCHAR(50) NOT NULL,
  cliente_cidade VARCHAR(100),
  cidade_CEP VARCHAR(9),
  cliente_pais VARCHAR(50),
  PRIMARY KEY(cliente_id)
);
INSERT INTO cliente (cliente_nome, cliente_cidade, cidade_CEP, cliente_pais) VALUES
  ('Uianes', 'Santo Augusto', '98590-000', 'Brasil'), ('Ana', 'Três Passos', '98600-000', 'Brasil'),
  ('José', 'Tenente Portela', '98500-000', 'Brasil'), ('Bruno', 'Porto Alegre', '90020-180', 'Brasil'),
  ('Saulo', 'Santa Maria', '97090-010', 'Brasil');
CREATE TABLE responsavel(
  responsavel_id INT NOT NULL AUTO_INCREMENT,
  responsavel_nome VARCHAR(100) NOT NULL,
  PRIMARY KEY(responsavel_id)
);
INSERT INTO responsavel (responsavel_nome) VALUES ('Pedro'), ('William'), ('Bernardo'), ('Andressa'), ('Isabella');
CREATE TABLE transportadora(
  transportadora_id INT NOT NULL AUTO_INCREMENT,
  transportadora_nome VARCHAR(100) NOT NULL,
  PRIMARY KEY(transportadora_id)
);
INSERT INTO transportadora (transportadora_nome) VALUES ('Aliexpress'), ('Amazon'), ('Mercado Livre');
CREATE TABLE produto(
  produto_id INT NOT NULL AUTO_INCREMENT,
  produto_nome VARCHAR(100),
  PRIMARY KEY(produto_id)
);
INSERT INTO produto (produto_nome) VALUES ('Caneta'), ('Lápis'), ('Apontador'), ('Borracha'), ('Caderno');
CREATE TABLE pedido(
  pedido_id INT NOT NULL AUTO_INCREMENT,
  cliente_id INT NOT NULL,
  responsavel_id INT NOT NULL,
  pedido_data DATE NOT NULL,
  transportadora_id INT NOT NULL,
  produto_id INT NOT NULL,
  pedido_quantidade INT NOT NULL,
  PRIMARY KEY(pedido_id),
  FOREIGN KEY(cliente_id) REFERENCES cliente(cliente_id),
  FOREIGN KEY(responsavel_id) REFERENCES responsavel(responsavel_id),
  FOREIGN KEY(transportadora_id) REFERENCES transportadora(transportadora_id),
  FOREIGN KEY(produto_id) REFERENCES produto(produto_id)
);
INSERT INTO pedido (cliente_id, responsavel_id, pedido_data, transportadora_id, produto_id, pedido_quantidade) VALUES
  (4, 5, '2023-07-26', 1, 1, 1), (3, 1, '2023-07-26', 2, 2, 10),
  (5, 2, '2023-07-26', 3, 3, 5), (1, 4, '2023-07-26', 1, 2, 2);
CREATE TABLE cidade(
  cidade_id INT NOT NULL AUTO_INCREMENT,
  cidade_nome VARCHAR(100) NOT NULL,
  PRIMARY KEY(cidade_id)
);
INSERT INTO cidade (cidade_nome) VALUES ('Santa Maria'), ('Porto Alegre'), ('Crissiumal'), ('Braga'), ('Chiapetta'),
  ('Nova Ramada'), ('São Valério do Sul'), ('Nova Candelária'), ('Boa Vista do Buricá');
-- @produto_nulo
INSERT INTO produto (produto_nome) VALUES (NULL), ('Corretivo');
