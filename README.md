# Pipeline ETL para indicadores da PNAD Contínua 📊

Este repositório contém a solução para a Atividade Individual de Extração de Dados da Pesquisa Nacional por Amostra de Domicílios Contínua Trimestral (PNAD Contínua), com foco em coletar indicadores de empregabilidade a partir da API de agregados do Instituto Brasileiro de Geografia e Estatística (IBGE), transformando os dados em um formato estruturado e armazenando-os no MongoDB Atlas. 🚀

## Autor ✍️

Projeto desenvolvido por Isabela Karla para a AV2 da cadeira de Engenharia de Dados e BigData do 5º período de ADS na CESAR School. 

## Objetivo 🎯

O objetivo deste projeto é automatizar a extração de dados públicos da API de agregados do IBGE, realizar o tratamento mínimo dos dados e carregá-los em um banco de dados NoSQL (MongoDB Atlas) de forma estruturada e modularizada.
O objetivo principal é automatizar a extração de indicadores econômicos para futuras análises. 📈

## O que o projeto faz ⚙️

O script executa as seguintes etapas:

1. Carrega as configurações do arquivo [.env](.env).
2. Estabelece conexão com o MongoDB Atlas.
3. Acessa a API de agregados do IBGE para buscar variáveis específicas.
4. Processa a estrutura JSON retornada pela API.
5. Salva os dados em coleções do MongoDB utilizando atualização com upsert.

## Variáveis e Dimensões Extraídas 🧾

O projeto consome a **Tabela 4093** da API do IBGE e coleta as seguintes variáveis:
- **4099**: Taxa de desocupação
- **4096**: Taxa de participação na força de trabalho
- **12466**: Taxa de informalidade

### Filtros e Dimensões Aplicadas (Requisitos da Atividade):
- **Sexo**: Total (6794), Homens (4) e Mulheres (5).
- **Níveis Geográficos**: Brasil (N1) e Unidades da Federação/Estados (N3).

Cada variável é processada e armazenada em sua respectiva coleção (`taxa_desocupacao`, `taxa_participacao` e `taxa_informalidade`) no formato NoSQL padronizado:

```json
{
  "localidade_id": "35",
  "localidade_nome": "São Paulo",
  "nivel_geografico": "Unidade da Federação",
  "sexo": "Mulheres",
  "periodo": "202304",
  "valor": 9.2
}
```

## Estrutura do projeto 🗂️

- [main.py](main.py): contém a lógica completa do pipeline ETL.
- [.env](.env): armazena a URI de conexão com o MongoDB e outras configurações sensíveis.
- [README.md](README.md): documentação do projeto.

## Requisitos ✅

Para executar o projeto, é necessário ter instalado:

- Python 3.10 ou superior
- Bibliotecas Python:
  - requests
  - pymongo
  - python-dotenv
  - certifi

## Instalação das dependências 📦

No terminal, execute:

```bash
pip install requests pymongo python-dotenv certifi
```

## Configuração do ambiente 🔧

Crie um arquivo [.env](.env) com a seguinte estrutura:

```env
MONGO_URI=mongodb+srv://seu_usuario:suapassword@seu_cluster.mongodb.net/?appName=Cluster0
DB_NAME=pnad_continua
```

A variável MONGO_URI é obrigatória para a conexão com o MongoDB Atlas.

## Como executar ▶️

Na pasta do projeto, execute:

```bash
python main.py
```

O script iniciará o pipeline, tentará conectar ao MongoDB, buscará os dados no IBGE e salvará os registros nas coleções correspondentes.

## Fluxo de execução 🔄

O fluxo segue a lógica abaixo:

- Extração: conexão com a API do IBGE;
- Transformação: leitura e organização dos dados retornados;
- Carregamento: inserção ou atualização dos registros no MongoDB.

## Observações 💡

- O código foi desenvolvido com foco em simplicidade e didática, seguindo uma abordagem básica de pipeline ETL.
- A gravação no banco utiliza o método upsert, o que evita duplicidade quando o script é executado mais de uma vez.
- O projeto depende de acesso à internet e de uma configuração válida do MongoDB Atlas.

<div align="center"> feito com amor por Bela <3 </div>
