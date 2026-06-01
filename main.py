# =====================================================================
# TRABALHO DE RAD - SISTEMA DE ESTOQUE

# =====================================================================

import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import sqlite3
from datetime import datetime
import random
from faker import Faker

# =====================================================================
# 1. CONFIGURAÇÃO DO BANCO DE DADOS E AUDITORIA (LOG)
# =====================================================================

def iniciar_banco():
    conexao = sqlite3.connect("estoque.db")
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            preco REAL NOT NULL
        )
    """)
    conexao.commit()
    conexao.close()


def registrar_log(acao, detalhes_produto):
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    linha_log = f"[{agora}] {acao.upper()} - {detalhes_produto}\n"
    with open("log_estoque.txt", "a", encoding="utf-8") as arquivo:
        arquivo.write(linha_log)

# =====================================================================
# 2. FUNÇÕES LÓGICAS / REGRAS DE NEGÓCIO (CRUD)
# =====================================================================

def cadastrar_produto():
    nome = entry_nome.get().strip()
    qtd_str = entry_qtd.get().strip()
    preco_str = entry_preco.get().strip()
    
    if not nome or not qtd_str or not preco_str:
        messagebox.showwarning("Aviso", "Todos os campos devem ser preenchidos!")
        return

    try:
        qtd = int(qtd_str)
        preco = float(preco_str.replace(",", "."))
    except ValueError:
        messagebox.showerror("Erro de Validação", "Quantidade deve ser um número inteiro e Preço deve ser um número válido.")
        return

    conexao = sqlite3.connect("estoque.db")
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO produtos (nome, quantidade, preco) VALUES (?, ?, ?)", (nome, qtd, preco))
    conexao.commit()
    conexao.close()

    registrar_log("Inserção", f"Produto: {nome} | Qtd: {qtd} | Preço: R${preco:.2f}")
    
    listar_produtos()
    limpar_formulario()
    messagebox.showinfo("Sucesso", f"Produto '{nome}' cadastrado com sucesso!")


def listar_produtos():
    for item in tree.get_children():
        tree.delete(item)
        
    conexao = sqlite3.connect("estoque.db")
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM produtos")
    linhas = cursor.fetchall()
    conexao.close()

    for linha in linhas:
        preco_formatado = f"{linha[3]:.2f}" 
        tree.insert("", tk.END, values=(linha[0], linha[1], linha[2], preco_formatado))


def preencher_campos_ao_selecionar(event):
    item_selecionado = tree.selection()
    if not item_selecionado:
        return
        
    valores = tree.item(item_selecionado, "values")
    limpar_formulario()
    
    entry_id.config(state="normal")
    entry_id.insert(0, valores[0])
    entry_id.config(state="disabled")
    
    entry_nome.insert(0, valores[1])
    entry_qtd.insert(0, valores[2])
    entry_preco.insert(0, valores[3])


def atualizar_produto():
    id_produto = entry_id.get()
    
    if not id_produto:
        messagebox.showwarning("Aviso", "Selecione um produto na tabela primeiro para poder atualizar.")
        return
        
    nome = entry_nome.get().strip()
    qtd_str = entry_qtd.get().strip()
    preco_str = entry_preco.get().strip()
    
    try:
        qtd = int(qtd_str)
        preco = float(preco_str.replace(",", "."))
    except ValueError:
        messagebox.showerror("Erro de Validação", "Quantidade deve ser inteiro e Preço deve ser numérico.")
        return

    conexao = sqlite3.connect("estoque.db")
    cursor = conexao.cursor()
    cursor.execute("UPDATE produtos SET nome=?, quantidade=?, preco=? WHERE id=?", (nome, qtd, preco, id_produto))
    conexao.commit()
    conexao.close()

    registrar_log("Atualização", f"ID: {id_produto} | Novo Nome: {nome} | Nova Qtd: {qtd} | Novo Preço: R${preco:.2f}")
    
    listar_produtos()
    limpar_formulario()
    messagebox.showinfo("Sucesso", "Produto updated com sucesso!")


def deletar_produto():
    id_produto = entry_id.get()
    nome_produto = entry_nome.get()
    
    if not id_produto:
        messagebox.showwarning("Aviso", "Selecione um produto na tabela primeiro para poder excluir.")
        return
        
    confirmar = messagebox.askyesno("Confirmação de Exclusão", f"Tem certeza absoluta que deseja remover o produto '{nome_produto}'?")
    
    if confirmar:
        conexao = sqlite3.connect("estoque.db")
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM produtos WHERE id=?", (id_produto,))
        conexao.commit()
        conexao.close()

        registrar_log("Exclusão", f"ID: {id_produto} | Produto Removido: {nome_produto}")
        
        listar_produtos()
        limpar_formulario()
        messagebox.showinfo("Sucesso", "Produto removido com sucesso do inventário!")


def limpar_formulario():
   entry_id.config(state="normal")
   entry_id.delete(0, tk.END)
   entry_id.config(state="disabled")
    
   entry_nome.delete(0, tk.END)
   entry_qtd.delete(0, tk.END)
   entry_preco.delete(0, tk.END)

# =====================================================================
# 3. ESTRATÉGIA DE TESTE (GERAÇÃO DE DADOS FICTÍCIOS)
# =====================================================================

def gerar_dados_ficticios():
    """
    Usa a biblioteca Faker para gerar 5 produtos de teste de forma automatizada.
    """
    fake = Faker('pt_BR')
    conexao = sqlite3.connect("estoque.db")
    cursor = conexao.cursor()
    
    for _ in range(5):
        nome_fake = f"{fake.word().capitalize()} Original"
        qtd_fake = random.randint(10, 150)
        preco_fake = round(random.uniform(15.50, 299.90), 2)
        
        cursor.execute("INSERT INTO produtos (nome, quantidade, preco) VALUES (?, ?, ?)", (nome_fake, qtd_fake, preco_fake))
        registrar_log("Inserção Automática (Faker)", f"Produto: {nome_fake} | Qtd: {qtd_fake} | Preço: R${preco_fake:.2f}")
        
    conexao.commit()
    conexao.close()
    listar_produtos()
    messagebox.showinfo("Estratégia de Teste", "5 Produtos fictícios criados com sucesso via Faker!")

# =====================================================================
# 4. CONSTRUÇÃO DA INTERFACE GRÁFICA (TELA ÚNICA)
# =====================================================================

root = tk.Tk()
root.title("Controle de Estoque - Guilherme Almeida (Estácio)")
root.geometry("700x500")

entry_id = tk.Entry(root)
entry_id.config(state="disabled")
entry_id.place(x=120, y=20)

entry_nome = tk.Entry(root, width=30)
entry_nome.place(x=120, y=60)

entry_qtd = tk.Entry(root)
entry_qtd.place(x=120, y=100)

entry_preco = tk.Entry(root)
entry_preco.place(x=120, y=140)


tk.Button(root, text="Cadastrar", command=cadastrar_produto, width=15).place(x=450, y=20)
tk.Button(root, text="Atualizar", command=atualizar_produto, width=15).place(x=450, y=60)
tk.Button(root, text="Excluir", command=deletar_produto, width=15).place(x=450, y=100)
tk.Button(root, text="Limpar", command=limpar_formulario, width=15).place(x=450, y=140)

tk.Button(root, text="Gerar Dados (Faker)", command=gerar_dados_ficticios, width=15, bg="#d3d3d3").place(x=450, y=180)

tree = ttk.Treeview(root, columns=("ID", "Nome", "Quantidade", "Preço"), show="headings")

tree.heading("ID", text="ID")
tree.heading("Nome", text="Produto")
tree.heading("Quantidade", text="Quantidade")
tree.heading("Preço", text="Preço")

tree.column("ID", width=50, anchor="center")
tree.column("Nome", width=250)
tree.column("Quantidade", width=100, anchor="center")
tree.column("Preço", width=100, anchor="e")

tree.place(x=20, y=230, width=660, height=240)


tree.bind("<<TreeviewSelect>>", preencher_campos_ao_selecionar)


# =====================================================================
# 5. EXECUÇÃO INICIAL DO SISTEMA
# =====================================================================

if __name__ == "__main__":
  
    iniciar_banco()
    print("Banco de dados 'estoque.db' inicializado com sucesso!")
    
  
    root.after(10, listar_produtos)
  
    root.mainloop()