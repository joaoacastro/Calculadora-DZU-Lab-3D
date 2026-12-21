import customtkinter as ctk

from src.banco_dados import listar_filamentos, listar_impressoras

from src.servico_calculadora import calcular_orcamento


class CalculadoraDZU(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("DZU Lab 3D | Calculadora de Custos")
        self.geometry("1150x780")
        self.minsize(900, 650)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.filamentos = listar_filamentos()
        self.impressoras = listar_impressoras()

        # Controle da sensibilidade do scroll
        self._scroll_remainder = 0

        self.criar_interface()

        # Captura a rodinha do mouse USB
        self.bind_all("<MouseWheel>", self.rolar_com_mouse, add="+")

        # Navegação por teclado na área de entrada
        for tecla in ("<Up>", "<Down>", "<Prior>", "<Next>", "<Home>", "<End>"):
            self.bind_all(tecla, self.rolar_com_teclado, add="+")

    def criar_interface(self):

        # CABEÇALHO
        cabecalho = ctk.CTkFrame(self, corner_radius=12)

        cabecalho.pack(fill="x", padx=20, pady=(20, 10))

        ctk.CTkLabel(cabecalho, text="DZU LAB 3D", font=("Arial", 28, "bold")).pack(
            anchor="w", padx=20, pady=(15, 0)
        )

        ctk.CTkLabel(
            cabecalho,
            text="CALCULADORA DE CUSTOS DE IMPRESSÃO",
            font=("Arial", 12),
            text_color="gray",
        ).pack(anchor="w", padx=20, pady=(0, 15))

        # ÁREA PRINCIPAL
        principal = ctk.CTkFrame(self, fg_color="transparent")

        principal.pack(fill="both", expand=True, padx=20, pady=10)

        principal.grid_columnconfigure(0, weight=1)
        principal.grid_columnconfigure(1, weight=1)
        principal.grid_rowconfigure(0, weight=1)

        # PAINEL DE ENTRADA COM ROLAGEM
        self.painel_entrada = ctk.CTkScrollableFrame(principal, corner_radius=12)

        self.painel_entrada.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ctk.CTkLabel(
            self.painel_entrada, text="DADOS DA IMPRESSÃO", font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 15))

        # FILAMENTO
        self.criar_label(self.painel_entrada, "Filamento")

        self.campo_filamento = ctk.CTkOptionMenu(
            self.painel_entrada, values=[f["nome"] for f in self.filamentos], width=300
        )

        self.campo_filamento.pack(padx=20, pady=(0, 12), fill="x")

        # PLA COMO PADRÃO
        nomes_filamentos = [f["nome"] for f in self.filamentos]

        if "PLA" in nomes_filamentos:
            self.campo_filamento.set("PLA")

        # IMPRESSORA
        self.criar_label(self.painel_entrada, "Impressora")

        self.campo_impressora = ctk.CTkOptionMenu(
            self.painel_entrada, values=[i["nome"] for i in self.impressoras], width=300
        )

        self.campo_impressora.pack(padx=20, pady=(0, 12), fill="x")

        # PESO
        self.criar_label(self.painel_entrada, "Peso estimado (gramas)")

        self.campo_peso = self.criar_campo(self.painel_entrada, "Ex.: 209")

        # COMPRIMENTO
        self.criar_label(self.painel_entrada, "Comprimento utilizado (metros)")

        self.campo_comprimento = self.criar_campo(self.painel_entrada, "Ex.: 70.05")

        # TEMPO
        self.criar_label(self.painel_entrada, "Tempo de impressão (HH:MM)")

        self.campo_tempo = self.criar_campo(self.painel_entrada, "Ex.: 6:35")

        # QUANTIDADE
        self.criar_label(self.painel_entrada, "Quantidade de peças")

        self.campo_quantidade = self.criar_campo(self.painel_entrada, "Ex.: 1")

        self.campo_quantidade.insert(0, "1")

        # LUCRO
        self.criar_label(self.painel_entrada, "Lucro desejado (%)")

        self.campo_lucro = self.criar_campo(self.painel_entrada, "Padrão: 100")

        # BOTÃO CALCULAR
        botao_calcular = ctk.CTkButton(
            self.painel_entrada,
            text="CALCULAR ORÇAMENTO",
            height=45,
            font=("Arial", 14, "bold"),
            command=self.calcular,
        )

        botao_calcular.pack(padx=20, pady=25, fill="x")

        # PAINEL DE RESULTADOS
        painel_resultado = ctk.CTkFrame(principal, corner_radius=12)

        painel_resultado.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(
            painel_resultado, text="RESULTADO DO ORÇAMENTO", font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 15))

        self.resultado_texto = ctk.CTkTextbox(
            painel_resultado, font=("Consolas", 13), corner_radius=8
        )

        self.resultado_texto.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.resultado_texto.insert(
            "1.0",
            "Preencha os dados da impressão e clique em\n"
            "CALCULAR ORÇAMENTO para visualizar os resultados.",
        )

        self.resultado_texto.configure(state="disabled")

    # CRIAÇÃO DOS RÓTULOS
    def criar_label(self, pai, texto):

        ctk.CTkLabel(pai, text=texto, font=("Arial", 12, "bold")).pack(
            anchor="w", padx=20, pady=(5, 4)
        )

    # CRIAÇÃO DOS CAMPOS
    def criar_campo(self, pai, placeholder):

        campo = ctk.CTkEntry(pai, placeholder_text=placeholder, height=35)

        campo.pack(padx=20, pady=(0, 10), fill="x")

        return campo

    # CONVERSÃO DO TEMPO HH:MM
    def converter_tempo(self, tempo_texto):

        partes = tempo_texto.strip().split(":")

        if len(partes) != 2:
            raise ValueError("Informe o tempo no formato HH:MM. Exemplo: 6:35")

        try:
            horas = int(partes[0])
            minutos = int(partes[1])

        except ValueError:
            raise ValueError("O tempo deve conter apenas números. Exemplo: 6:35")

        if horas < 0 or minutos < 0 or minutos > 59:
            raise ValueError("Tempo inválido.")

        tempo_decimal = horas + (minutos / 60)

        if tempo_decimal <= 0:
            raise ValueError("O tempo de impressão deve ser maior que zero.")

        return tempo_decimal

    # ROLAGEM COM MOUSE E TOUCHPAD
    def rolar_com_mouse(self, event):

        # Coordenadas do painel de entrada
        x = self.painel_entrada.winfo_rootx()
        y = self.painel_entrada.winfo_rooty()

        largura = self.painel_entrada.winfo_width()
        altura = self.painel_entrada.winfo_height()

        # Verifica se o cursor está sobre o painel
        mouse_dentro = (
            x <= event.x_root <= x + largura and y <= event.y_root <= y + altura
        )

        if not mouse_dentro:
            return None

        # Acumula movimentos pequenos do touchpad
        self._scroll_remainder += -event.delta

        # Sensibilidade: 40 pontos por unidade de rolagem
        movimento = int(self._scroll_remainder / 40)

        if movimento != 0:

            self._scroll_remainder -= movimento * 40

            self.painel_entrada._parent_canvas.yview_scroll(movimento, "units")

        return "break"

    # ROLAGEM PELO TECLADO
    def rolar_com_teclado(self, event):
        # Só rola quando o cursor está sobre o painel de entrada.
        x = self.painel_entrada.winfo_rootx()
        y = self.painel_entrada.winfo_rooty()
        largura = self.painel_entrada.winfo_width()
        altura = self.painel_entrada.winfo_height()

        mouse_dentro = (
            x <= self.winfo_pointerx() <= x + largura
            and y <= self.winfo_pointery() <= y + altura
        )

        if not mouse_dentro:
            return None

        canvas = self.painel_entrada._parent_canvas

        # Cada pressionamento move várias unidades para ficar mais ágil.
        if event.keysym == "Up":
            canvas.yview_scroll(-5, "units")
        elif event.keysym == "Down":
            canvas.yview_scroll(5, "units")
        elif event.keysym == "Prior":
            canvas.yview_scroll(-1, "pages")
        elif event.keysym == "Next":
            canvas.yview_scroll(1, "pages")
        elif event.keysym == "Home":
            canvas.yview_moveto(0)
        elif event.keysym == "End":
            canvas.yview_moveto(1)
        else:
            return None

        return "break"

    # CALCULAR ORÇAMENTO
    def calcular(self):

        try:
            filamento = self.campo_filamento.get()
            impressora = self.campo_impressora.get()

            peso = float(self.campo_peso.get().replace(",", "."))

            comprimento = float(self.campo_comprimento.get().replace(",", "."))

            tempo = self.converter_tempo(self.campo_tempo.get())

            quantidade = int(self.campo_quantidade.get())

            lucro_texto = self.campo_lucro.get().strip()

            lucro = float(lucro_texto.replace(",", ".")) if lucro_texto else None

            resultado = calcular_orcamento(
                nome_filamento=filamento,
                nome_impressora=impressora,
                peso_gramas=peso,
                tempo_horas=tempo,
                comprimento_metros=comprimento,
                quantidade=quantidade,
                lucro_percentual=lucro,
            )

            self.mostrar_resultado(resultado)

        except ValueError as erro:

            self.mostrar_mensagem(f"Verifique os dados informados.\n\n{erro}")

        except Exception as erro:

            self.mostrar_mensagem(f"Erro ao calcular orçamento:\n\n{erro}")

    # EXIBIR MENSAGEM
    def mostrar_mensagem(self, mensagem):

        self.resultado_texto.configure(state="normal")

        self.resultado_texto.delete("1.0", "end")

        self.resultado_texto.insert("1.0", mensagem)

        self.resultado_texto.configure(state="disabled")

    # EXIBIR RESULTADO
    def mostrar_resultado(self, resultado):

        custos = resultado["custos"]

        texto = f"""
========================================
              DZU LAB 3D
          RESULTADO DO ORÇAMENTO
========================================

FILAMENTO: {resultado['filamento']}
IMPRESSORA: {resultado['impressora']}

DADOS DA IMPRESSÃO
----------------------------------------
Peso:                  {resultado['peso_gramas']:.2f} g
Comprimento:           {resultado['comprimento_metros']:.3f} m
Tempo:                 {resultado['tempo_horas']:.4f} h
Quantidade:            {resultado['quantidade']}

CUSTOS DE PRODUÇÃO
----------------------------------------
Material:              R$ {custos['material']:>9.2f}
Energia:               R$ {custos['energia']:>9.2f}
Manutenção:            R$ {custos['manutencao']:>9.2f}
Falhas:                R$ {custos['falhas']:>9.2f}
Acabamento:            R$ {custos['acabamento']:>9.2f}
Fixação:               R$ {custos['fixacao']:>9.2f}
Consumíveis:           R$ {custos['consumiveis']:>9.2f}
Administrativo:        R$ {custos['administrativo']:>9.2f}
Retorno investimento:  R$ {custos['retorno_investimento']:>9.2f}

----------------------------------------
CUSTO UNITÁRIO:        R$ {resultado['custo_total_unitario']:>9.2f}

LUCRO UNITÁRIO:        R$ {resultado['lucro_unitario']:>9.2f}

VENDA UNITÁRIA:        R$ {resultado['preco_venda_unitario']:>9.2f}

========================================
CUSTO TOTAL:           R$ {resultado['custo_total_quantidade']:>9.2f}
LUCRO TOTAL:           R$ {resultado['lucro_total']:>9.2f}
VENDA TOTAL:           R$ {resultado['preco_venda_total']:>9.2f}
========================================
"""

        self.mostrar_mensagem(texto)
