import os
import sqlite3
import google.generativeai as genai  
import time
import re
import json

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "finance_data.db")
CATEGORIES = [
    "Mercado", "Alimentação fora", "Transporte", "Lazer", "Saúde", "Esportes",
    "Educação", "Contas", "Assinaturas", "Compras", "Viagens", "Salário",
    "Investimentos", "Rendimentos", "Outros", "Transferências"
]

#-----------------------------------------------------------------------------------------------------------------
#-----------------------------------------------------------------------------------------------------------------
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not found. Please set it in your .env file or environment.")

genai.configure(api_key=API_KEY)
MODEL = genai.GenerativeModel('gemini-2.0-flash-lite-preview-02-05')

#-----------------------------------------------------------------------------------------------------------------
def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_uncategorized_transactions(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id, description FROM transactions WHERE category IS NULL OR category = '' OR category = 'Outros'")
    return cursor.fetchall()

def update_transaction_category(conn, transaction_id, category):
    cursor = conn.cursor()
    cursor.execute("UPDATE transactions SET category = ? WHERE id = ?", (category, transaction_id))

#-----------------------------------------------------------------------------------------------------------------
def clean_description(text: str) -> str:
    """Anonimiza e limpa a descrição (Robusto)."""
    if not isinstance(text, str):
        return text
    
    text = text.upper()
    
    # Transferências (Pix/TEF) - filtragem
    if "TRANSFERÊNCIA" in text:
        if "RECEBIDA" in text:
                return "Transferência Recebida"
        if "ENVIADA" in text or "PIX" in text:
                return "Transferência Enviada (Pix)"
        return "Transferência Bancária"
        
    # Boletos - Simplifica
    if "PAGAMENTO DE BOLETO" in text:
        return "Pagamento de Boleto"
        
    # Compras no débito - remove prefixo "COMPRA NO DÉBITO -"
    if "COMPRA NO DÉBITO" in text:
        parts = text.split("-")
        if len(parts) > 1:
            return parts[1].strip()
        return text.replace("COMPRA NO DÉBITO", "").strip()

    # Remove info de parcelas
    text = re.sub(r'\s-\sPARCELA\s\d+/\d+', '', text)
    
    return text.strip()

def categorize_batch(descriptions: list[str]) -> dict[str, str]:
    
    unique_descriptions = list(set(descriptions)) 
    
    #Prompt para o Gemini
    prompt = f"""You are an expert financial assistant. 
    Classify the following bank transaction descriptions into one of these categories:
    {', '.join(CATEGORIES)}
    
    Return the result strictly as a JSON list of objects, where each object has "description" and "category".
    If you are unsure, use "Outros".
    
    Transactions to classify:
    {json.dumps(unique_descriptions, ensure_ascii=False)}
    
    Output JSON:"""

    max_retries = 5
    base_delay = 20

    for attempt in range(max_retries + 1):
        try:
            response = MODEL.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
            text_response = response.text.strip()
            
            #Remove blocos de código markdown que poluem a resposta, se presentes
            if text_response.startswith("```json"):
                text_response = text_response[7:-3]
            elif text_response.startswith("```"):
                text_response = text_response[3:-3]
                
            parsed_data = json.loads(text_response)
            
            
            category_map = {}
            for item in parsed_data:
                category_map[item['description']] = item['category']
                
            return category_map

        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "Quota" in error_str or "quota" in error_str:
                if attempt < max_retries:
                    delay = base_delay * (2 ** attempt)
                    print(f"  [Rate Limit] Quota exceeded. Retrying in {delay} seconds... (Attempt {attempt + 1}/{max_retries})")
                    time.sleep(delay)
                    continue
                else:
                    print(f"  [Error] Max retries reached. Returning empty.")
            else:
                print(f"  [Debug] Error communicating with Gemini API: {e}")
            
            return {}
    return {}

#-----------------------------------------------------------------------------------------------------------------
def categorize_transactions():
    print("\nStarting transaction categorization (Batch Mode)...")
    conn = get_db_connection()
    transactions = get_uncategorized_transactions(conn)
    
    if not transactions:
        print("No uncategorized transactions found.")
        conn.close()
        return

    print(f"Found {len(transactions)} transactions to categorize.")

    
    BATCH_SIZE = 30
    
    #Processa em lotes
    for i in range(0, len(transactions), BATCH_SIZE):
        batch = transactions[i : i + BATCH_SIZE]
        print(f"Processing batch {i // BATCH_SIZE + 1} ({len(batch)} items)...")
        
        descriptions_to_send = [clean_description(t['description']) for t in batch]
        
        # Chama API 
        category_map = categorize_batch(descriptions_to_send)
        
        # Atualiza Banco de Dados
        valid_updates = 0
        for transaction in batch:
            cleaned_desc = clean_description(transaction['description'])
            if cleaned_desc in category_map:
                new_category = category_map[cleaned_desc]
                if new_category in CATEGORIES:
                    update_transaction_category(conn, transaction['id'], new_category)
                    valid_updates += 1
                else:
                    update_transaction_category(conn, transaction['id'], "Outros") 
        
        conn.commit()
        print(f"  -> Batch complete. Updated {valid_updates}/{len(batch)} transactions.")
        
       
        time.sleep(5) 

    conn.close()
    print("\nCategorization complete!")

#-----------------------------------------------------------------------------------------------------------------
if __name__ == '__main__':
    categorize_transactions()