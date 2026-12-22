# -*- coding: utf-8 -*-
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

routes = [
    {
        "app": "Demo",
        "title": "Demo - Test Environment (Requests & BS4)",
        "about": "Testa se o ambiente virtual e as bibliotecas requests e beautifulsoup4 estão funcionando corretamente.",
        "script": str(BASE_DIR / "app" / "model" / "demo" / "app.py"),
        "input": {"path": ""},
        "output": {"path": ""},
    },
    {
        "app": "ProjectTree",
        "title": "Project Tree Generate",
        "about": "Gera a árvore do projeto num arquivo .md",
        "script": str(BASE_DIR / "app" / "builder" / "tree.py"),
        "input": {"path": ""},
        "output": {"path": str(BASE_DIR)},
    },
    {
        "app": "PDFCompress",
        "title": "PDF - Compress PDF Files",
        "about": "Comprime e reduz o tamanho de arquivos PDF através da rasterização de páginas e otimização JPEG.",
        "script": str(BASE_DIR / "app" / "model" / "pdf_compress" / "app.py"),
        "input": {"path": str(BASE_DIR / "data" / "input" / "pdf_compress")},
        "output": {"path": str(BASE_DIR / "data" / "output" / "pdf_compress")},
    },
    {
        "app": "PDFMerge",
        "title": "PDF - Merge Multiple Files",
        "about": "Junta (mescla) múltiplos arquivos PDF de uma pasta em um único documento ordenado alfabeticamente.",
        "script": str(BASE_DIR / "app" / "model" / "pdf_merge" / "app.py"),
        "input": {"path": str(BASE_DIR / "data" / "input" / "pdf_merge")},
        "output": {"path": str(BASE_DIR / "data" / "output" / "pdf_merge")},
    },
    {
        "app": "PDFProtectMultiple",
        "title": "PDF - Protect Multiple Files (AES-256)",
        "about": "Protege vários arquivos PDF em lote adicionando senhas de usuário e proprietário com criptografia AES-256.",
        "script": str(BASE_DIR / "app" / "model" / "pdf_protect_multiple" / "app.py"),
        "input": {"path": str(BASE_DIR / "data" / "input" / "pdf_protect")},
        "output": {"path": str(BASE_DIR / "data" / "output" / "pdf_protect")},
    },
    {
        "app": "PDFProtectSingle",
        "title": "PDF - Protect Single File",
        "about": "Protege um arquivo PDF individualmente com senha de usuário e senha de proprietário.",
        "script": str(BASE_DIR / "app" / "model" / "pdf_protect_single" / "app.py"),
        "input": {"path": str(BASE_DIR / "data" / "input" / "pdf_protect")},
        "output": {"path": str(BASE_DIR / "data" / "output" / "pdf_protect")},
    },
    {
        "app": "PDFRotate",
        "title": "PDF - Rotate Pages",
        "about": "Gira páginas específicas ou todas as páginas de um arquivo PDF em múltiplos de 90 graus.",
        "script": str(BASE_DIR / "app" / "model" / "pdf_rotate" / "app.py"),
        "input": {"path": str(BASE_DIR / "data" / "input" / "pdf_rotate")},
        "output": {"path": str(BASE_DIR / "data" / "output" / "pdf_rotate")},
    },
    {
        "app": "PDFZipper",
        "title": "PDF - Zip Files by Size Limit",
        "about": "Agrupa e compacta arquivos PDF em volumes ZIP respeitando o limite máximo de tamanho por arquivo (15 MB).",
        "script": str(BASE_DIR / "app" / "model" / "pdf_zip" / "app.py"),
        "input": {"path": str(BASE_DIR / "data" / "input" / "pdf_zip")},
        "output": {"path": str(BASE_DIR / "data" / "output" / "pdf_zip")},
    },
]
