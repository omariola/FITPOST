[README.md](https://github.com/user-attachments/files/29722931/README.md)
# FitPost — SaaS de postagens automáticas para academias

Aplicativo web onde professores de academia enviam uma foto do aluno
treinando e o sistema gera automaticamente, com IA, uma legenda criativa
e coerente com a atividade praticada, pronta para postar nas redes sociais.

## Funcionalidades desta base

- Cadastro e login de usuários (professores/academias)
- Upload de foto do aluno
- Análise da imagem por IA (Claude, via API da Anthropic) identificando a atividade
- Geração automática de legenda + hashtags em português
- Histórico de posts gerados por usuário
- Botão de copiar legenda pronta para colar no Instagram

## Como rodar localmente

### 1. Pré-requisitos
- Python 3.10 ou superior
- Uma chave de API da Anthropic (https://console.anthropic.com)

### 2. Instalar dependências

```bash
cd fitpost
python3 -m venv venv
source venv/bin/activate  # no Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configurar variáveis de ambiente

Copie o arquivo de exemplo e preencha com sua chave real:

```bash
cp .env.example .env
```

Edite o `.env` e coloque sua `ANTHROPIC_API_KEY`.

Depois, carregue as variáveis antes de rodar (ou use `python-dotenv`
adicionando `from dotenv import load_dotenv; load_dotenv()` no topo do
`app.py`, caso prefira carregar automaticamente).

Uma forma simples no terminal (Linux/Mac):
```bash
export $(cat .env | xargs)
```

### 4. Rodar o servidor

```bash
python app.py
```

Acesse em: http://localhost:5000

O banco de dados SQLite (`fitpost.db`) é criado automaticamente na
primeira execução.

## Estrutura do projeto

```
fitpost/
├── app.py               # Rotas e lógica principal do Flask
├── models.py             # Modelos do banco de dados (User, Post)
├── ai_caption.py          # Integração com a API da Anthropic (visão + geração de texto)
├── requirements.txt
├── .env.example
├── templates/             # HTML (Jinja2)
└── static/
    ├── css/style.css
    └── uploads/            # Fotos enviadas pelos usuários
```

## Próximos passos sugeridos (para evoluir o SaaS)

- Integração direta com a API do Instagram/Meta para postar automaticamente
- Planos pagos (ex: Stripe) limitando quantidade de posts por mês
- Múltiplos estilos de legenda (motivacional, engraçado, técnico)
- Marca d'água ou template visual automático sobre a foto
- Painel para múltiplos professores dentro da mesma academia

## Observações de segurança

- Nunca suba o arquivo `.env` para o GitHub (já está no `.gitignore`)
- Troque a `SECRET_KEY` antes de colocar em produção
- Para produção, troque o SQLite por PostgreSQL e sirva com Gunicorn + Nginx
