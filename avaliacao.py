from datetime import datetime


def pedir_nota():  # repete até o aluno digitar um número de 1 a 5
    while True:
        nota = input('Nota de 1 a 5: ').strip()
        if nota.isdigit() and 1 <= int(nota) <= 5:
            return int(nota)
        print('Nota inválida. Digite um número de 1 a 5.')


def reabrir(solicitacao, email):  # o problema não foi resolvido: volta para Pendente
    solicitacao.historico.append({  # fica registrado, como as mudanças do administrador
        "de": solicitacao.status,
        "para": "Pendente",
        "por": email,
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
    })
    solicitacao.status = "Pendente"
    solicitacao.avaliacao = None  # a nota antiga não vale mais


def avaliar_solucao(solicitacoes, usuario_logado):  # o autor dá nota ou reabre uma solicitação concluída
    minhas = [s for s in solicitacoes if s.autor == usuario_logado and s.status == "Concluída"]
    if not minhas:
        print('Você não tem solicitações concluídas.')
        return False

    print('\nSuas solicitações concluídas:')
    for i, s in enumerate(minhas, start=1):
        nota = f"{s.avaliacao}/5" if s.avaliacao is not None else "sem nota"
        print(f"[{i}] #{s.id} {s.titulo} ({s.local}) - {nota}")

    escolha = input('\nEscolha o número da solicitação: ').strip()
    if not (escolha.isdigit() and 1 <= int(escolha) <= len(minhas)):
        print('Número inválido.')
        return False

    s = minhas[int(escolha) - 1]
    if s.avaliacao is not None:  # uma avaliação por solicitação
        print(f'Você já avaliou esta solicitação (nota {s.avaliacao}).')
        return False

    print('[1] Dar nota à solução | [2] Reabrir (o problema não foi resolvido)')
    opcao = input('O que deseja fazer? ').strip()
    if opcao == '1':
        s.avaliacao = pedir_nota()
        print(f'Nota {s.avaliacao} registrada. Obrigado!')
        return True  # avisa o menu para salvar
    if opcao == '2':
        reabrir(s, usuario_logado)
        print('Solicitação reaberta: voltou para Pendente.')
        return True
    print('Opção inválida.')
    return False