import time
import keyboard
import pyautogui
import pyperclip
import re
import pytesseract
import tkinter as tk
import threading

# Avisa ao Python onde o Tesseract foi instalado no Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extrair_dados_texto(texto_bruto):
    dados = {
        "nome": "",
        "nascimento": "",
        "convenio": "",
        "plano": "",
        "telefone": ""
    }

    match_nome = re.search(r"Nome completo:\s*(.*?)\s*Data de nascimento:", texto_bruto, re.IGNORECASE | re.DOTALL)
    if match_nome:
        dados["nome"] = match_nome.group(1).strip()

    match_nasc = re.search(r"Data de nascimento:\s*(.*?)\s*Convênio:", texto_bruto, re.IGNORECASE | re.DOTALL)
    if match_nasc:
        dados["nascimento"] = match_nasc.group(1).strip()

    match_conv = re.search(r"Convênio:\s*(.*?)\s*Médico:", texto_bruto, re.IGNORECASE | re.DOTALL)
    
    # LÓGICA DO HGU, UNIMED E PARTICULAR
    texto_upper = texto_bruto.upper()
    if "HGU" in texto_upper:
        dados["convenio"] = "HGU SAUDE"
        dados["plano"] = "UNICO"
    elif "UNIMED" in texto_upper:
        dados["convenio"] = "UNIMED"
        dados["plano"] = "REGIONAL"
    else:
        if match_conv:
            convenio_bruto = match_conv.group(1).strip().upper()
            
            # Limpa pontuações para não bugar se o paciente digitar "N." ou "Não,"
            check_limpo = re.sub(r"[\.\,\;\-]*", "", convenio_bruto).strip()
            
            # Checa variações de negativa ou a palavra particular
            if check_limpo in ["N", "NÃO", "NAO", "NÃO TENHO", "NAO TENHO"] or "PARTICULAR" in check_limpo:
                dados["convenio"] = "PARTICULAR"
                dados["plano"] = "PARTICULAR"
            else:
                convenio_limpo = re.sub(r"^(SIM|NÃO|NAO)[\.\,\s\-]*", "", convenio_bruto, flags=re.IGNORECASE)
                dados["convenio"] = convenio_limpo.strip()

    match_tel = re.search(r"Telefone para contato:\s*(.*)", texto_bruto, re.IGNORECASE | re.DOTALL)
    if match_tel:
        dados["telefone"] = match_tel.group(1).strip()

    return dados

def formatar_data(data_bruta):
    numeros = ''.join(filter(str.isdigit, str(data_bruta)))
    if len(numeros) == 8:
        return numeros
    if len(numeros) == 6:
        dia = numeros[:2]
        mes = numeros[2:4]
        ano = int(numeros[4:])
        ano_completo = f"19{ano}" if ano > 30 else f"20{ano:02d}"
        return f"{dia}{mes}{ano_completo}"
    return numeros

def limpar_telefone(numero):
    numero_limpo = ''.join(filter(str.isdigit, str(numero)))
    if numero_limpo.startswith('55') and len(numero_limpo) in [12, 13]:
        numero_limpo = numero_limpo[2:]
    if len(numero_limpo) == 10:
        numero_limpo = numero_limpo[:2] + '9' + numero_limpo[2:]
    return numero_limpo

def colar_texto(texto):
    if texto:
        pyperclip.copy(str(texto))
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.1)

def ler_regiao_tela(x, y, largura, altura):
    imagem_regiao = pyautogui.screenshot(region=(x, y, largura, altura))
    texto = pytesseract.image_to_string(imagem_regiao, config='--psm 7').strip()
    return texto

