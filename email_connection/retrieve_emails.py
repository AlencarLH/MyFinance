from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import base64
import os

GMAIL_SEARCH_QUERY = 'from:nubank.com.br is:unread subject:("Extrato da sua conta do Nubank" OR "Extrato da fatura do Cartão Nubank")'

def retrieve_emails(creds, download_folder):
    try:
        service = build('gmail', 'v1', credentials=creds)

        results = service.users().messages().list(userId='me', q=GMAIL_SEARCH_QUERY).execute()

        messages = results.get('messages', [])

        if not messages:
            print("No emails found matching the query.")
            return

        for message in messages:
            message_id = message['id']
            msg = service.users().messages().get(userId='me', id=message_id).execute()

            payload = msg.get('payload', {})
            headers = payload.get('headers', [])

            subject = ""
            sender = ""

            for header in headers:
                if header['name'] == 'Subject':
                    subject = header['value']
                if header['name'] == 'From':
                    sender = header['value']
            
            print(f"--- Email ID: {message_id} ---")
            print(f"  Sender: {sender}")
            print(f"  Subject: {subject}")
            
            if 'parts' in payload:
                for part in payload['parts']:
                    if part.get('filename') and part['filename'].endswith('.csv'): 
                        filename = part['filename']
                        attachment_id = part['body']['attachmentId']
                        
                        print(f"    Found CSV attachment: {filename}")

                       


                        attachment = service.users().messages().attachments().get(
                            userId='me', messageId=message_id, id=attachment_id
                        ).execute()
                        
                        file_data = base64.urlsafe_b64decode(attachment['data'].encode('UTF-8'))
                        path = os.path.join(download_folder, filename)
                        
                       
                        with open(path, 'wb') as f:
                            f.write(file_data)
                        print(f"    Saved attachment to {path}")

          
            service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            print(f"  Marked email as read.")
            print("----------------------------------\n")

            

            
    except HttpError as error:
        print(f'An error occurred: {error}')