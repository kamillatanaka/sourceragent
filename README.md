# sourceragent

Agente de recrutamento para buscas no LinkedIn.

O agente encontra perfis públicos do LinkedIn usando **X-ray search**
(operadores de busca do Google como `site:linkedin.com/in ...`) através da
**API oficial do Google Custom Search**, e opcionalmente usa a **Claude API**
para triar e rankear os candidatos encontrados de acordo com uma vaga.

Ele **não** acessa o LinkedIn diretamente e **não** faz scraping do LinkedIn
nem da página de resultados do Google — toda a busca passa pela API oficial
do Google, respeitando os termos de uso de ambas as plataformas.

## Como funciona

1. **Busca (X-ray search):** a partir de cargo, skills, localização e
   palavras-chave, o agente monta uma query como
   `site:linkedin.com/in ("Backend Engineer") "Python" "AWS" "São Paulo"` e
   consulta a Google Custom Search JSON API.
2. **Extração:** os resultados (URL, título e trecho indexado pelo Google)
   são convertidos em candidatos, tentando separar nome e headline do título.
3. **Triagem (opcional, `--rank`):** os candidatos e uma descrição de vaga são
   enviados à Claude API, que retorna uma pontuação de aderência (0–100),
   pontos fortes, pontos de atenção e uma justificativa para cada um.

> **Limitação importante:** como a busca não visita o LinkedIn, os dados
> disponíveis para triagem são apenas o que o Google indexou publicamente
> (nome, headline e um trecho curto do perfil). A triagem por IA é, portanto,
> uma pré-seleção com base em sinais limitados — não substitui a leitura do
> perfil completo antes de uma decisão.

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuração

Copie `.env.example` para `.env` e preencha:

```bash
cp .env.example .env
```

### 1. Google Custom Search (obrigatório)

1. Crie um mecanismo de busca em
   [programmablesearchengine.google.com](https://programmablesearchengine.google.com/).
2. Nas configurações do mecanismo, ative **"Search the entire web"** (senão a
   busca fica restrita apenas aos sites que você cadastrar manualmente).
3. Copie o **Search engine ID** para `GOOGLE_CSE_ID`.
4. Gere uma API key em
   [developers.google.com/custom-search/v1/introduction](https://developers.google.com/custom-search/v1/introduction)
   e coloque em `GOOGLE_API_KEY`.

O tier gratuito da API cobre 100 consultas/dia; acima disso é cobrado por uso.

### 2. Claude API (opcional, apenas para `--rank`)

Defina `ANTHROPIC_API_KEY` com sua chave da
[Anthropic Console](https://console.anthropic.com/). `ANTHROPIC_MODEL` é
opcional (padrão: `claude-opus-5`).

## Uso

Busca simples, sem triagem por IA:

```bash
python -m sourceragent \
  --title "Engenheiro Backend" --title "Backend Engineer" \
  --skills "Python,AWS,Kubernetes" \
  --location "São Paulo" \
  --exclude "estágio,júnior" \
  --max-results 20
```

Busca com triagem/ranking pela Claude API (requer um arquivo de texto com a
descrição da vaga):

```bash
python -m sourceragent \
  --title "Engenheiro Backend" \
  --skills "Python,AWS" \
  --location "São Paulo" \
  --rank --job-description vaga.txt \
  --output json --output-file candidatos.json
```

Query totalmente customizada (ignora `--title`/`--skills`/`--location`/etc.):

```bash
python -m sourceragent --raw-query 'site:linkedin.com/in "Head of Engineering" "fintech"'
```

### Opções principais

| Opção | Descrição |
|---|---|
| `--title CARGO` | Cargo desejado (repetível, combinado com OR) |
| `--skills S1,S2` | Skills obrigatórias (combinadas com AND) |
| `--location LOCAL` | Localização |
| `--keywords K1,K2` | Palavras-chave adicionais |
| `--exclude T1,T2` | Termos a excluir da busca |
| `--raw-query QUERY` | Query customizada, ignora os filtros acima |
| `--max-results N` | Número máximo de perfis (padrão: 20) |
| `--rank` | Ativa a triagem/ranking com a Claude API |
| `--job-description ARQ` | Arquivo de texto com a descrição da vaga (obrigatório com `--rank`) |
| `--model MODELO` | Modelo Claude a usar na triagem |
| `--output table\|csv\|json` | Formato de saída (padrão: table) |
| `--output-file ARQ` | Arquivo de saída (obrigatório para csv/json) |

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```
