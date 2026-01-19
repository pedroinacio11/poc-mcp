from pydantic_settings import BaseSettings

class Configuracoes(BaseSettings):
    url_base_produto: str = "http://produto-x:8001"
    provedor: str = "PRODUTO_X"
    codigo_produto: str = "CREDITO_PESSOAL_X"

config = Configuracoes()
