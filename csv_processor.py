import os
import csv
from datetime import datetime
from database.db_manager import add_transaction

def _process_fatura_file(filepath):

    print(f"Processando Fatura: {os.path.basename(filepath)}")

    with open(filepath, mode='r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            amount = float(row['amount']) * -1

            date_obj = datetime.strptime(row['date'], '%Y-%m-%d')
            formatted_date = date_obj.strftime('%d/%m/%Y')

            transaction = (
                formatted_date,
                row['title'],
                amount,
                'credit_card'
            )

            add_transaction(transaction)
    print(f"Fatura processada com sucesso --> {os.path.basename(filepath)}")


def _process_extrato_file(filepath):

    print(f"Processando Extrato: {os.path.basename(filepath)}")

    with open(filepath, mode='r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            
            transaction = (
                row['Data'],
                row['Descrição'],
                float(row['Valor']),
                'dinheiro em conta'
            )

            add_transaction(transaction)

    print(f"Extrato da conta processado com sucesso --> {os.path.basename(filepath)}")

def process_csv_file(download_folder):
    archive_folder = os.path.join(download_folder, 'archive')
    os.makedirs(archive_folder, exist_ok=True)

    print("\n Iniciando o processamento do arquivo CSV...")
    
    files_to_process = [f for f in os.listdir(download_folder) if f.endswith('.csv')]


    if not files_to_process:
        print("Processamento: Nenhum arquivo CSV encontrado")
        return

    for filename in files_to_process:
        filepath = os.path.join(download_folder, filename)

        with open(filepath, mode='r', encoding='utf-8') as f:
            header = f.readline().strip()

        if header == 'date,title,amount':
            _process_fatura_file(filepath)
        elif header == 'Data,Valor,Identificador,Descrição':
            _process_extrato_file(filepath)
        else:
            print(f"Processamento: Formato de arquivo desconhecido: {filename}. Pulando o arquivo.")
            continue

        destination_filepath = os.path.join(archive_folder, filename)

        os.rename(filepath, destination_filepath)
        print(f"Arquivado {filename} em {archive_folder}")


    print("Processamento de arquivos CSV concluído.\n")

