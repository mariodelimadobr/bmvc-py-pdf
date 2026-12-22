#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import importlib.util
from pathlib import Path
from pypdf import PdfReader, PdfWriter


# ===========================
# LOAD ROUTES
# ===========================
def load_routes_module() -> list:
    root = Path(__file__).parents[3]
    routes_path = root / "app" / "builder" / "routes.py"
    if not routes_path.exists():
        raise FileNotFoundError(f"routes.py não encontrado em {routes_path}")

    spec = importlib.util.spec_from_file_location("routes", str(routes_path))
    if spec is None or spec.loader is None:
        raise ImportError("Falha ao criar ModuleSpec para routes.py")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore
    return getattr(module, "routes", [])


def get_io_paths(app_name: str) -> tuple[Path, Path]:
    routes = load_routes_module()
    for r in routes:
        if r.get("app", "") == app_name:
            return Path(r["input"]["path"]), Path(r["output"]["path"])
    raise RuntimeError(f"Rota não encontrada para {app_name}")


# ===========================
# PROTECT FUNCTION
# ===========================
def protect_files(
    input_dir: Path,
    output_dir: Path,
    psw_user: str,
    psw_owner: str,
) -> None:
    pdf_files = sorted([f for f in input_dir.glob("*.pdf") if f.is_file()])

    if not pdf_files:
        print(f"[!] Nenhum arquivo PDF encontrado em: {input_dir}")
        return

    print(f"\nEncontrados {len(pdf_files)} arquivo(s) PDF em: {input_dir}\n")

    pdfs_processed = 0
    for file in pdf_files:
        try:
            print(f"Protegendo: {file.name} ...")
            reader = PdfReader(str(file))
            writer = PdfWriter()

            for page in reader.pages:
                writer.add_page(page)

            writer.encrypt(
                user_password=psw_user,
                owner_password=psw_owner,
                algorithm="AES-256",
            )

            output_filepath = output_dir / f"{file.stem}-protected.pdf"
            with open(output_filepath, "wb") as f:
                writer.write(f)

            pdfs_processed += 1
            print(f"  [OK] Salvo: {output_filepath.name}")

        except Exception as e:
            print(f"  [ERRO] {file.name}: {e}")

    print(
        f"\nConcluído! {pdfs_processed}/{len(pdf_files)} PDF(s) protegido(s) com AES-256."
    )


# ===========================
# MAIN
# ===========================
def main():
    app_name = "PDFProtectMultiple"
    input_dir, output_dir = get_io_paths(app_name)
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=== PDF Protect Multiple Files (AES-256) ===")
    psw_user = (
        input("Senha de usuário para abrir os PDFs (Enter = '1234'): ").strip()
        or "1234"
    )
    psw_owner = (
        input("Senha de proprietário / permissões (Enter = mesma senha): ").strip()
        or psw_user
    )

    protect_files(input_dir, output_dir, psw_user, psw_owner)


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
