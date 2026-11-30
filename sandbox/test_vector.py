from sqlalchemy import text
from api.database import engine

with engine.connect() as conexao:
    resultado = conexao.execute(text("""
        SELECT
            current_user,
            current_setting('search_path') AS search_path,
            to_regtype('vector') AS tipo_vector,
            to_regtype('extensions.vector') AS tipo_vector_extensions
    """))

    print(resultado.fetchone())