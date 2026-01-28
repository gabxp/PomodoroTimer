import tkinter as tk
import customtkinter as ctk
import os
import pygame
import sys

#configurações das cores
COR_FUNDO = "#E5B3E2"
MAGENTA = "#7C2774"
DARK_MAGENTA = "#591C53"
VERY_DARK_MAGENTA = "#361133"
FONTE = "Courier"
ctk.set_appearance_mode("light")

#configurações do tempo em segundos
TEMPO_TRABALHO = 25 * 60
TEMPO_PAUSA_CURTA = 5 * 60
TEMPO_PAUSA_LONGA = 15 * 60

#configurações globais
timer = None
execucao = 0
tempo_restante = None
timer_rodando = False

#configurações do pygame para tocar sons
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

#caminhos dos arquivos de áudio
def recurso_caminho(relativo):
    """ Retorna o caminho absoluto para o recurso, funciona em dev e no PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relativo)

som_fase = recurso_caminho(os.path.join("assets", "alarm-clock.mp3"))
som_start = recurso_caminho(os.path.join("assets", "gba_start.mp3"))
som_vitoria = recurso_caminho(os.path.join("assets", "kirbys-victory-dance.mp3"))

#caminho do ícone da aplicação
caminho_icone = recurso_caminho(os.path.join("assets", "bunny.ico"))

#funções do pomodoro
def tocar_audio(caminho):
    pygame.mixer.stop()
    pygame.mixer.Sound(caminho).play()

def iniciar_timer():
    global execucao

    if execucao == 0:
        tocar_audio(som_start)
        contar_execucoes()

    momento_atual()

def pausar_timer():
    global timer, timer_rodando

    if timer:
        window.after_cancel(timer)
        timer = None

    timer_rodando = False

def desapusar_timer():
    if tempo_restante is not None and not timer_rodando:
        contagem_regressiva(tempo_restante)

def resetar_timer():
    global timer, execucao, tempo_restante, timer_rodando

    if timer:
        window.after_cancel(timer)
        timer = None

    pygame.mixer.stop()

    execucao = 0
    tempo_restante = None
    timer_rodando = False

    canvas.itemconfig(texto_timer, text="25:00")
    label_status.configure(text="Timer", text_color=MAGENTA)
    label_checks.configure(text="")

def pular_timer():
    global timer

    if timer:
        window.after_cancel(timer)

    contar_execucoes()
    momento_atual()

def contar_execucoes():
    global execucao
    execucao += 1

def finalizar_pomodoro():
    global timer

    if timer:
        window.after_cancel(timer)

    tocar_audio(som_vitoria)

    canvas.itemconfig(texto_timer, text="00:00")
    label_status.configure(text="Finalizado!", text_color="#6a3d9a")

def momento_atual():
    global execucao

    label_checks.configure(text="● " * (execucao // 2))

    if execucao >= 9:
        finalizar_pomodoro()
        return

    if execucao > 1:
        tocar_audio(som_fase)

    if execucao % 2 != 0:
        label_status.configure(text="Foco", text_color=MAGENTA)
        contagem_regressiva(TEMPO_TRABALHO)
    elif execucao % 8 == 0:
        label_status.configure(text="Pausa Longa", text_color="#BF3BB8")
        contagem_regressiva(TEMPO_PAUSA_LONGA)
    else:
        label_status.configure(text="Pausa Curta", text_color="#CE69C8")
        contagem_regressiva(TEMPO_PAUSA_CURTA)

def contagem_regressiva(count):
    global timer, tempo_restante, timer_rodando

    tempo_restante = count
    timer_rodando = True

    minutos = count // 60
    segundos = count % 60
    canvas.itemconfig(texto_timer, text=f"{minutos}:{segundos:02}")

    if count > 0:
        timer = window.after(1000, contagem_regressiva, count - 1)
    else:
        timer_rodando = False
        contar_execucoes()
        momento_atual()

def fechar_pomodoro():
    pygame.mixer.stop()
    window.destroy()

#interface gráfica
window = ctk.CTk()
window.title("Pomodoro Timer")

# --- ADICIONE ESTA LINHA AQUI ---
try:
    # Busca o ícone dentro da pasta assets usando o seu "GPS" (recurso_caminho)
    caminho_icone = recurso_caminho(os.path.join("assets", "bunny.ico"))
    window.iconbitmap(caminho_icone)
except Exception as e:
    print(f"Não foi possível carregar o ícone na janela: {e}")
# -------------------------------

window.geometry("500x500")
window.configure(padx=40, pady=40, fg_color=COR_FUNDO)

#elementos da interface
label_status = ctk.CTkLabel(
    window, text="Timer", text_color=MAGENTA, font=(FONTE, 40, "bold")
)
label_status.pack(pady=10)

canvas = tk.Canvas(
    window, width=200, height=130, bg=COR_FUNDO, highlightthickness=0
)
texto_timer = canvas.create_text(
    100, 75, text="25:00", fill="#D982A2", font=(FONTE, 45, "bold")
)
canvas.pack(pady=20)

label_checks = ctk.CTkLabel(
    window, text="", text_color=VERY_DARK_MAGENTA, font=(FONTE, 24, "bold")
)
label_checks.pack(pady=(0, 10))

frame_botoes = ctk.CTkFrame(window, fg_color="transparent")
frame_botoes.pack(pady=20)

#botões da interface
ctk.CTkButton(frame_botoes, text="Iniciar", command=iniciar_timer, width=90,
              fg_color=VERY_DARK_MAGENTA).grid(row=0, column=0, padx=5)

ctk.CTkButton(frame_botoes, text="Pausar", command=pausar_timer, width=90,
              fg_color=VERY_DARK_MAGENTA).grid(row=0, column=1, padx=5)

ctk.CTkButton(frame_botoes, text="Retomar", command=desapusar_timer, width=90,
              fg_color=VERY_DARK_MAGENTA).grid(row=0, column=2, padx=5)

ctk.CTkButton(frame_botoes, text="Pular", command=pular_timer, width=90,
              fg_color="#D883CF").grid(row=1, column=0, padx=5, pady=10)

ctk.CTkButton(frame_botoes, text="Resetar", command=resetar_timer, width=90,
              fg_color=DARK_MAGENTA).grid(row=1, column=1, padx=5, pady=10)

ctk.CTkButton(frame_botoes, text="Fechar", command=fechar_pomodoro, width=90,
              fg_color="#B23A8C").grid(row=1, column=2, padx=5, pady=10)

window.mainloop()
