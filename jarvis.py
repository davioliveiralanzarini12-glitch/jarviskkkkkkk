import os
import re
from datetime import datetime
from finance import add_expense, add_goal, add_income, get_month_summary, list_goals
from ai_service import ask_openai

EXPENSE_KEYWORDS = ["gastei", "paguei", "gasto", "despesa"]
INCOME_KEYWORDS = ["recebi", "ganhei", "ganho", "receita"]
GOAL_KEYWORDS = ["meta", "juntar", "guardar", "objetivo", "quer", "quero"]
SUMMARY_KEYWORDS = ["quanto eu gastei", "resumo", "mostrar meus gastos", "saldo", "resumo do mês", "gastos separados"]
LIST_GOALS_KEYWORDS = ["minhas metas", "mostrar metas", "como estão meus objetivos", "metas"]


def extract_amount(text: str):
    match = re.search(r"(\d+[\.,]?\d*)\s*(reais|rs|r\$)?", text, re.IGNORECASE)
    if not match:
        return None

    raw_amount = match.group(1).replace(',', '.')
    try:
        return float(raw_amount)
    except ValueError:
        return None


def extract_description(text: str):
    return text.strip().capitalize()


def extract_goal(text: str, amount: float):
    patterns = [
        r"quero (?:juntar|guardar|economizar) \d+[\.,]?\d* reais(?: para (.+))?",
        r"minha meta é (.+?) de \d+[\.,]?\d* reais",
        r"quero (.+?) de \d+[\.,]?\d* reais",
        r"quero (?:juntar|guardar) \d+[\.,]?\d* reais",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            name = match.group(1) if match.group(1) else text
            return name.strip().capitalize()

    return f"Meta de R$ {amount:.2f}"


def is_expense(text: str) -> bool:
    return any(keyword in text for keyword in EXPENSE_KEYWORDS)


def is_income(text: str) -> bool:
    return any(keyword in text for keyword in INCOME_KEYWORDS)


def is_goal(text: str) -> bool:
    return any(keyword in text for keyword in GOAL_KEYWORDS) and "reais" in text


def is_summary(text: str) -> bool:
    return any(keyword in text for keyword in SUMMARY_KEYWORDS)


def is_list_goals(text: str) -> bool:
    return any(keyword in text for keyword in LIST_GOALS_KEYWORDS)


def build_summary_text(summary_data):
    lines = [
        f"Resumo de {summary_data['month']}/{summary_data['year']}:",
        f"- Gastos totais: R$ {summary_data['expense_total']:.2f}",
        f"- Ganhos totais: R$ {summary_data['income_total']:.2f}",
        f"- Saldo estimado: R$ {summary_data['balance']:.2f}",
        "- Gastos por categoria:",
    ]

    if summary_data['category_totals']:
        for row in summary_data['category_totals']:
            lines.append(f"  - {row['category']}: R$ {row['total']:.2f}")
    else:
        lines.append("  - Nenhum gasto registrado neste mês.")

    return "\n".join(lines)


def build_goals_text(goals):
    if not goals:
        return "Você ainda não tem metas cadastradas. Vamos criar uma agora?"

    lines = ["Suas metas financeiras:"]
    for goal in goals:
        lines.append(
            f"- {goal['name']}: alvo R$ {goal['target_amount']:.2f}, atual R$ {goal['current_amount']:.2f} ({goal['description'] or 'sem descrição'})"
        )
    return "\n".join(lines)


def build_planning_response(message: str):
    if "viajar" in message and "reais" in message:
        amount = extract_amount(message) or 0.0
        now = datetime.now()
        months = max(1, 12 - now.month + 1)
        monthly = amount / months
        return (
            f"Para viajar com R$ {amount:.2f}, tente guardar R$ {monthly:.2f} por mês até o fim do ano. "
            "Corte gastos em lazer e refeições fora, e prefira reservas antecipadas."
        )

    if "comprar" in message and "reais" in message:
        amount = extract_amount(message) or 0.0
        return (
            f"Para comprar esse item de R$ {amount:.2f}, anote seu orçamento e reduza gastos em "
            "pequenas despesas diárias. Economize em transporte e alimentação para chegar lá mais rápido."
        )

    return (
        "Vamos organizar isso. Primeiro, defina um valor alvo claro, separe suas despesas fixas e veja quanto dá para economizar por mês. "
        "Eu posso ajudar a transformar isso em metas e planos simples."
    )


class Jarvis:
    def process_message(self, message: str) -> str:
        text = message.lower().strip()
        amount = extract_amount(text)

        if is_expense(text) and amount:
            description = extract_description(message)
            add_expense(amount, description=description)
            return f"Ok, registrei seu gasto de R$ {amount:.2f}. Vou cuidar da categoria e manter o controle atualizado."

        if is_income(text) and amount:
            description = extract_description(message)
            add_income(amount, description=description)
            return f"Beleza, registrei sua entrada de R$ {amount:.2f}. Seu saldo vai ser mais claro agora."

        if is_goal(text) and amount:
            name = extract_goal(text, amount)
            add_goal(name, amount, description=message)
            return f"Meta cadastrada: {name} por R$ {amount:.2f}. Vou lembrar desse objetivo para você."

        if is_list_goals(text):
            goals = list_goals()
            return build_goals_text(goals)

        if is_summary(text):
            summary = get_month_summary()
            return build_summary_text(summary)

        if "quero" in text or "planejar" in text or "viajar" in text or "comprar" in text:
            if amount:
                if os.environ.get("OPENAI_API_KEY"):
                    response = ask_openai(
                        f"Você é um assistente financeiro pessoal. Ajude a criar um plano financeiro breve baseado nesta mensagem: {message}",
                        use_system=True,
                    )
                    return response
                return build_planning_response(text)

        return ask_openai(
            f"Você é o JARVIS DO ZAPZAP, um assistente financeiro pessoal. Responda de forma curta e direta em português: {message}",
            use_system=True,
        )
