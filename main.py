import psutil
import json
import os
import time
import keyboard
from winotify import Notification

# ----- CONFIGURAÇÃO -----
ARQUIVO_JOGADOR = 'jogador.json'
ARQUIVO_CONQUISTAS = 'conquistas.json'
ARQUIVO_METAS = 'metas.json'
ICONE = os.path.join(os.path.dirname(__file__), 'Xx_TsundereEnjoyer_xX.ico')  # Caminho seguro

# ----- FUNÇÕES AUXILIARES -----
def toast(titulo: str, texto: str):
    """Exibe notificação."""
    Notification("Conquistas", titulo, texto, ICONE, duration='short').show()

def carregar_json(caminho, default):
    """Carrega JSON com fallback se arquivo não existir ou estiver corrompido."""
    if os.path.exists(caminho):
        try:
            with open(caminho, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, PermissionError):
            return default
    return default

def salvar_json(caminho, dados):
    """Salva dados em JSON."""
    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

def carregar_jogador():
    """Inicializa jogador ou dá boas-vindas se já existir."""
    if os.path.exists(ARQUIVO_JOGADOR):
        with open(ARQUIVO_JOGADOR, 'r', encoding='utf-8') as f:
            dados = json.load(f)
            return dados
    else:
        # Notificação inicial antes do input
        toast("Bem-vindo!", "Vamos criar seu perfil de jogador...")
        nome = input("Insira seu nome: ")
        idade = int(input("Insira sua idade: "))
        dados = {"nome": nome, "idade": idade}
        salvar_json(ARQUIVO_JOGADOR, dados)
        toast(f"Bem-vindo, {nome}!", "É bom ter você por aqui!")
        return dados

def checar_apps():
    """Retorna lista de apps abertos: .py ou .exe."""
    abertos = []
    for proc in psutil.process_iter(['name', 'cmdline']):
        try:
            nome_proc = (proc.info['name'] or '').lower()
            cmdline = proc.info['cmdline'] or []

            # Python
            if nome_proc in ['python.exe', 'pythonw.exe']:
                for arg in cmdline[1:]:
                    if arg.endswith('.py'):
                        abertos.append(arg)
            # Executáveis
            elif nome_proc.endswith('.exe'):
                abertos.append(nome_proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return abertos

def conquista_destravada(nome: str, descricao: str):
    """Exibe toast de conquista destravada."""
    toast(f"Conquista destravada: {nome}", descricao)

# ----- LOOP PRINCIPAL -----
def main():
    # Toast inicial para garantir que notificação funciona
    toast("App de Conquistas", "O programa está iniciando...")

    jogador = carregar_jogador()
    toast(f"Bem-vindo de volta, {jogador['nome']}!", "Que bom que você voltou!")
    progresso = carregar_json(ARQUIVO_CONQUISTAS, {})
    metas = carregar_json(ARQUIVO_METAS, {})

    ja_contados = set()
    toast("Programa rodando", "Não feche o programa. Ele observará seus apps.")

    print("Programa iniciado. Pressione Ctrl+Alt+F5 para sair.")

    while True:
        abertos = checar_apps()
        for p in abertos:
            if p not in ja_contados:
                progresso[p] = progresso.get(p, 0) + 1
                salvar_json(ARQUIVO_CONQUISTAS, progresso)

                # Checar metas e desbloquear conquistas
                if p in metas:
                    for meta in metas[p]:
                        if progresso[p] == meta['count']:
                            conquista_destravada(meta['nome'], meta['descricao'])

                ja_contados.add(p)

        # Limpar ja_contados de processos fechados
        ja_contados = {p for p in ja_contados if p in abertos}

        # Atalho de saída
        if keyboard.is_pressed("ctrl+alt+f5"):
            print("Saindo do programa...")
            toast("App de Conquistas", "Programa encerrado pelo usuário.")
            break

        time.sleep(0.5)

if __name__ == "__main__":
    main()