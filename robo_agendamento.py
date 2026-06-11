import time
import keyboard
import pyautogui
import pyperclip
import re
import pytesseract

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
    
    if "UNIMED" in texto_bruto.upper():
        dados["convenio"] = "UNIMED"
        dados["plano"] = "REGIONAL"
    else:
        if match_conv:
            convenio_bruto = match_conv.group(1).strip().upper()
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
    """Tira print de um pedaço específico da tela e lê o texto offline"""
    imagem_regiao = pyautogui.screenshot(region=(x, y, largura, altura))
    # O --psm 7 avisa ao motor que é apenas uma linha de texto, melhorando a precisão
    texto = pytesseract.image_to_string(imagem_regiao, config='--psm 7').strip()
    return texto

def automacao_agendamento():
    print("\n[ Lendo texto do chat... ]")
    texto_copiado = pyperclip.paste()

    dados = extrair_dados_texto(texto_copiado)
    telefone_formatado = limpar_telefone(dados.get("telefone", ""))
    nascimento_formatado = formatar_data(dados.get("nascimento", ""))
    
    print(f"Dados OK -> Nasc: {nascimento_formatado} | WhatsApp: {telefone_formatado}")

    time.sleep(0.2) 
    print("[ Injetando dados no SISAC... ]")
    
    # 0. Campo ORIGEM
    pyautogui.write("WhatsApp", interval=0.01)
    time.sleep(0.1)
    pyautogui.press("enter") 
    
    # 1. Campo PACIENTE
    colar_texto(dados.get("nome", ""))
    pyautogui.press("tab", presses=2, interval=0.05)
    
    # 2. Campo NASCIMENTO
    pyautogui.write(nascimento_formatado, interval=0.02)
    pyautogui.press("tab", presses=3, interval=0.05)
    
    # 3. Campo CONVÊNIO
    pyautogui.write(dados.get("convenio", ""), interval=0.02)
    time.sleep(0.1)
    pyautogui.press("enter")
    
    # 4. Campo PLANO
    plano = dados.get("plano", "")
    if plano:
        pyautogui.write(plano, interval=0.02)
        time.sleep(0.1)
    
    pyautogui.press("enter") 
    pyautogui.press("tab", presses=5, interval=0.05) 
    
    # 5. Campo WHATSAPP
    colar_texto(telefone_formatado)
    print("[ Preenchimento finalizado no SISAC! ]")

    # ========================================================
    # LENDO A DATA E HORA BLOQUEADOS COM OCR
    # ========================================================
    print("[ Lendo Data e Hora da tela com Tesseract... ]")
    
    # Coordenadas calculadas: (X_inicial, Y_inicial, Largura, Altura)
    regiao_data = (385, 413, 150, 20)  
    regiao_hora = (661, 413, 105, 20)  
    
    data_bruta = ler_regiao_tela(*regiao_data)
    hora_agendamento = ler_regiao_tela(*regiao_hora)
    
    # Limpeza para garantir que o OCR não inclua sujeiras da tela (como bordas lidas como letras)
    data_limpa = ''.join(c for c in data_bruta if c.isdigit() or c == '/')
    hora_limpa = ''.join(c for c in hora_agendamento if c.isdigit() or c == ':')

    # Pega só os 5 primeiros caracteres da data (ex: "12/08/2026" vira "12/08")
    data_curta = data_limpa[:5] if len(data_limpa) >= 5 else data_limpa

    if data_curta and hora_limpa:
        mensagem_final = f"Data mais próxima dia {data_curta} às {hora_limpa}, podemos agendar?"
        pyperclip.copy(mensagem_final)
        print("\n>>> SUCESSO! A mensagem está no Ctrl+C. Pode colar no Alô Chat! <<<")
        print(f"Mensagem gerada: '{mensagem_final}'")
    else:
        print("\n[!] Aviso: O OCR não conseguiu identificar os números na região especificada.")

print("=========================================================")
print("Robô Ativo (100% Offline com Leitura OCR - Coordenadas Mapeadas)!")
print("Deixe o cursor no campo 'Origem' e aperte:")
print("CTRL + SHIFT + ESPAÇO")
print("=========================================================")

keyboard.add_hotkey("ctrl+shift+space", automacao_agendamento)
keyboard.wait()