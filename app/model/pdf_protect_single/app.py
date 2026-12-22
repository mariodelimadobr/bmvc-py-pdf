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
def protect_single_file(
    input_file: Path,
    output_file: Path,
    user_password: str,
    owner_password: str,
) -> None:
    reader = PdfReader(str(input_file))
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt(
        user_password=user_password,
        owner_password=owner_password,
        algorithm="AES-256",
    )

    with open(output_file, "wb") as f:
        writer.write(f)

    print(f"\n[OK] PDF protegido salvo em: {output_file.name}")


# ===========================
# MAIN
# ===========================
def main():
    app_name = "PDFProtectSingle"
    input_dir, output_dir = get_io_paths(app_name)
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted([f for f in input_dir.glob("*.pdf") if f.is_file()])

    if not pdf_files:
        print(f"[!] Nenhum arquivo PDF encontrado em: {input_dir}")
        return

    print("=== PDF Protect Single File (AES-256) ===\n")
    print("Arquivos disponíveis:")
    for idx, f in enumerate(pdf_files, start=1):
        print(f"  [{idx}] {f.name}")

    choice = (
        input("\nEscolha o número do arquivo para proteger (Enter = 1): ").strip()
        or "1"
    )
    if not choice.isdigit() or not (1 <= int(choice) <= len(pdf_files)):
        print("[!] Opção inválida.")
        return

    selected_file = pdf_files[int(choice) - 1]
    output_file = output_dir / f"{selected_file.stem}-psw.pdf"

    psw_user = (
        input("Senha de usuário para abrir o PDF (Enter = '1234'): ").strip() or "1234"
    )
    psw_owner = (
        input("Senha de proprietário / permissões (Enter = mesma senha): ").strip()
        or psw_user
    )

    try:
        protect_single_file(selected_file, output_file, psw_user, psw_owner)
    except Exception as e:
        print(f"\n[ERRO] Falha ao proteger {selected_file.name}: {e}")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
