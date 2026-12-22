# Python PDF Manager

Aplicação em Python com interface gráfica (Tkinter) para gerenciamento e manipulação de arquivos PDF, organizada em uma arquitetura modular inspirada no padrão MVC.

## Funcionalidades

A interface principal exibe os aplicativos registrados em `app/builder/routes.py` em formato de cards com filtro de busca em tempo real, botões para abrir as pastas de **Input** e **Output**, botão **About** e execução direta em janela de console dedicada:

- **Demo (`demo/app.py`)** — Script de teste para validar o ambiente virtual e requisições web.
- **PDF Compress (`pdf_compress/app.py`)** — Compressão inteligente de PDFs (testa otimização *lossless* e rasterização JPEG, mantendo sempre o menor arquivo).
- **PDF Merge (`pdf_merge/app.py`)** — Mescla múltiplos arquivos PDF em ordem alfabética em um único documento (`merged.pdf`).
- **PDF Protect Multiple (`pdf_protect_multiple/app.py`)** — Protege vários PDFs em lote com senha de usuário e proprietário usando criptografia **AES-256**.
- **PDF Protect Single (`pdf_protect_single/app.py`)** — Protege um arquivo PDF específico escolhido via terminal com criptografia **AES-256**.
- **PDF Rotate (`pdf_rotate/app.py`)** — Gira páginas específicas ou todas as páginas de um PDF em múltiplos de 90°.
- **PDF Zipper (`pdf_zip/app.py`)** — Agrupa e compacta arquivos PDF em volumes `.zip` respeitando um limite máximo em MB.
- **Project Tree (`app/builder/tree.py`)** — Gera automaticamente a árvore de diretórios do projeto em Markdown (`project_tree.md`).

## Estrutura do Projeto

```text
bmvc-py-pdf/
├── app/
│   ├── builder/
│   │   ├── routes.py                     # Registro central de apps, títulos, descrições e rotas
│   │   └── tree.py                       # Gerador da árvore do projeto em Markdown
│   ├── controller/
│   │   └── interface.py                  # Lógica de filtro, execução, abertura de pastas e About
│   ├── model/
│   │   ├── demo/
│   │   │   └── app.py
│   │   ├── pdf_compress/
│   │   │   └── app.py
│   │   ├── pdf_merge/
│   │   │   └── app.py
│   │   ├── pdf_protect_multiple/
│   │   │   └── app.py
│   │   ├── pdf_protect_single/
│   │   │   └── app.py
│   │   ├── pdf_rotate/
│   │   │   └── app.py
│   │   └── pdf_zip/
│   │       └── app.py
│   └── view/
│       └── interface.py                  # Interface gráfica em Tkinter
├── data/
│   ├── input/                            # Pastas de entrada dos arquivos PDF
│   │   ├── pdf_compress/
│   │   ├── pdf_merge/
│   │   ├── pdf_protect/
│   │   ├── pdf_rotate/
│   │   └── pdf_zip/
│   └── output/                           # Pastas de saída dos arquivos processados
│       ├── pdf_compress/
│       ├── pdf_merge/
│       ├── pdf_protect/
│       ├── pdf_rotate/
│       └── pdf_zip/
├── .gitignore
├── app_run.ps1
├── index.py                              # Ponto de entrada que inicia a interface gráfica
├── project_tree.md
├── README.md
└── requirements.txt
```

## Pré-requisitos

- **Python 3.10+** instalado no Windows.
  - Durante a instalação, marque obrigatoriamente a opção **`Add python.exe to PATH`**.
  - Para confirmar a instalação, abra o PowerShell e execute:
    ```powershell
    python --version
    ```

## Como Baixar e Configurar no Windows

### 1. Baixar e descompactar (ou clonar)

- **Opção A — Download em ZIP:**
  1. No repositório do GitHub, clique em **Code** > **Download ZIP**.
  2. Extraia o arquivo compactado para `C:\bmvc-py-pdf` (certifique-se de que o arquivo `index.py` fique diretamente dentro de `C:\bmvc-py-pdf\`).

- **Opção B — Clonar com Git:**
  ```powershell
  cd C:\
  git clone https://github.com/SEU-USUARIO/bmvc-py-pdf.git
  cd C:\bmvc-py-pdf
  ```

### 2. Criar e ativar o ambiente virtual (`venv`)

Abra o PowerShell (ou o terminal integrado do VS Code) dentro da pasta `C:\bmvc-py-pdf` e execute:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Quando o ambiente estiver ativo, aparecerá `(venv)` no início da linha do terminal.

> **Dica:** Caso o PowerShell bloqueie a execução do `Activate.ps1`, libere apenas para o seu usuário atual com:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### 3. Atualizar o `pip` e instalar as dependências

Com o `(venv)` ativo, execute:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Dependências principais do `requirements.txt`:

```text
PyMuPDF
Pillow
pypdf
cryptography>=3.1
```

> Se você mantiver o script `app/model/demo/app.py`, instale também `requests` e `beautifulsoup4` (ou mantenha-os no `requirements.txt`).

## Como Executar

Com o `(venv)` ativado em `C:\bmvc-py-pdf`, inicie a interface gráfica:

```powershell
python index.py
```

1. Use o campo **Filter Apps:** para filtrar pelo nome ou título do aplicativo.
2. Clique em **Input** para abrir a pasta de entrada e coloque os arquivos PDF desejados.
3. Clique em **Run** para executar o script em uma janela de terminal separada e acompanhar o progresso.
4. Clique em **Output** para abrir a pasta com os arquivos gerados.
5. Clique em **About** para ver a descrição e o caminho do script.

## Observações

- As pastas `data/input/youtube_transcript` e `data/output/youtube_transcript` (caso não sejam mais usadas neste repositório) podem ser removidas manualmente.
- Os arquivos de entrada/saída em `data/` e a pasta `venv/` não devem ser enviados ao GitHub (mantenha-os listados no `.gitignore`).
