import sqlite3
import random
from datetime import datetime, timedelta
import os
import shutil

#DADOS FICTÍCIOS

MOCK_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database", "finance_data_mock.db")

CATEGORIES = [
    "Mercado", "Alimentação fora", "Transporte", "Lazer", "Saúde", "Esportes",
    "Educação", "Contas", "Assinaturas", "Compras", "Viagens", "Salário",
    "Investimentos", "Rendimentos", "Outros", "Transferências"
]


PATTERNS = [
    ("SALARIO MENSAL", "Salário", 4500, 5500, 1),
    ("RENDIMENTO NUCONTA", "Rendimentos", 10, 50, 1),
    ("TRANSFERENCIA RECEBIDA FREELA", "Rendimentos", 500, 1200, 1),
    ("ALUGUEL XPTO", "Contas", 1800, 1800, -1),
    ("CONDOMINIO", "Contas", 600, 650, -1),
    ("LUZ ENERGIA", "Contas", 150, 250, -1),
    ("INTERNET VIVO", "Contas", 100, 120, -1),
    ("SUPERMERCADO BIG", "Mercado", 200, 800, -1),
    ("PADARIA DO SEU ZE", "Mercado", 20, 50, -1),
    ("UBER *TRIP", "Transporte", 15, 45, -1),
    ("POSTO IPIRANGA", "Transporte", 150, 250, -1),
    ("NETFLIX.COM", "Assinaturas", 39.90, 39.90, -1),
    ("SPOTIFY", "Assinaturas", 21.90, 21.90, -1),
    ("AMAZON MARKETPLACE", "Compras", 50, 300, -1),
    ("RESTAURANTE OUTBACK", "Alimentação fora", 150, 300, -1),
    ("MC DONALDS", "Alimentação fora", 30, 80, -1),
    ("FARMACIA DROGASIL", "Saúde", 40, 150, -1),
    ("SMARTFIT ACADEMIA", "Esportes", 119.90, 119.90, -1),
]

def create_mock_db():
    if os.path.exists(MOCK_DB_PATH):
        os.remove(MOCK_DB_PATH)
        print(f"Removed old mock DB: {MOCK_DB_PATH}")

    conn = sqlite3.connect(MOCK_DB_PATH)
    cursor = conn.cursor()

    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id integer PRIMARY KEY,
            transaction_date text NOT NULL,
            description text NOT NULL,
            amount real NOT NULL,
            category text,
            source text NOT NULL
        )
    """)
    conn.commit()
    print("Initialized mock database schema.")
    return conn

def generate_transactions(conn):
    cursor = conn.cursor()
    
    start_date = datetime.now() - timedelta(days=365)
    transactions = []

  
    for day in range(365):
        current_date = start_date + timedelta(days=day)
        date_str = current_date.strftime("%d/%m/%Y")
        
       
        if random.random() < 0.3: 
            continue

        
        for _ in range(random.randint(1, 4)):
            pattern = random.choice(PATTERNS)
            desc, cat, min_val, max_val, sign = pattern
            
        
            if min_val == max_val:
                amount = min_val
            else:
                amount = round(random.uniform(min_val, max_val), 2)
            
            final_amount = amount * sign
            
           
            source = "Credit Card" if sign == -1 else "Bank Account"

           
            cursor.execute("""
                INSERT INTO transactions (transaction_date, description, amount, category, source)
                VALUES (?, ?, ?, ?, ?)
            """, (date_str, desc, final_amount, cat, source))
            
         
    curr = start_date
    while curr < datetime.now():
        
        salary_date = curr.replace(day=5).strftime("%d/%m/%Y")
        cursor.execute("INSERT INTO transactions (transaction_date, description, amount, category, source) VALUES (?, ?, ?, ?, ?)", 
                       (salary_date, "SALARIO MENSAL TESTE", 5000.00, "Salário", "Bank Account"))
        
        if curr.month == 12:
            curr = curr.replace(year=curr.year+1, month=1)
        else:
            curr = curr.replace(month=curr.month+1)

    conn.commit()
    count = cursor.execute("SELECT count(*) FROM transactions").fetchone()[0]
    print(f"Generated {count} mock transactions.")
    conn.close()

if __name__ == "__main__":
    conn = create_mock_db()
    generate_transactions(conn)
    print(f"Mock DB created at: {MOCK_DB_PATH}")
