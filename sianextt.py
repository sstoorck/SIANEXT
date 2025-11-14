import json
import os
import shutil
from datetime import datetime

ARQUIVO_DADOS = "dados.json"
PASTA_ARQUIVOS = "arquivos"

def ler():
    try:
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {
            "usuarios": {},
            "aulas": {},
            "presencas": {},
            "notas": {},
            "atividades_prof": {},
            "atividades_enviadas": []
        }

def salvar(dados):
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def hoje():
    return datetime.now().strftime("%d/%m/%Y")

def mostrar_lgpd():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\n===== LGPD - Lei Geral de Proteção de Dados =====\n")
    print("Este sistema armazena apenas informações básicas, como nome, RA, CPF, turma e notas.")
    print("Os dados são utilizados exclusivamente para fins acadêmicos, locais e didáticos.")
    print("Não há transmissão a terceiros e todas as informações ficam salvas apenas no arquivo local.")
    print("Conforme a Lei nº 13.709/2018 (LGPD), o usuário pode solicitar a exclusão dos seus dados.\n")
    input("Pressione Enter para voltar ao menu principal...")

def cadastro():
    d = ler()
    print("\n--- CADASTRO ---")
    tipo = input("1. Aluno  2. Professor\nEscolha: ").strip()

    if tipo == "1":
        nome = input("Nome: ").strip()
        ra = input("RA: ").strip()
        turma = input("Turma: ").strip()
        senha = input("Senha: ").strip()
        if ra in d["usuarios"]:
            print("RA já cadastrado.")
        else:
            d["usuarios"][ra] = {"tipo": "aluno", "nome": nome, "ra": ra, "turma": turma, "senha": senha}
            salvar(d)
            print("Aluno cadastrado com sucesso.")
    elif tipo == "2":
        nome = input("Nome: ").strip()
        cpf = input("CPF: ").strip()
        senha = input("Senha: ").strip()
        if cpf in d["usuarios"]:
            print("CPF já cadastrado.")
        else:
            d["usuarios"][cpf] = {"tipo": "prof", "nome": nome, "cpf": cpf, "senha": senha}
            salvar(d)
            print("Professor cadastrado com sucesso.")
    else:
        print("Opção inválida.")
    input("\nPressione Enter para voltar...")


def login():
    d = ler()
    print("\n--- LOGIN ---")
    tipo = input("1. Aluno  2. Professor\nEscolha: ").strip()
    if tipo == "1":
        user_id = input("RA: ").strip()
    elif tipo == "2":
        user_id = input("CPF: ").strip()
    else:
        print("Opção inválida.")
        input("\nPressione Enter para voltar...")
        return

    senha = input("Senha: ").strip()
    user = d["usuarios"].get(user_id)

    if not user or user.get("senha") != senha:
        print("Credenciais inválidas.")
        input("\nPressione Enter para voltar...")
        return

    return user

def chave_aula(turma, aula):
    return f"{turma}_{aula['data']}_{aula['conteudo']}"

def postar_aula(prof):
    d = ler()
    print("\n--- POSTAR AULA ---")
    turma = input("Turma: ").strip()
    materia = input("Matéria: ").strip()
    conteudo = input("Conteúdo: ").strip()
    aula = {"data": hoje(), "materia": materia, "conteudo": conteudo}

    d["aulas"].setdefault(turma, []).append(aula)
    salvar(d)
    print("Aula postada com sucesso.")
    input("\nPressione Enter para voltar...")

def ver_aulas(aluno):
    d = ler()
    turma = aluno["turma"]
    aulas = d["aulas"].get(turma, [])
    print(f"\n--- AULAS DA TURMA {turma} ---")
    if not aulas:
        print("Nenhuma aula cadastrada.")
    else:
        for a in aulas:
            print(f"{a['data']} | {a['materia']} - {a['conteudo']}")
    input("\nPressione Enter para voltar...")

def reg_pres(aluno, aula):
    d = ler()
    ra = aluno["ra"]
    chave = chave_aula(aluno["turma"], aula)
    d["presencas"].setdefault(ra, {})
    d["presencas"][ra][chave] = {"data": aula["data"], "conteudo": aula["conteudo"], "status": "presente"}
    salvar(d)

