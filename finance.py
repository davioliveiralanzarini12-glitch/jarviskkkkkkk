from datetime import date, datetime
from database import get_connection

CATEGORIES = {
    "alimentação": ["mercado", "lanche", "restaurante", "comida", "almoço", "jantar", "cafe"],
    "transporte": ["uber", "busão", "ônibus", "metro", "moto", "combustível", "gasolina", "taxi"],
    "lazer": ["cinema", "show", "jogo", "viagem", "bar", "balada", "lazer"],
    "contas": ["internet", "telefone", "luz", "água", "gas", "aluguel", "conta"],
    "saúde": ["remédio", "médico", "clínica", "dentista", "saúde", "farmácia"],
    "educação": ["curso", "livro", "escola", "faculdade", "educação", "treinamento"],
    "compras": ["roupa", "sapato", "eletro", "celular", "presentes", "compras"],
    "viagem": ["hotel", "passagem", "viagem", "passagem aérea", "destino"],
}


def normalize_category(text: str) -> str:
    text_lower = text.lower() if text else ""
    for category, keywords in CATEGORIES.items():
        for keyword in keywords:
            if keyword in text_lower:
                return category.capitalize()
    return "Outros"


def format_date(value=None) -> str:
    if value:
        return value
    return date.today().isoformat()


def add_transaction(tx_type: str, amount: float, category: str, description: str = "", date_value: str = None):
    connection = get_connection()
    cursor = connection.cursor()
    date_text = format_date(date_value)
    cursor.execute(
        "INSERT INTO transactions (type, amount, category, description, date) VALUES (?, ?, ?, ?, ?)",
        (tx_type, amount, category, description, date_text),
    )
    connection.commit()
    connection.close()


def add_expense(amount: float, description: str = "Despesa registrada", category: str = None):
    category_name = normalize_category(description) if not category else category
    return add_transaction("expense", amount, category_name, description)


def add_income(amount: float, description: str = "Receita registrada", category: str = "Salário"):
    return add_transaction("income", amount, category, description)


def add_goal(name: str, target_amount: float, description: str = ""):
    connection = get_connection()
    cursor = connection.cursor()
    created_at = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO goals (name, target_amount, current_amount, description, created_at) VALUES (?, ?, ?, ?, ?)",
        (name, target_amount, 0.0, description, created_at),
    )
    connection.commit()
    connection.close()


def list_goals():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM goals ORDER BY created_at DESC")
    goals = cursor.fetchall()
    connection.close()
    return goals


def get_month_summary(year: int = None, month: int = None):
    today = date.today()
    year = year or today.year
    month = month or today.month

    start = date(year, month, 1).isoformat()
    if month == 12:
        end = date(year + 1, 1, 1).isoformat()
    else:
        end = date(year, month + 1, 1).isoformat()

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE type = 'expense' AND date >= ? AND date < ?",
        (start, end),
    )
    expense_total = cursor.fetchone()[0] or 0.0

    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE type = 'income' AND date >= ? AND date < ?",
        (start, end),
    )
    income_total = cursor.fetchone()[0] or 0.0

    cursor.execute(
        "SELECT category, SUM(amount) as total FROM transactions WHERE type = 'expense' AND date >= ? AND date < ? GROUP BY category",
        (start, end),
    )
    category_totals = cursor.fetchall()

    connection.close()

    balance = income_total - expense_total

    return {
        "month": month,
        "year": year,
        "expense_total": expense_total,
        "income_total": income_total,
        "balance": balance,
        "category_totals": category_totals,
    }
