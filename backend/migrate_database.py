"""
Script de migração do banco de dados
Adiciona colunas faltantes na tabela tasks sem perder dados
"""
import sqlite3
import os
import sys

def migrate_database(db_path: str):
    """Adiciona colunas faltantes na tabela tasks"""
    if not os.path.exists(db_path):
        print(f"AVISO: Arquivo de banco de dados nao encontrado: {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Verifica quais colunas já existem
        cursor.execute("PRAGMA table_info(tasks)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        print(f"Banco: {db_path}")
        print(f"Colunas existentes: {', '.join(existing_columns)}")
        
        # Lista de colunas a adicionar com seus tipos e valores padrão
        columns_to_add = [
            ("progress", "INTEGER", "0"),
            ("priority", "TEXT", "'MEDIUM'"),
            ("due_date", "DATE", "NULL")
        ]
        
        added_columns = []
        for col_name, col_type, default_value in columns_to_add:
            if col_name not in existing_columns:
                try:
                    print(f"  Adicionando coluna '{col_name}'...")
                    cursor.execute(f"ALTER TABLE tasks ADD COLUMN {col_name} {col_type} DEFAULT {default_value}")
                    added_columns.append(col_name)
                    print(f"  SUCESSO: Coluna '{col_name}' adicionada!")
                except sqlite3.OperationalError as e:
                    print(f"  AVISO: Erro ao adicionar coluna '{col_name}': {e}")
            else:
                print(f"  INFO: Coluna '{col_name}' ja existe, pulando...")
        
        conn.commit()
        
        if added_columns:
            print(f"Migracao concluida! Colunas adicionadas: {', '.join(added_columns)}\n")
        else:
            print("Banco ja esta atualizado. Nenhuma migracao necessaria.\n")
        
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"ERRO durante a migracao: {e}\n")
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    # Encontra todos os bancos de dados possíveis
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir) if script_dir.endswith('backend') else script_dir
    
    db_paths = [
        os.path.join(script_dir, "task_manager.db"),  # backend/task_manager.db
        os.path.join(project_root, "task_manager.db"),  # raiz/task_manager.db
        "task_manager.db",  # diretório atual
    ]
    
    # Remove duplicatas mantendo a ordem
    seen = set()
    unique_paths = []
    for path in db_paths:
        abs_path = os.path.abspath(path)
        if abs_path not in seen:
            seen.add(abs_path)
            unique_paths.append(path)
    
    print("Procurando bancos de dados para migrar...\n")
    found_any = False
    
    for db_path in unique_paths:
        if os.path.exists(db_path):
            found_any = True
            migrate_database(db_path)
    
    if not found_any:
        print("ERRO: Nenhum arquivo task_manager.db encontrado!")
        print("Procurando em:")
        for path in unique_paths:
            print(f"  - {os.path.abspath(path)}")
