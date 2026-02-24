import sqlite3
from typing import List, Dict, Optional, Any, Union
import os

# Nome do arquivo do banco de dados
DB_NAME = "relojoaria.db"

class Banco:
    """
    Classe responsável por gerenciar a conexão e operações no banco de dados SQLite.
    Implementa o padrão Singleton implicitamente ao ser instanciada no app principal,
    ou pode ser instanciada sob demanda.
    """

    def __init__(self, db_name: str = DB_NAME):
        """
        Inicializa a conexão com o banco de dados e garante que as tabelas existam.
        """
        self.db_name = db_name
        self.criar_tabelas()

    def _conectar(self) -> sqlite3.Connection:
        """Estabelece conexão com o banco e configura o row_factory."""
        conn = sqlite3.connect(self.db_name)
        # Permite acessar colunas pelo nome (ex: row['nome'])
        conn.row_factory = sqlite3.Row 
        return conn

    def criar_tabelas(self) -> None:
        """Cria as tabelas necessárias se elas não existirem."""
        sql_clientes = """
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            cpf TEXT UNIQUE
        );
        """
        
        sql_produtos = """
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco_custo REAL NOT NULL,
            preco_venda REAL NOT NULL,
            quantidade INTEGER NOT NULL DEFAULT 0
        );
        """

        sql_os = """
        CREATE TABLE IF NOT EXISTS ordens_servico (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            descricao_problema TEXT NOT NULL,
            valor_total REAL,
            status TEXT DEFAULT 'Pendente',
            data_entrada TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        );
        """

        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql_clientes)
            cursor.execute(sql_produtos)
            cursor.execute(sql_os)
            conn.commit()
        except sqlite3.Error as e:
            print(f"Erro ao criar tabelas: {e}")
        finally:
            conn.close()

    # =========================================================================
    # CRUD CLIENTES
    # =========================================================================

    def adicionar_cliente(self, nome: str, telefone: str, cpf: str) -> Optional[int]:
        """
        Adiciona um novo cliente. Retorna o ID do cliente criado ou None em caso de erro.
        """
        sql = "INSERT INTO clientes (nome, telefone, cpf) VALUES (?, ?, ?)"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (nome, telefone, cpf))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            print(f"Erro: CPF {cpf} já cadastrado.")
            return None
        except sqlite3.Error as e:
            print(f"Erro ao adicionar cliente: {e}")
            return None
        finally:
            conn.close()

    def listar_clientes(self) -> List[Dict[str, Any]]:
        """Retorna uma lista de todos os clientes como dicionários."""
        sql = "SELECT * FROM clientes ORDER BY nome"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql)
            # Converte sqlite3.Row para dict padrão do Python
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Erro ao listar clientes: {e}")
            return []
        finally:
            conn.close()

    def buscar_cliente_por_nome(self, nome: str) -> List[Dict[str, Any]]:
        """Busca clientes por nome (busca parcial)."""
        sql = "SELECT * FROM clientes WHERE nome LIKE ?"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (f'%{nome}%',))
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Erro ao buscar cliente: {e}")
            return []
        finally:
            conn.close()

    def atualizar_cliente(self, id_cliente: int, nome: str, telefone: str, cpf: str) -> bool:
        """Atualiza os dados de um cliente existente."""
        sql = "UPDATE clientes SET nome=?, telefone=?, cpf=? WHERE id=?"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (nome, telefone, cpf, id_cliente))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao atualizar cliente: {e}")
            return False
        finally:
            conn.close()

    def remover_cliente(self, id_cliente: int) -> bool:
        """Remove um cliente pelo ID."""
        sql = "DELETE FROM clientes WHERE id=?"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_cliente,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao remover cliente: {e}")
            return False
        finally:
            conn.close()

    # =========================================================================
    # CRUD PRODUTOS (PEÇAS/ESTOQUE)
    # =========================================================================

    def adicionar_produto(self, nome: str, preco_custo: float, preco_venda: float, quantidade: int) -> Optional[int]:
        """Adiciona um novo produto ao estoque."""
        sql = """
        INSERT INTO produtos (nome, preco_custo, preco_venda, quantidade) 
        VALUES (?, ?, ?, ?)
        """
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (nome, preco_custo, preco_venda, quantidade))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Erro ao adicionar produto: {e}")
            return None
        finally:
            conn.close()

    def listar_produtos(self) -> List[Dict[str, Any]]:
        """Retorna todos os produtos do estoque."""
        sql = "SELECT * FROM produtos ORDER BY nome"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql)
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Erro ao listar produtos: {e}")
            return []
        finally:
            conn.close()

    def atualizar_produto(self, id_produto: int, nome: str, preco_custo: float, preco_venda: float, quantidade: int) -> bool:
        """Atualiza os dados de um produto."""
        sql = """
        UPDATE produtos 
        SET nome=?, preco_custo=?, preco_venda=?, quantidade=? 
        WHERE id=?
        """
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (nome, preco_custo, preco_venda, quantidade, id_produto))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao atualizar produto: {e}")
            return False
        finally:
            conn.close()

    def remover_produto(self, id_produto: int) -> bool:
        """Remove um produto do estoque."""
        sql = "DELETE FROM produtos WHERE id=?"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_produto,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao remover produto: {e}")
            return False
        finally:
            conn.close()

    def atualizar_estoque(self, id_produto: int, delta_quantidade: int) -> bool:
        """
        Atualiza apenas a quantidade de um produto.
        Use valores negativos para reduzir estoque (venda/uso) e positivos para adicionar.
        """
        sql = "UPDATE produtos SET quantidade = quantidade + ? WHERE id = ?"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (delta_quantidade, id_produto))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao atualizar estoque: {e}")
            return False
        finally:
            conn.close()

    # =========================================================================
    # CRUD ORDENS DE SERVIÇO
    # =========================================================================

    def criar_ordem_servico(self, cliente_id: int, descricao: str, valor_total: float = 0.0, status: str = 'Pendente') -> Optional[int]:
        """Cria uma nova Ordem de Serviço vinculada a um cliente."""
        sql = """
        INSERT INTO ordens_servico (cliente_id, descricao_problema, valor_total, status)
        VALUES (?, ?, ?, ?)
        """
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (cliente_id, descricao, valor_total, status))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Erro ao criar OS: {e}")
            return None
        finally:
            conn.close()

    def listar_ordens_servico(self) -> List[Dict[str, Any]]:
        """
        Lista todas as OS, incluindo o nome do cliente (JOIN).
        Ordenado da mais recente para a mais antiga.
        """
        sql = """
        SELECT os.*, c.nome as nome_cliente, c.telefone as telefone_cliente
        FROM ordens_servico os
        INNER JOIN clientes c ON os.cliente_id = c.id
        ORDER BY os.data_entrada DESC
        """
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql)
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Erro ao listar OS: {e}")
            return []
        finally:
            conn.close()

    def buscar_ordens_por_cliente(self, cliente_id: int) -> List[Dict[str, Any]]:
        """Busca todas as OS de um cliente específico."""
        sql = "SELECT * FROM ordens_servico WHERE cliente_id = ? ORDER BY data_entrada DESC"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (cliente_id,))
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Erro ao buscar OS do cliente: {e}")
            return []
        finally:
            conn.close()

    def atualizar_ordem_servico(self, id_os: int, descricao: str, valor_total: float, status: str) -> bool:
        """Atualiza os dados principais de uma OS."""
        sql = """
        UPDATE ordens_servico
        SET descricao_problema=?, valor_total=?, status=?
        WHERE id=?
        """
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (descricao, valor_total, status, id_os))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao atualizar OS: {e}")
            return False
        finally:
            conn.close()

    def gerar_relatorio_financeiro(self) -> float:
        """
        Gera um relatório financeiro somando o valor total de todas as OS concluídas.
        Considera 'Concluída' como o status final.
        """
        sql = "SELECT SUM(valor_total) as total FROM ordens_servico WHERE status = 'Concluída'"
        conn = self._conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(sql)
            resultado = cursor.fetchone()
            return resultado['total'] if resultado['total'] is not None else 0.0
        except sqlite3.Error as e:
            print(f"Erro ao gerar relatório financeiro: {e}")
            return 0.0
        finally:
            conn.close()

# Bloco de teste rápido (só executa se rodar este arquivo diretamente)
if __name__ == "__main__":
    db = Banco()
    print("Tabelas criadas/verificadas com sucesso.")
    
    # Teste simples
    novo_id = db.adicionar_cliente("João da Silva", "1199999-8888", "123.456.789-00")
    if novo_id:
        print(f"Cliente criado com ID: {novo_id}")
    
    clientes = db.listar_clientes()
    print("Clientes cadastrados:", clientes)
