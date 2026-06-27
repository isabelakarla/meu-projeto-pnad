import os
import certifi
import requests
from urllib.parse import urlparse
from pymongo import MongoClient
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Configurações do MongoDB
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "pnad_continua")

if not MONGO_URI:
    raise ValueError("ERRO: A variável MONGO_URI não foi encontrada no arquivo .env")


def validar_mongo_uri(uri):
    """Valida se a URI do MongoDB está em um formato aceitável."""
    parsed = urlparse(uri)
    if parsed.scheme not in {"mongodb", "mongodb+srv"}:
        raise ValueError("ERRO: MONGO_URI deve começar com 'mongodb://' ou 'mongodb+srv://'.")

    if "@" not in parsed.netloc:
        raise ValueError("ERRO: MONGO_URI está incompleta. Faltam usuário/senha ou host.")

    auth = parsed.netloc.rsplit("@", 1)[0]
    if ":" not in auth:
        raise ValueError("ERRO: MONGO_URI precisa ter usuário e senha no formato usuário:senha@host.")

    _, password = auth.split(":", 1)
    if "<" in password or ">" in password:
        raise ValueError("ERRO: A senha na MONGO_URI contém '<' ou '>'. Remova esses caracteres do arquivo .env.")

    return uri


MONGO_URI = validar_mongo_uri(MONGO_URI)

# Dicionário mapeando a Variável do IBGE para o nome da Coleção no MongoDB
CONFIG_EXTRACAO = {
    "4099": "taxa_desocupacao",
    "4096": "taxa_participacao",
    "12466": "taxa_informalidade"
}

def conectar_mongodb():
    """Estabelece conexão com o MongoDB Atlas."""
    try:
        # Adicionamos o tlsCAFile para corrigir o erro de SSL Handshake
        client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
        db = client[DB_NAME]
        print(" -> Conexão com o MongoDB Atlas estabelecida com sucesso!")
        return db
    except Exception as e:
        print(f"Erro ao conectar ao MongoDB: {e}")
        return None

def extrair_dados_ibge(variavel):
    """
    Consome a API de Agregados do IBGE para a Tabela 4093.
    Níveis Geográficos: N1 (Brasil) e N3 (Estados)
    Categorias de Sexo: 6794 (Total), 4 (Homens), 5 (Mulheres)
    """
    # Construção da URL da API do IBGE conforme documentação
    url = f"https://servicodados.ibge.gov.br/api/v3/agregados/4093/periodos/all/variaveis/{variavel}?localidades=N1[all]|N3[all]&classificacao=2[6794,4,5]"
    
    print(f"Extraindo dados da variável {variavel}...")
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Erro na requisição da API (Código {response.status_code}) para a variável {variavel}")
            return None
    except Exception as e:
        print(f"Falha ao conectar na API do IBGE: {e}")
        return None

def transformar_e_salvar(db, dados_brutos, nome_colecao):
    """Trata a estrutura dos dados retornados e salva na coleção correspondente."""
    if not dados_brutos or not isinstance(dados_brutos, list):
        print(f"Sem dados válidos para salvar na coleção {nome_colecao}.")
        return

    colecao = db[nome_colecao]
    documentos_inseridos = 0

    # Navega pela estrutura JSON da API do IBGE
    for item in dados_brutos:
        resultados = item.get("resultados", [])
        for res in resultados:
            # Captura a classificação de sexo
            sexo_info = res.get("classificacoes", [{}])[0].get("categoria", {})
            sexo_nome = list(sexo_info.values())[0] if sexo_info else "Não especificado"
            
            series = res.get("series", [])
            for serie in series:
                localidade = serie.get("localidade", {})
                localidade_id = localidade.get("id")
                localidade_nome = localidade.get("nome")
                localidade_nivel = localidade.get("nivel", {}).get("nome")
                
                # Captura os dados temporais (ano/trimestre e valor)
                for periodo, valor in serie.get("serie", {}).items():
                    # Evita salvar valores nulos ou não numéricos diretamente
                    try:
                        valor_num = float(valor) if valor not in ["...", "-", None] else None
                    except ValueError:
                        valor_num = None

                    documento = {
                        "localidade_id": localidade_id,
                        "localidade_nome": localidade_nome,
                        "nivel_geografico": localidade_nivel,
                        "sexo": sexo_nome,
                        "periodo": periodo, # Formato AAAAMM (Ex: 202304 para 4º tri 2023)
                        "valor": valor_num
                    }
                    
                    # Upsert: Evita duplicados se rodar o script mais de uma vez
                    colecao.update_one(
                        {
                            "localidade_id": localidade_id, 
                            "sexo": sexo_nome, 
                            "periodo": periodo
                        },
                        {"$set": documento},
                        upsert=True
                    )
                    documentos_inseridos += 1

    print(f" -> Sucesso: {documentos_inseridos} registros processados/atualizados na coleção '{nome_colecao}'.")

def executar_pipeline():
    """Função principal que coordena o fluxo ETL."""
    print("Iniciando Pipeline de Extração PNAD Contínua...")
    
    db = conectar_mongodb()
    if db is None:
        print("Pipeline abortado: Falha no banco de dados.")
        return

    for variavel, nome_colecao in CONFIG_EXTRACAO.items():
        dados = extrair_dados_ibge(variavel)
        if dados:
            transformar_e_salvar(db, dados, nome_colecao)
            
    print("\nPipeline finalizado com sucesso!")

if __name__ == "__main__":
    executar_pipeline()