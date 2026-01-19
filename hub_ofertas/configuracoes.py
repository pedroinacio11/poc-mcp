from pydantic_settings import BaseSettings

class Configuracoes(BaseSettings):
    url_integrador_produto_x: str = "http://integrador-x:8002/interno/integradores/produto-x/ofertas"
    timeout_requisicao_segundos: float = 3.0

config = Configuracoes()