def escolher_aula_por_turma(turma):
    d = ler()
    aulas = d["aulas"].get(turma, [])
    if not aulas:
        print("Nenhuma aula cadastrada.")
        input("\nPressione Enter para voltar...")
        return None
    for i, a in enumerate(aulas, 1):
        print(f"{i}. {a['data']} | {a['materia']} - {a['conteudo']}")
    esc = input("Escolha o número da aula: ").strip()
    try:
        return aulas[int(esc) - 1]
    except:
        print("Opção inválida.")
        input("\nPressione Enter para voltar...")
        return None

def marcar_presenca(aluno):
    print("\n--- REGISTRAR PRESENÇA ---")
    aula = escolher_aula_por_turma(aluno["turma"])
    if not aula:
        return
    if aula["data"] != hoje():
        print("Presença só pode ser registrada no dia da aula.")
    else:
        reg_pres(aluno, aula)
        print("Presença registrada com sucesso.")
    input("\nPressione Enter para voltar...")

def diario_aluno(aluno):
    d = ler()
    turma = aluno["turma"]
    aulas = d["aulas"].get(turma, [])
    presencas = d["presencas"].get(aluno["ra"], {})
    notas = d["notas"].get(aluno["ra"], {})

    total_pres = sum(1 for a in aulas if chave_aula(turma, a) in presencas)
    total_faltas = len(aulas) - total_pres

    print("\n--- DIÁRIO DO ALUNO ---")
    print(f"Presenças: {total_pres} | Faltas: {total_faltas}")
    print("\nNotas:")
    if notas:
        for materia, nota in notas.items():
            print(f"- {materia}: {nota}")
    else:
        print("Nenhuma nota lançada.")
    input("\nPressione Enter para voltar...")

def diario_prof(prof):
    d = ler()
    turma = input("Turma: ").strip()
    aulas = d["aulas"].get(turma, [])
    alunos = [u for u in d["usuarios"].values() if u.get("tipo") == "aluno" and u.get("turma") == turma]
    print(f"\n--- DIÁRIO (PRESENÇAS, FALTAS E NOTAS) ({turma}) ---")
    for aluno in alunos:
        pres = d["presencas"].get(aluno["ra"], {})
        total_pres = sum(1 for a in aulas if chave_aula(turma, a) in pres)
        total_faltas = len(aulas) - total_pres
        notas_aluno = d["notas"].get(aluno["ra"], {})
        if notas_aluno:
            notas_str = "; ".join([f"{materia}: {nota}" for materia, nota in notas_aluno.items()])
        else:
            notas_str = "Sem notas"
        print(f"{aluno['nome']} ({aluno['ra']}) - Presenças: {total_pres} | Faltas: {total_faltas} | Notas: {notas_str}")
    input("\nPressione Enter para voltar...")

def lancar_notas_prof():
    d = ler()
    print("\n--- LANÇAR NOTA ---")
    ra = input("RA do aluno: ").strip()
    if ra not in d["usuarios"]:
        print("RA não encontrado.")
        input("\nPressione Enter para voltar...")
        return
    materia = input("Matéria: ").strip()
    nota = input("Nota: ").strip()
    d["notas"].setdefault(ra, {})
    d["notas"][ra][materia] = nota
    salvar(d)
    print("Nota lançada com sucesso.")
    input("\nPressione Enter para voltar...")

def escolher_atividade_por_turma(turma):
    d = ler()
    atividades = d["atividades_prof"].get(turma, [])
    if not atividades:
        print("Nenhuma atividade postada.")
        input("\nPressione Enter para voltar...")
        return None
    for i, a in enumerate(atividades, 1):
        tipo_display = a.get("tipo_entrega", "texto")
        if tipo_display == "arquivo":
            tipo_display = "Arquivo"
        else:
            tipo_display = "Escrita"
        print(f"{i}. {a['data']} | {a['nome']} - {a['descricao']} [Tipo: {tipo_display}]")
    esc = input("Escolha o número da atividade: ").strip()
    try:
        return atividades[int(esc) - 1]
    except:
        print("Opção inválida.")
        input("\nPressione Enter para voltar...")
        return None

