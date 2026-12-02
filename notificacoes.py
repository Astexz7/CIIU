from datetime import datetime

FORMATO = "%d/%m/%Y %H:%M"  # mesmo formato de data usado nas solicitações


def converter_data(texto):  # texto da data → data de verdade; None se for inválido ou vazio
    try:
        return datetime.strptime(texto, FORMATO)
    except (ValueError, TypeError):
        return None


def eh_novo(texto_data, desde):  # True se a data é depois da última vez que o aluno viu as novidades
    data = converter_data(texto_data)
    if data is None:
        return False
    return desde is None or data > desde


def buscar_novidades(solicitacoes, email, desde):  # lista de textos com o que mudou nas solicitações do aluno
    novidades = []
    for s in solicitacoes:
        if s.autor != email:  # só as solicitações criadas por ele
            continue
        for h in s.historico:  # mudanças de status
            if h.get("por") != email and eh_novo(h["data"], desde):  # ignora o que o próprio aluno fez
                novidades.append(f"#{s.id} {s.titulo}: status mudou de {h['de']} para {h['para']} ({h['data']})")
        for c in s.comentarios:  # comentários de outras pessoas
            if c["autor"] != email and eh_novo(c["data"], desde):
                novidades.append(f"#{s.id} {s.titulo}: novo comentário de {c['autor']} ({c['data']})")
    return novidades


def mostrar_notificacoes(usuario, solicitacoes):  # chamada logo depois do login
    desde = converter_data(usuario.ultima_vista)
    novidades = buscar_novidades(solicitacoes, usuario.email, desde)
    if novidades:
        print(f"\nVocê tem {len(novidades)} novidade(s) nas suas solicitações:")
        for texto in novidades:
            print(f"  - {texto}")
        input("\nPressione ENTER para continuar...")
    usuario.ultima_vista = datetime.now().strftime(FORMATO)  # marca como visto
    return True  # a data mudou, então o menu salva