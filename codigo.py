import hashlib
import hmac
import os
import re
import sqlite3
import tkinter as tk
from tkinter import messagebox


PASTA_DO_APP = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(PASTA_DO_APP, "usuarios.db")


def conectar_banco():
    conexao = sqlite3.connect(DB_NAME)
    cursor = conexao.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_completo TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            telefone TEXT NOT NULL,
            senha_salt TEXT NOT NULL,
            senha_hash TEXT NOT NULL
        )
        """
    )
    conexao.commit()
    return conexao


def gerar_hash_senha(senha):
    salt = os.urandom(16)
    senha_hash = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt,
        100_000,
    )
    return salt.hex(), senha_hash.hex()


def verificar_senha(senha_digitada, salt_hex, hash_salvo_hex):
    salt = bytes.fromhex(salt_hex)
    hash_digitado = hashlib.pbkdf2_hmac(
        "sha256",
        senha_digitada.encode("utf-8"),
        salt,
        100_000,
    ).hex()
    return hmac.compare_digest(hash_digitado, hash_salvo_hex)


def senha_valida(senha):
    tem_maiuscula = re.search(r"[A-Z]", senha)
    tem_numero = re.search(r"\d", senha)
    tem_especial = re.search(r"[^A-Za-z0-9]", senha)
    tem_tamanho = len(senha) >= 8
    return tem_maiuscula and tem_numero and tem_especial and tem_tamanho


class AppLogin:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Cadastro e Login")
        self.root.geometry("430x560")
        self.root.resizable(False, False)
        self.conexao = conectar_banco()

        self.container = tk.Frame(self.root, padx=24, pady=24)
        self.container.pack(expand=True, fill="both")

        self.mostrar_tela_inicial()

    def limpar_tela(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def criar_label(self, texto):
        label = tk.Label(self.container, text=texto, anchor="w")
        label.pack(fill="x", pady=(8, 2))
        return label

    def criar_entry(self, ocultar=False):
        entry = tk.Entry(self.container, show="*" if ocultar else "")
        entry.pack(fill="x", ipady=4)
        return entry

    def mostrar_tela_inicial(self):
        self.limpar_tela()

        tk.Label(
            self.container,
            text="Bem-vindo",
            font=("Arial", 20, "bold"),
        ).pack(pady=(10, 24))

        tk.Button(
            self.container,
            text="Cadastre-se",
            command=self.mostrar_tela_cadastro,
            height=2,
        ).pack(fill="x", pady=8)

        tk.Button(
            self.container,
            text="Já possuo um cadastro",
            command=self.mostrar_tela_login,
            height=2,
        ).pack(fill="x", pady=8)

    def mostrar_tela_cadastro(self):
        self.limpar_tela()

        tk.Label(
            self.container,
            text="Cadastro",
            font=("Arial", 18, "bold"),
        ).pack(pady=(0, 12))

        self.criar_label("Nome completo")
        self.entry_nome = self.criar_entry()

        self.criar_label("Email")
        self.entry_email_cadastro = self.criar_entry()

        self.criar_label("Telefone")
        self.entry_telefone = self.criar_entry()

        self.criar_label("Senha")
        self.entry_senha_cadastro = self.criar_entry(ocultar=True)

        self.criar_label("Confirmar senha")
        self.entry_confirmar_senha = self.criar_entry(ocultar=True)

        tk.Label(
            self.container,
            text="A senha deve ter 8+ caracteres, letra maiúscula, número e caractere especial.",
            fg="gray",
            wraplength=360,
        ).pack(fill="x", pady=(8, 10))

        tk.Button(
            self.container,
            text="Registrar cadastro",
            command=self.registrar_usuario,
        ).pack(fill="x", pady=5)

        tk.Button(
            self.container,
            text="Voltar",
            command=self.mostrar_tela_inicial,
        ).pack(fill="x", pady=5)

    def mostrar_tela_login(self):
        self.limpar_tela()

        tk.Label(
            self.container,
            text="Login",
            font=("Arial", 18, "bold"),
        ).pack(pady=(20, 18))

        self.criar_label("Email")
        self.entry_email_login = self.criar_entry()

        self.criar_label("Senha")
        self.entry_senha_login = self.criar_entry(ocultar=True)

        tk.Button(
            self.container,
            text="Entrar",
            command=self.fazer_login,
        ).pack(fill="x", pady=(18, 5))

        tk.Button(
            self.container,
            text="Voltar",
            command=self.mostrar_tela_inicial,
        ).pack(fill="x", pady=5)

    def registrar_usuario(self):
        nome = self.entry_nome.get().strip()
        email = self.entry_email_cadastro.get().strip().lower()
        telefone = self.entry_telefone.get().strip()
        senha = self.entry_senha_cadastro.get()
        confirmar_senha = self.entry_confirmar_senha.get()

        if not nome or not email or not telefone or not senha or not confirmar_senha:
            messagebox.showerror("Erro", "Preencha todos os campos.")
            return

        if "@" not in email or "." not in email:
            messagebox.showerror("Erro", "Digite um email válido.")
            return

        if senha != confirmar_senha:
            messagebox.showerror("Erro", "As senhas não são iguais.")
            return

        if not senha_valida(senha):
            messagebox.showerror(
                "Erro",
                "A senha deve conter pelo menos 8 caracteres, uma letra maiúscula, "
                "um número e um caractere especial.",
            )
            return

        senha_salt, senha_hash = gerar_hash_senha(senha)

        try:
            cursor = self.conexao.cursor()
            cursor.execute(
                """
                INSERT INTO usuarios
                (nome_completo, email, telefone, senha_salt, senha_hash)
                VALUES (?, ?, ?, ?, ?)
                """,
                (nome, email, telefone, senha_salt, senha_hash),
            )
            self.conexao.commit()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Este email já está cadastrado.")
            return

        messagebox.showinfo("Sucesso", "Cadastro realizado com sucesso!")
        self.mostrar_tela_login()

    def fazer_login(self):
        email = self.entry_email_login.get().strip().lower()
        senha = self.entry_senha_login.get()

        if not email or not senha:
            messagebox.showerror("Erro", "Digite email e senha.")
            return

        cursor = self.conexao.cursor()
        cursor.execute(
            """
            SELECT nome_completo, senha_salt, senha_hash
            FROM usuarios
            WHERE email = ?
            """,
            (email,),
        )
        usuario = cursor.fetchone()

        if not usuario:
            messagebox.showerror("Erro", "Email ou senha incorretos.")
            return

        nome, senha_salt, senha_hash = usuario

        if verificar_senha(senha, senha_salt, senha_hash):
            self.mostrar_tela_acesso_liberado(nome)
        else:
            messagebox.showerror("Erro", "Email ou senha incorretos.")

    def mostrar_tela_acesso_liberado(self, nome):
        self.limpar_tela()

        tk.Label(
            self.container,
            text="Acesso liberado",
            font=("Arial", 20, "bold"),
        ).pack(pady=(60, 10))

        tk.Label(
            self.container,
            text=f"Olá, {nome}!",
            font=("Arial", 13),
        ).pack(pady=8)

        tk.Button(
            self.container,
            text="Sair",
            command=self.mostrar_tela_inicial,
        ).pack(fill="x", pady=(30, 5))

    def fechar(self):
        self.conexao.close()
        self.root.destroy()


if __name__ == "__main__":
    janela = tk.Tk()
    app = AppLogin(janela)
    janela.protocol("WM_DELETE_WINDOW", app.fechar)
    janela.mainloop()
