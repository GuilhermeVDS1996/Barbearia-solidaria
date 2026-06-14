# Guilherme Viana dos Santos. RU: 4513604
from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
import sqlite3

META = 35.0
# usando o kivy para criar a tela incial ---
KV = '''
BoxLayout:
    orientation: "vertical"
    padding: 20
    spacing: 15

    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        Rectangle:
            pos: self.pos
            size: self.size

    #saldo e contador --
    Label:
        id: saldo_label
        text: "Saldo: R$ 0.00"
        font_size: 42
        color: 0, 0, 0, 1

    Label:
        id: cortes_label
        text: "Cortes solidários: 0"
        font_size: 30
        color: 0, 0, 0, 1

    #barra de progresso --
    BoxLayout:
        id: progress_bg
        size_hint_y: None
        height: 50

        canvas:
            Color:
                rgba: 0.85, 0.85, 0.85, 1
            Rectangle:
                pos: self.pos
                size: self.size

        Widget:
            id: progress_fill
            size_hint_x: None
            width: 0

            canvas:
                Color:
                    rgba: 0.2, 0.6, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size

    TextInput:
        id: nome_input
        hint_text: "Nome da pessoa"
        font_size: 42
        height: 100
        size_hint_y: None

    TextInput:
        id: valor_input
        hint_text: "Valor da doação"
        font_size: 42
        height: 100
        size_hint_y: None
        input_filter: "float"

    Button:
        text: "Adicionar Doação"
        font_size: 42
        size_hint_y: None
        height: 100
        background_normal: ""
        background_color: 0.2, 0.6, 1, 1
        color: 1, 1, 1, 1
        on_press: app.adicionar_doacao()

    Button:
        id: corte_btn
        text: "Usar Corte Solidário"
        font_size: 42
        size_hint_y: None
        height: 100
        background_normal: ""
        background_color: 0.1, 0.45, 0.9, 1
        color: 1, 1, 1, 1
        disabled: True
        on_press: app.usar_corte()

    Label:
        id: status
        text: ""
        font_size: 42
        color: 0, 0, 0, 1
'''


class BarberSolidario(App):

    def build(self):
        self.criar_banco()
        self.root = Builder.load_string(KV)
        Clock.schedule_once(lambda dt: self.atualizar_tela(), 0.2)
        return self.root

    # --Banco-de-dados--
    def criar_banco(self):
        self.conn = sqlite3.connect("database.db")
        self.cursor = self.conn.cursor()

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS saldo(
                valor REAL
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS stats(
                cortes INTEGER
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS doacoes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT,
                valor REAL
            )
        """)

        # saldo inicial
        self.cursor.execute("SELECT COUNT(*) FROM saldo")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute("INSERT INTO saldo VALUES (0.0)")

        #contador inicial
        self.cursor.execute("SELECT COUNT(*) FROM stats")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute("INSERT INTO stats VALUES (0)")

        self.conn.commit()

    # --Saldo--
    def obter_saldo(self):
        self.cursor.execute("SELECT valor FROM saldo LIMIT 1")
        return self.cursor.fetchone()[0]

    def salvar_saldo(self, valor):
        self.cursor.execute("UPDATE saldo SET valor=?", (valor,))
        self.conn.commit()

    # ---contador---
    def obter_cortes(self):
        self.cursor.execute("SELECT cortes FROM stats LIMIT 1")
        return self.cursor.fetchone()[0]

    def salvar_cortes(self, valor):
        self.cursor.execute("UPDATE stats SET cortes=?", (valor,))
        self.conn.commit()

    # Tela do app ---
    def atualizar_tela(self):
        saldo = self.obter_saldo()
        cortes = self.obter_cortes()

        self.root.ids.saldo_label.text = f"Saldo: R$ {saldo:.2f}"

        self.root.ids.cortes_label.text = f"Cortes solidários: {cortes}"

        progresso = min(saldo / META, 1)

        barra = self.root.ids.progress_fill
        barra.width = self.root.ids.progress_bg.width * progresso

        self.root.ids.corte_btn.disabled = saldo < META

    # add doações ---
    def adicionar_doacao(self):
        try:
            nome = self.root.ids.nome_input.text.strip()
            valor = float(self.root.ids.valor_input.text)

            if nome == "":
                self.root.ids.status.text = "Digite o nome"
                return

            saldo = self.obter_saldo()
            saldo += valor

            self.salvar_saldo(saldo)

            self.cursor.execute(
                "INSERT INTO doacoes (nome, valor) VALUES (?, ?)",
                (nome, valor)
            )
            self.conn.commit()

            self.root.ids.status.text = f"{nome} doou R$ {valor:.2f}"

            self.root.ids.nome_input.text = ""
            self.root.ids.valor_input.text = ""

            self.atualizar_tela()

        except:
            self.root.ids.status.text = "Valor inválido"

    #  usar corte solidario ---
    def usar_corte(self):
        saldo = self.obter_saldo()

        if saldo >= META:
            saldo -= META
            self.salvar_saldo(saldo)

            #contador de cortes
            cortes = self.obter_cortes()
            cortes += 1
            self.salvar_cortes(cortes)

            self.root.ids.status.text = "Um Corte Solidário Foi Ativado!"

            self.atualizar_tela()


BarberSolidario().run()
