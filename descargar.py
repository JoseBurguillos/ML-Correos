from dotenv import load_dotenv
import os
import imaplib
import pandas as pd

import email
from email.header import decode_header, make_header



load_dotenv()

usuario=os.getenv('GMAIL_USER')
contra=os.getenv('GMAIL_APP_PASSWORD')

correo=imaplib.IMAP4_SSL("imap.gmail.com")



print(correo.login(usuario,contra))

print(correo.select("INBOX"))

estado, datos = correo.search(None, "ALL")

ids = datos[0].split()


ultimos = ids[-500:]
filas = []

for id_correo in ultimos:
    estado, msg = correo.fetch(id_correo, "(FLAGS BODY.PEEK[HEADER.FIELDS (SUBJECT FROM)])")    
    mensaje = email.message_from_bytes(msg[0][1])

    remitente = str(make_header(decode_header(mensaje["From"] or "")))    
    asunto_crudo = mensaje["Subject"] or ""
    asunto = " ".join(str(make_header(decode_header(asunto_crudo))).split())
    
    info = msg[0][0] + (msg[1] if len(msg) > 1 else b"")
    leido = b"\\Seen" in info

    filas.append({
        "id": id_correo.decode(),
        "remitente": remitente,
        "asunto": asunto,
        "leido":leido,
    })

correo.logout()

os.makedirs("datos", exist_ok=True)
df = pd.DataFrame(filas)
df.to_csv("datos/correos.csv", index=False, encoding="utf-8-sig")

print(f"Guardados {len(df)} correos en datos/correos.csv")
print(df.head())
print(df["leido"].value_counts())










