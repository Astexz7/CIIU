import csv  # biblioteca para gravar arquivos .csv (planilhas)
from datetime import datetime

from usuarios import STATUS_POSSIVEIS  # lista dos status, para mostrar também os que têm zero

FORMATO = "%d/%m/%Y %H:%M"  # mesmo formato de data usado nas solicitações
ARQUIVO_CSV = "relatorio.csv"  # nome do arquivo exportado


def ler_data(texto):  # texto da data → data de verdade; None se for inválido ou vazio
    try:
        return datetime.strptime(texto, FORMATO)
    except (ValueError, TypeError):
        return None


def contar_por_status(solicitacoes):  # dicionário status → quantidade
    contagem = {status: 0 for status in STATUS_POSSIVEIS}
    for s in solicitacoes:
        contagem[s.status] = contagem.get(s.status, 0) + 1
    return contagem


def contar_por_local(solicitacoes):  # dicionário local → quantidade
    contagem = {}
    for s in solicitacoes:
        local = s.local.strip().title()  # "biblioteca " e "Biblioteca" contam como o mesmo local
        contagem[local] = contagem.get(local, 0) + 1
    return contagem


def dias_para_resolver(s):  # dias entre a criação e a conclusão; None se não foi concluída
    if s.status != "Concluída":
        return None
    criada = ler_data(s.data)
    for h in reversed(s.historico):  # da mudança mais recente para a mais antiga
        if h["para"] == "Concluída":
            fim = ler_data(h["data"])
            if criada and fim and fim >= criada:
                return (fim - criada).total_seconds() / 86400  # 86400 segundos = 1 dia
            return None
    return None


def tempo_medio(solicitacoes):  # média de dias das concluídas; None se não houver nenhuma
    tempos = [d for d in (dias_para_resolver(s) for s in solicitacoes) if d is not None]
    if not tempos:
        return None
    return sum(tempos) / len(tempos)


def proteger(texto):  # evita que o Excel trate um texto como fórmula (começa com = + - @)
    texto = str(texto)
    return "'" + texto if texto.startswith(("=", "+", "-", "@")) else texto


def exportar_csv(solicitacoes, caminho=ARQUIVO_CSV):  # grava uma linha por solicitação
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:  # utf-8-sig: o Excel lê os acentos
        escritor = csv.writer(arquivo, delimiter=";")  # ponto e vírgula, como o Excel em português espera
        escritor.writerow(["id", "natureza", "titulo", "local", "status", "data", "prioridade",
                           "apoios", "atrasada", "dias_para_resolver"])
        for s in solicitacoes:
            dias = dias_para_resolver(s)
            escritor.writerow([s.id, s.natureza, proteger(s.titulo), proteger(s.local), s.status, s.data,
                               s.calcular_prioridade(), len(s.apoiadores),
                               "Sim" if s.esta_atrasada() else "Não",
                               "" if dias is None else f"{dias:.1f}"])
    return caminho


def mostrar_relatorio(solicitacoes):  # tela do relatório (opção do administrador)
    if not solicitacoes:
        print("Nenhuma solicitação para o relatório.")
        return

    print("\n===== RELATÓRIO =====")
    print(f"Total de solicitações: {len(solicitacoes)}")

    print("\nPor status:")
    for status, qtd in contar_por_status(solicitacoes).items():
        print(f"  {status}: {qtd}")

    print("\nPor local:")
    ordenados = sorted(contar_por_local(solicitacoes).items(), key=lambda item: item[1], reverse=True)
    for local, qtd in ordenados:  # locais com mais solicitações primeiro
        print(f"  {local}: {qtd}")

    atrasadas = sum(1 for s in solicitacoes if s.esta_atrasada())
    print(f"\nAtrasadas: {atrasadas}")

    media = tempo_medio(solicitacoes)
    if media is None:
        print("Tempo médio de resolução: ainda não há solicitações concluídas")
    else:
        print(f"Tempo médio de resolução: {media:.1f} dia(s)")

    if input("\nExportar para CSV? (s/n): ").strip().lower() == "s":
        print(f"Arquivo gerado: {exportar_csv(solicitacoes)}")