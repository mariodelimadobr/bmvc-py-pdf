#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import zipfile
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import List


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
# CORE FUNCTIONS
# ===========================
def get_pdf_files(path: Path) -> List[Path]:
    return sorted([f for f in path.glob("*.pdf") if f.is_file()])


def calculate_zip_size(file_list: List[Path]) -> int:
    with TemporaryDirectory() as temp_dir:
        temp_zip_path = Path(temp_dir) / "temp.zip"
        with zipfile.ZipFile(temp_zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for file in file_list:
                zipf.write(file, arcname=file.name)
        return temp_zip_path.stat().st_size


def zip_pdfs(
    input_dir: Path, output_dir: Path, prefix: str, size_limit_mb: float
) -> None:
    files = get_pdf_files(input_dir)

    if not files:
        print(f"[!] Nenhum arquivo PDF encontrado em: {input_dir}")
        return

    size_limit_bytes = int(size_limit_mb * 1024 * 1024)
    print(f"\nEncontrados {len(files)} arquivo(s) PDF em: {input_dir}\n")

    folder_counter = 1
    while files:
        group = []
        for file in files:
            test_group = group + [file]
            zip_size = calculate_zip_size(test_group)

            if zip_size <= size_limit_bytes:
                group.append(file)
            else:
                break

        if not group:
            print(
                f"  [AVISO] {files[0].name} excede sozinho o limite de {size_limit_mb} MB compactado."
            )
            group = [files[0]]

        zip_filename = output_dir / f"{prefix}_{folder_counter:03}.zip"

        with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
            for file in group:
                zipf.write(file, arcname=file.name)

        final_mb = zip_filename.stat().st_size / (1024 * 1024)
        print(
            f"  [OK] {zip_filename.name} criado com {len(group)} arquivo(s) ({final_mb:.2f} MB)"
        )

        files = [f for f in files if f not in group]
        folder_counter += 1

    print("\nProcessamento concluído.")


# ===========================
# MAIN
# ===========================
def main():
    app_name = "PDFZipper"
    input_dir, output_dir = get_io_paths(app_name)
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=== PDF Zip Files ===")
    prefix = (
        input("Prefixo do nome do ZIP (Enter = 'pdfs_volume'): ").strip()
        or "pdfs_volume"
    )
    limit_input = input("Limite máximo por ZIP em MB (Enter = 15): ").strip() or "15"

    try:
        size_limit_mb = float(limit_input.replace(",", "."))
        if size_limit_mb <= 0:
            raise ValueError
    except ValueError:
        print("[!] Limite inválido. Informe um número maior que zero.")
        return

    zip_pdfs(input_dir, output_dir, prefix, size_limit_mb)


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
