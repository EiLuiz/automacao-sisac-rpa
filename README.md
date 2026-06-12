# 🏥 Automação RPA para Agendamentos Médicos (SISAC & Alô Chat)

Este projeto é uma solução de **Automação Robótica de Processos (RPA)** desenvolvida em Python para otimizar e automatizar o fluxo de agendamentos clínicos. Ele integra dados capturados de chats de atendimento (Alô Chat) diretamente em um sistema de gestão médica desktop (SISAC).

O robô elimina o trabalho braçal de digitação repetitiva, trata possíveis erros humanos de preenchimento e devolve uma mensagem de confirmação pronta para o paciente, reduzindo o tempo de agendamento de minutos para cerca de 1,5 segundos.

## 🚀 Funcionalidades Principais

* **Extração Determinística (Sem Custos de API):** Em vez de depender de Inteligência Artificial paga, o script utiliza **Expressões Regulares (Regex)** para extrair instantaneamente Nome, Nascimento, Convênio, Plano e Telefone da área de transferência.
* **Higienização de Dados:** Algoritmos nativos para padronizar telefones (inserção do 9º dígito, remoção de DDI) e formatação rigorosa de datas para evitar conflitos com as máscaras do sistema desktop.
* **Controle de Interface (GUI):** Navegação e injeção de dados no software desktop através do `PyAutoGUI` (simulação de mouse e teclado).
* **Leitura de Tela Offline (OCR):** Utiliza o motor **Tesseract OCR** para ler coordenadas específicas da tela, extraindo a Data e Hora de campos bloqueados do sistema para montar a mensagem de retorno ao paciente.
* **Execução em Segundo Plano:** O script fica ativo aguardando um gatilho de teclado global (`Ctrl + Shift + Espaço`), integrando-se perfeitamente à rotina do operador.

## 🛠️ Tecnologias Utilizadas

* **Python 3.12+**
* **PyAutoGUI** (Automação de interface)
* **Pytesseract** (Visão computacional / OCR)
* **Pyperclip** (Manipulação avançada da área de transferência)
* **Regex (`re`)** (Tratamento avançado de strings)
* **Keyboard** (Mapeamento de atalhos globais)
