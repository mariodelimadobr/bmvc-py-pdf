# Python PDF Manager & Utilities

Estrutura modular de scripts em Python para manipulação de arquivos PDF, envio de e-mails multilíngues e extração/tradução de transcrições do YouTube.

## Estrutura de Pastas

```text
C:\python-pdf-manager\
├── app/
│   ├── builder/
│   │   └── routes.py                     # Configuração central de rotas (input/output)
│   └── model/
│       ├── demo/
│       │   └── app.py                    # Teste de ambiente (requests + beautifulsoup4)
│       ├── pdf_compress/
│       │   └── app.py                    # Compressão de PDF (PyMuPDF + Pillow)
│       ├── pdf_merge/
│       │   └── app.py                    # Mesclagem de múltiplos PDFs (PyPDF2)
│       ├── pdf_protect_multiple/
│       │   └── app.py                    # Proteção de PDFs em lote com senha AES-256 (pypdf)
│       ├── pdf_protect_single/
│       │   └── app.py                    # Proteção individual de PDF com senha (pypdf)
│       ├── pdf_rotate/
│       │   └── app.py                    # Rotação de páginas de PDF (pypdf)
│       ├── pdf_zip/
│       │   └── app.py                    # Agrupamento e compactação de PDFs em volumes ZIP
│       ├── send_mail_translate/
│       │   ├── app.py                    # Envio de e-mails traduzidos via SMTP SSL
│       │   └── mailing.csv.example       # Exemplo de lista de destinatários
│       └── youtube_transcript/
│           └── app.py                    # Extração e tradução de transcrições do YouTube
├── data/
│   ├── input/                            # Diretórios de entrada (ignorados no Git)
│   └── output/                           # Diretórios de saída (ignorados no Git)
├── .gitignore
├── app_run.ps1                           # Script auxiliar PowerShell para rodar usando o venv
├── README.md
└── requirements.txt
```

## Configuração no Windows

1. Extraia este projeto em `C:\python-pdf-manager`.
2. Abra o PowerShell ou o terminal do VS Code na pasta do projeto e crie o ambiente virtual:
   ```powershell
   python -m venv venv
   ```
3. Ative o ambiente virtual:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
4. Atualize o `pip` e instale as dependências:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Como Executar os Scripts

Você pode executar diretamente com o ambiente virtual ativo ou utilizando o script `app_run.ps1`:

```powershell
# Teste de ambiente (Demo)
.\app_run.ps1 .\app\model\demo\app.py

# PDF Compress
.\app_run.ps1 .\app\model\pdf_compress\app.py

# PDF Merge
.\app_run.ps1 .\app\model\pdf_merge\app.py

# PDF Protect Multiple Files
.\app_run.ps1 .\app\model\pdf_protect_multiple\app.py

# PDF Protect Single File
.\app_run.ps1 .\app\model\pdf_protect_single\app.py

# PDF Rotate Pages
.\app_run.ps1 .\app\model\pdf_rotate\app.py

# PDF Zip Files (usa app/builder/routes.py)
.\app_run.ps1 .\app\model\pdf_zip\app.py

# Send Mail & Translate (copie mailing.csv.example para mailing.csv)
.\app_run.ps1 .\app\model\send_mail_translate\app.py

# YouTube Transcript API (usa app/builder/routes.py)
.\app_run.ps1 .\app\model\youtube_transcript\app.py
```
