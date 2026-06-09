# JARVIS DO ZAPZAP

JARVIS DO ZAPZAP é um assistente financeiro pessoal em Python para terminal. Ele ajuda a controlar gastos, ganhos, metas financeiras e planos simples, com uma estrutura preparada para evolução futura como bot de WhatsApp.

## Funcionalidades

- Registrar gastos com frases em português
- Registrar ganhos com frases em português
- Mostrar resumo financeiro do mês
- Criar e listar metas financeiras
- Planejamento financeiro simples com IA local ou OpenAI
- Conversa amigável em português brasileiro

## Tecnologias

- Python
- SQLite
- OpenAI API
- python-dotenv

## Como instalar

1. Crie e ative um ambiente virtual no VS Code:

```bash
python -m venv venv
venv\\Scripts\\activate
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Crie o arquivo `.env` copiando `.env.example`:

```bash
copy .env.example .env
```

4. Abra `.env` e adicione sua chave da OpenAI:

```text
OPENAI_API_KEY=coloque_sua_chave_aqui
OPENAI_MODEL=gpt-4.1-mini
```

## Como rodar

```bash
python main.py
```

## Exemplos de uso

- `gastei 35 reais no mercado`
- `paguei 120 reais de internet`
- `recebi 1500 reais de salário`
- `quero juntar 3000 reais para uma viagem`
- `mostrar metas`
- `resumo do mês`

## Aviso de segurança

Nunca publique sua chave da OpenAI no GitHub. Use o arquivo `.env` para armazenar suas credenciais e mantenha `.env` listado no `.gitignore`. Nenhuma chave real deve aparecer no código, no README ou em commits.
