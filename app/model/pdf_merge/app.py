#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import importlib.util
from pathlib import Path
from pypdf import PdfWriter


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
# MERGE FUNCTION
# ===========================
def merge_pdfs(input_dir: Path, output_file: Path) -> None:
    pdf_files = sorted([f for f in input_dir.glob("*.pdf") if f.is_file()])

    if not pdf_files:
        print(f"[!] Nenhum arquivo PDF encontrado em: {input_dir}")
        return

    print(f"Encontrados {len(pdf_files)} arquivo(s) PDF em: {input_dir}\n")

    writer = PdfWriter()
    merged_count = 0

    for pdf_file in pdf_files:
        try:
            print(f"Adicionando: {pdf_file.name}")
            writer.append(str(pdf_file))
            merged_count += 1
        except Exception as e:
            print(f"  [ERRO] Falha ao adicionar {pdf_file.name}: {e}")

    if merged_count == 0:
        print("\n[!] Nenhum PDF pôde ser mesclado.")
        return

    with open(output_file, "wb") as f:
        writer.write(f)

    total_pages = len(writer.pages)
    writer.close()

    size_kb = output_file.stat().st_size / 1024
    print(
        f"\n[OK] {merged_count} arquivo(s) mesclado(s) com sucesso!"
        f"\n     Arquivo salvo: {output_file.name}"
        f"\n     Total de páginas: {total_pages}"
        f"\n     Tamanho final: {size_kb:.1f} KB"
    )


# ===========================
# MAIN
# ===========================
def main():
    app_name = "PDFMerge"
    input_dir, output_dir = get_io_paths(app_name)
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "merged.pdf"
    merge_pdfs(input_dir, output_file)


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
