"""Ferramentas para lidar com o histórico de mensagens."""
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage


def conversa_limpa(
    mensagens: list[AnyMessage],
    limite: int = 10,
) -> list[AnyMessage]:
    """Só perguntas do usuário e respostas finais (sem chamadas de ferramenta).

    As últimas 'limite' mensagens bastam para manter o assunto.
    """
    limpas = [
        m for m in mensagens
        if isinstance(m, HumanMessage)
        or (isinstance(m, AIMessage) and m.content and not m.tool_calls)
    ]
    return limpas[-limite:]

def turno_atual(
    mensagens: list[AnyMessage],
    limite: int = 10,
) -> list[AnyMessage]:
    """Histórico limpo + tudo desde a última pergunta, incluindo ferramentas."""

    ultima = max(
        (i for i, m in enumerate(mensagens) if isinstance(m, HumanMessage)),
        default=0,
    )

    return conversa_limpa(mensagens[:ultima], limite) + list(mensagens[ultima:])
