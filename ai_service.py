import os
from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

try:
    import openai
    openai.api_key = OPENAI_API_KEY
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def local_fallback(message: str) -> str:
    text = message.lower()
    if "viajar" in text or "comprar" in text or "meta" in text:
        return (
            "Posso ajudar você a planejar seus objetivos. Defina o valor, o prazo e acompanhe gastos mensais. "
            "Se quiser, crie uma meta e eu te ajudo a manter o foco."
        )

    return (
        "Ainda não está configurada a chave da OpenAI. Mas posso te ajudar a controlar gastos, ganhos e metas no terminal. "
        "Use mensagens como 'gastei 35 reais no mercado' ou 'mostrar metas'."
    )


def ask_openai(message: str, use_system: bool = False) -> str:
    if not OPENAI_API_KEY or not OPENAI_AVAILABLE:
        return local_fallback(message)

    try:
        messages = []
        if use_system:
            messages.append(
                {
                    "role": "system",
                    "content": (
                        "Você é o JARVIS DO ZAPZAP, um assistente financeiro pessoal amigável, direto e levemente engraçado. "
                        "Fale em português brasileiro e não use linguagem formal."
                    ),
                }
            )
        messages.append({"role": "user", "content": message})

        response = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=messages,
            max_tokens=250,
            temperature=0.7,
        )

        return response.choices[0].message.content.strip()
    except Exception:
        return local_fallback(message)