def automacao_agendamento():
    print("\n[ Lendo texto do chat... ]")
    texto_copiado = pyperclip.paste()

    dados = extrair_dados_texto(texto_copiado)
    telefone_formatado = limpar_telefone(dados.get("telefone", ""))
    nascimento_formatado = formatar_data(dados.get("nascimento", ""))
    nome_completo = dados.get("nome", "")
    
    if len(nascimento_formatado) == 8:
        nascimento_com_barras = f"{nascimento_formatado[:2]}/{nascimento_formatado[2:4]}/{nascimento_formatado[4:]}"
    else:
        nascimento_com_barras = nascimento_formatado

    primeiro_nome = nome_completo.split()[0].upper() if nome_completo else ""
    
    print(f"Dados OK -> Paciente: {primeiro_nome} | Nasc: {nascimento_formatado}")

    time.sleep(0.2) 
    print("[ Injetando dados no SISAC... ]")
    
    # 0. Campo ORIGEM
    pyautogui.write("WhatsApp", interval=0.01)
    time.sleep(0.1)
    pyautogui.press("enter") 
    
    pyautogui.write(nascimento_com_barras, interval=0.02)
    time.sleep(0.1)
    pyautogui.press("enter")
    
    print("[*] Pesquisando paciente no sistema...")
    time.sleep(1.2) 
    
    x_base = 473
    y_base = 175
    largura = 193
    altura = 19
    offset_y = 22 
    
    encontrou_paciente = False
    linhas_para_descer = 0

    for i in range(5):
        y_atual = y_base + (i * offset_y)
        texto_lido_tabela = ler_regiao_tela(x_base, y_atual, largura, altura).upper()
        
        if not texto_lido_tabela.strip():
            break
            
        print(f"  -> Lendo Linha {i+1}: '{texto_lido_tabela}'")
        
        if primeiro_nome and primeiro_nome in texto_lido_tabela:
            encontrou_paciente = True
            linhas_para_descer = i
            break
    
    if encontrou_paciente:
        print(f"[!] Ficha encontrada na linha {linhas_para_descer + 1}. Selecionando...")
        for _ in range(linhas_para_descer):
            pyautogui.press("down")
            time.sleep(0.05)
            
        pyautogui.press("enter") 
        time.sleep(1.0) 
        
        pyautogui.press("tab", presses=11, interval=0.05)
        
        colar_texto(telefone_formatado)      
        pyautogui.press("tab")               
        time.sleep(0.05)                     
        colar_texto(telefone_formatado)      
        print("[ Atualização de telefone finalizada! ]")
        
    else:
        print("[*] Ficha inexistente ou divergente. Criando nova...")
        pyautogui.press("esc") 
        time.sleep(0.3)
        
        pyautogui.hotkey('ctrl', 'a')
        pyautogui.press('backspace')
        
        colar_texto(nome_completo)
        pyautogui.press("tab", presses=2, interval=0.05)
        
        pyautogui.write(nascimento_formatado, interval=0.02)
        pyautogui.press("tab", presses=3, interval=0.05)
        
        pyautogui.write(dados.get("convenio", ""), interval=0.02)
        time.sleep(0.1)
        pyautogui.press("enter")
        
        plano = dados.get("plano", "")
        if plano:
            pyautogui.write(plano, interval=0.02)
            time.sleep(0.1)
        
        pyautogui.press("enter") 
        pyautogui.press("tab", presses=5, interval=0.05) 
        
        colar_texto(telefone_formatado)      
        pyautogui.press("tab")               
        time.sleep(0.05)                     
        colar_texto(telefone_formatado)      
        print("[ Preenchimento de nova ficha finalizado no SISAC! ]")

    print("[ Lendo Data e Hora da tela com Tesseract... ]")
    
    regiao_data = (385, 413, 150, 20)  
    regiao_hora = (661, 413, 105, 20)  
    
    data_bruta = ler_regiao_tela(*regiao_data)
    hora_agendamento = ler_regiao_tela(*regiao_hora)
    
    data_limpa = ''.join(c for c in data_bruta if c.isdigit() or c == '/')
    hora_limpa = ''.join(c for c in hora_agendamento if c.isdigit() or c == ':')

    data_curta = data_limpa[:5] if len(data_limpa) >= 5 else data_limpa

    if data_curta and hora_limpa:
        mensagem_final = f"Data mais próxima dia {data_curta} às {hora_limpa}, podemos agendar?"
        pyperclip.copy(mensagem_final)
        print("\n>>> SUCESSO! A mensagem está no Ctrl+C. Pode colar no Alô Chat! <<<")
        print(f"Mensagem gerada: '{mensagem_final}'")
    else:
        print("\n[!] Aviso: O OCR não conseguiu identificar os números na região especificada.")


# ========================================================
# CLASSE DA INTERFACE GRÁFICA (GUI)
# ========================================================
class RoboApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Robô SISAC - Agendamento Automático")
        self.root.geometry("380x420")
        self.root.configure(bg="#1e1e1e") # Fundo escuro moderno
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True) # Mantém a janela sempre por cima

        self.robo_ativo = False

        # --- Título ---
        self.lbl_titulo = tk.Label(root, text="Automação Clínica", font=("Segoe UI", 16, "bold"), bg="#1e1e1e", fg="#ffffff")
        self.lbl_titulo.pack(pady=(20, 5))

        # --- Bonequinho (Emoji) ---
        self.lbl_boneco = tk.Label(root, text="😴", font=("Segoe UI Emoji", 65), bg="#1e1e1e")
        self.lbl_boneco.pack(pady=10)

        # --- Status ---
        self.lbl_status = tk.Label(root, text="ROBÔ DESLIGADO", font=("Segoe UI", 12, "bold"), bg="#1e1e1e", fg="#ff4c4c")
        self.lbl_status.pack(pady=5)

        # --- Botão Liga/Desliga ---
        self.btn_toggle = tk.Button(
            root, text="LIGAR ROBÔ", font=("Segoe UI", 12, "bold"), 
            bg="#4caf50", fg="white", activebackground="#45a049", activeforeground="white",
            relief="flat", width=20, height=2, cursor="hand2", command=self.toggle_robo
        )
        self.btn_toggle.pack(pady=20)

        # --- Dica de Atalho ---
        self.lbl_dica = tk.Label(
            root, text="Atalho de preenchimento:\nCTRL + SHIFT + ESPAÇO", 
            font=("Segoe UI", 10), bg="#1e1e1e", fg="#aaaaaa", justify="center"
        )
        self.lbl_dica.pack(side="bottom", pady=25)

        # Registra o atalho do teclado passando a função que checa se o botão está ativado
        keyboard.add_hotkey("ctrl+shift+space", self.executar_se_ativo)

    def toggle_robo(self):
        self.robo_ativo = not self.robo_ativo
        if self.robo_ativo:
            self.lbl_boneco.config(text="🤖")
            self.lbl_status.config(text="ROBÔ VIGIANDO A TELA!", fg="#4caf50")
            self.btn_toggle.config(text="DESLIGAR ROBÔ", bg="#ff4c4c", activebackground="#e53935")
        else:
            self.lbl_boneco.config(text="😴")
            self.lbl_status.config(text="ROBÔ DESLIGADO", fg="#ff4c4c")
            self.btn_toggle.config(text="LIGAR ROBÔ", bg="#4caf50", activebackground="#45a049")

    def executar_se_ativo(self):
        # O robô só avança se o botão na interface estiver verde (LIGADO)
        if self.robo_ativo:
            # Roda a automação em uma thread separada para não travar/congelar a interface gráfica
            threading.Thread(target=automacao_agendamento).start()

# ========================================================
# INICIALIZAÇÃO DO PROGRAMA
# ========================================================
if __name__ == "__main__":
    janela = tk.Tk()
    app = RoboApp(janela)
    janela.mainloop()