def enviar_atividade_aluno(aluno):
    d = ler()
    print("\n--- ENVIAR ATIVIDADE ---")
    atividade = escolher_atividade_por_turma(aluno["turma"])
    if not atividade:
        return
    
    tipo_entrega = atividade.get("tipo_entrega", "texto")
    os.makedirs(PASTA_ARQUIVOS, exist_ok=True)

    if tipo_entrega == "arquivo":
        caminho = input("Caminho do arquivo: ").strip()
        if not os.path.exists(caminho):
            print("Arquivo não encontrado.")
            input("\nPressione Enter para voltar...")
            return
        else:
            destino = os.path.join(PASTA_ARQUIVOS, f"{aluno['ra']}_{atividade['nome']}_{os.path.basename(caminho)}")
            shutil.copy(caminho, destino)
            d["atividades_enviadas"].append({
                "ra": aluno["ra"], 
                "nome_aluno": aluno["nome"],
                "turma": aluno["turma"], 
                "tipo": "arquivo",
                "atividade_nome": atividade["nome"],
                "arquivo": destino, 
                "data": hoje()
            })
            salvar(d)
            print("Arquivo enviado com sucesso.")
    elif tipo_entrega == "texto":
        texto = input("Escreva sua atividade: ").strip()
        d["atividades_enviadas"].append({
            "ra": aluno["ra"],
            "nome_aluno": aluno["nome"],
            "turma": aluno["turma"], 
            "tipo": "texto",
            "atividade_nome": atividade["nome"],
            "texto": texto, 
            "data": hoje()
        })
        salvar(d)
        print("Atividade enviada com sucesso.")
    else:
        print("Tipo de entrega inválido.")
    input("\nPressione Enter para voltar...")

def enviar_atividade_prof():
    d = ler()
    print("\n--- POSTAR ATIVIDADE ---")
    turma = input("Turma: ").strip()
    nome = input("Nome da atividade: ").strip()
    descricao = input("Descrição: ").strip()
    print("Tipo de entrega:")
    print("1. Atividade escrita (texto)")
    print("2. Atividade em arquivo")
    tipo_entrega = input("Escolha: ").strip()
    if tipo_entrega == "1":
        tipo = "texto"
    elif tipo_entrega == "2":
        tipo = "arquivo"
    else:
        print("Opção inválida. Usando tipo 'texto' por padrão.")
        tipo = "texto"
    d["atividades_prof"].setdefault(turma, []).append({
        "nome": nome, "descricao": descricao, "data": hoje(), "tipo_entrega": tipo
    })
    salvar(d)
    print("Atividade postada com sucesso.")
    input("\nPressione Enter para voltar...")

def ver_atividades_para_aluno(aluno):
    d = ler()
    turma = aluno["turma"]
    atividades = d["atividades_prof"].get(turma, [])
    print(f"\n--- ATIVIDADES DA TURMA {turma} ---")
    if not atividades:
        print("Nenhuma atividade postada.")
    else:
        for i, a in enumerate(atividades, 1):
            tipo_display = a.get("tipo_entrega", "texto")
            if tipo_display == "arquivo":
                tipo_display = "Arquivo"
            else:
                tipo_display = "Escrita"
            print(f"{i}. {a['data']} | {a['nome']} - {a['descricao']} [Tipo: {tipo_display}]")
    input("\nPressione Enter para voltar...")

def menu_aluno(u):
    while True:
        print(f"\n--- MENU ALUNO ({u['nome']}) ---")
        op = input(
            "1. Ver aulas\n2. Ver atividades\n3. Enviar atividade\n4. Registrar presença\n5. Diário\n6. Voltar\nEscolha: "
        ).strip()
        if op == "1": ver_aulas(u)
        elif op == "2": ver_atividades_para_aluno(u)
        elif op == "3": enviar_atividade_aluno(u)
        elif op == "4": marcar_presenca(u)
        elif op == "5": diario_aluno(u)
        elif op == "6": break

def ver_arquivos_enviados_prof():
    d = ler()
    print("\n--- ARQUIVOS ENVIADOS PELOS ALUNOS ---")
    turma = input("Turma: ").strip()
    atividades_enviadas = [a for a in d["atividades_enviadas"] if a.get("turma") == turma and a.get("tipo") == "arquivo"]
    
    if not atividades_enviadas:
        print("Nenhum arquivo enviado para esta turma.")
        input("\nPressione Enter para voltar...")
        return
    
    print(f"\nArquivos enviados da turma {turma}:")
    for i, envio in enumerate(atividades_enviadas, 1):
        nome_aluno = envio.get("nome_aluno", "N/A")
        atividade_nome = envio.get("atividade_nome", "N/A")
        arquivo = envio.get("arquivo", "")
        data = envio.get("data", "N/A")
        print(f"{i}. {nome_aluno} ({envio['ra']}) - Atividade: {atividade_nome}")
        print(f"   Arquivo: {arquivo} | Data: {data}")
    
    print("\nOpções:")
    print("1. Baixar arquivo")
    print("2. Voltar")
    op = input("Escolha: ").strip()
    
    if op == "1":
        num = input("Número do arquivo para baixar: ").strip()
        try:
            idx = int(num) - 1
            if 0 <= idx < len(atividades_enviadas):
                arquivo_origem = atividades_enviadas[idx].get("arquivo")
                if arquivo_origem and os.path.exists(arquivo_origem):
                    destino_download = input("Caminho de destino para salvar (ou Enter para usar o nome original): ").strip()
                    if not destino_download:
                        destino_download = os.path.basename(arquivo_origem)
                    try:
                        shutil.copy(arquivo_origem, destino_download)
                        print(f"Arquivo copiado para: {destino_download}")
                    except Exception as e:
                        print(f"Erro ao copiar arquivo: {e}")
                else:
                    print("Arquivo não encontrado.")
            else:
                print("Número inválido.")
        except:
            print("Número inválido.")
    
    input("\nPressione Enter para voltar...")

def ver_atividades_texto_enviadas_prof():
    d = ler()
    print("\n--- ATIVIDADES DE TEXTO ENVIADAS PELOS ALUNOS ---")
    turma = input("Turma: ").strip()
    atividades_enviadas = [a for a in d["atividades_enviadas"] if a.get("turma") == turma and a.get("tipo") == "texto"]
    
    if not atividades_enviadas:
        print("Nenhuma atividade de texto enviada para esta turma.")
        input("\nPressione Enter para voltar...")
        return
    
    print(f"\nAtividades de texto enviadas da turma {turma}:")
    for i, envio in enumerate(atividades_enviadas, 1):
        nome_aluno = envio.get("nome_aluno", "N/A")
        atividade_nome = envio.get("atividade_nome", "N/A")
        texto = envio.get("texto", "")
        data = envio.get("data", "N/A")
        print(f"\n{i}. {nome_aluno} ({envio['ra']}) - Atividade: {atividade_nome} | Data: {data}")
        print(f"   Texto: {texto[:100]}{'...' if len(texto) > 100 else ''}")
    
    print("\nDeseja ver o texto completo de alguma atividade?")
    num = input("Digite o número (ou Enter para voltar): ").strip()
    if num:
        try:
            idx = int(num) - 1
            if 0 <= idx < len(atividades_enviadas):
                print(f"\n--- TEXTO COMPLETO ---")
                print(f"Aluno: {atividades_enviadas[idx].get('nome_aluno', 'N/A')} ({atividades_enviadas[idx]['ra']})")
                print(f"Atividade: {atividades_enviadas[idx].get('atividade_nome', 'N/A')}")
                print(f"Data: {atividades_enviadas[idx].get('data', 'N/A')}")
                print(f"\nTexto:\n{atividades_enviadas[idx].get('texto', '')}")
            else:
                print("Número inválido.")
        except:
            print("Número inválido.")
    
    input("\nPressione Enter para voltar...")

def menu_prof(u):
    while True:
        print(f"\n--- MENU PROFESSOR ({u['nome']}) ---")
        op = input(
            "1. Postar aula\n2. Diário (presenças, faltas e notas)\n3. Postar atividade\n4. Lançar nota\n5. Ver/Baixar arquivos enviados\n6. Ver atividades de texto enviadas\n7. Voltar\nEscolha: "
        ).strip()
        if op == "1": postar_aula(u)
        elif op == "2": diario_prof(u)
        elif op == "3": enviar_atividade_prof()
        elif op == "4": lancar_notas_prof()
        elif op == "5": ver_arquivos_enviados_prof()
        elif op == "6": ver_atividades_texto_enviadas_prof()
        elif op == "7": break

def main():
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("\n=== SISTEMA ACADÊMICO SIA NEXT ===")
        op = input(
            "1. Cadastro\n2. Login\n3. LGPD\n4. Sair\nEscolha: "
        ).strip()
        if op == "1":
            cadastro()
        elif op == "2":
            u = login()
            if not u:
                continue
            if u["tipo"] == "aluno":
                menu_aluno(u)
            else:
                menu_prof(u)
        elif op == "3":
            mostrar_lgpd()
        elif op == "4":
            break
        else:
            print("Opção inválida.")
            input("\nPressione Enter para voltar...")


if __name__ == "__main__":
    main()