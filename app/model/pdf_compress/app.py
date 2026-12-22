#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import io
import shutil
import importlib.util
from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image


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
# COMPRESS FUNCTIONS
# ===========================
def compress_lossless(input_path: Path, output_path: Path) -> int:
    """Otimiza estrutura interna, remove lixo e compacta fluxos sem rasterizar texto."""
    doc = fitz.open(str(input_path))
    doc.save(
        str(output_path),
        garbage=4,  # remove objetos não utilizados e duplicados
        deflate=True,  # compacta streams
        clean=True,  # limpa sintaxe do PDF
    )
    doc.close()
    return output_path.stat().st_size


def compress_raster(
    input_path: Path,
    output_path: Path,
    dpi: int = 120,
    quality: int = 60,
) -> int:
    """Rasteriza páginas para JPEG (útil para PDFs pesados/escaneados com imagens)."""
    src_doc = fitz.open(str(input_path))
    out_doc = fitz.open()

    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)

    for page_index in range(len(src_doc)):
        page = src_doc[page_index]
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", (int(pix.width), int(pix.height)), pix.samples)

        img_bytes_io = io.BytesIO()
        img.save(img_bytes_io, format="JPEG", quality=quality, optimize=True)
        img_bytes = img_bytes_io.getvalue()

        img_pdf = fitz.open("pdf", fitz.open("jpeg", img_bytes).convert_to_pdf())
        out_page = out_doc.new_page(
            width=img_pdf[0].rect.width, height=img_pdf[0].rect.height
        )
        out_page.show_pdf_page(out_page.rect, img_pdf, 0)

    out_doc.save(str(output_path), garbage=4, deflate=True)
    out_doc.close()
    src_doc.close()
    return output_path.stat().st_size


def smart_pdf_compress(
    input_path: Path,
    output_path: Path,
    dpi: int = 120,
    quality: int = 60,
) -> tuple[str, int, int]:
    """
    Testa otimização lossless e rasterização, e escolhe sempre o MENOR arquivo.
    Se nenhum for menor que o original, copia o original sem aumentar o tamanho.
    """
    orig_size = input_path.stat().st_size
    tmp_lossless = output_path.with_suffix(".lossless.tmp")
    tmp_raster = output_path.with_suffix(".raster.tmp")

    candidates = []

    try:
        # 1. Tenta otimização sem perda (preserva texto vetorial)
        size_lossless = compress_lossless(input_path, tmp_lossless)
        candidates.append(("lossless", size_lossless, tmp_lossless))

        # 2. Tenta rasterização (ótimo para PDFs escaneados / imagens pesadas)
        size_raster = compress_raster(input_path, tmp_raster, dpi=dpi, quality=quality)
        candidates.append(("raster", size_raster, tmp_raster))

        # Escolhe o menor candidato
        best_mode, best_size, best_path = min(candidates, key=lambda x: x[1])

        if best_size < orig_size:
            shutil.move(str(best_path), str(output_path))
            return best_mode, orig_size, best_size
        else:
            shutil.copy2(str(input_path), str(output_path))
            return "original (já otimizado)", orig_size, orig_size

    finally:
        # Limpa arquivos temporários
        for tmp in (tmp_lossless, tmp_raster):
            if tmp.exists():
                tmp.unlink()


# ===========================
# MAIN
# ===========================
def format_size(size_bytes: int) -> str:
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


def main():
    app_name = "PDFCompress"
    input_dir, output_dir = get_io_paths(app_name)
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted([f for f in input_dir.glob("*.pdf") if f.is_file()])

    if not pdf_files:
        print(f"[!] Nenhum arquivo PDF encontrado em: {input_dir}")
        return

    print(f"Encontrados {len(pdf_files)} arquivo(s) PDF em: {input_dir}\n")

    for pdf_file in pdf_files:
        output_file = output_dir / f"{pdf_file.stem}-compressed.pdf"
        print(f"Processando: {pdf_file.name} ...")
        try:
            mode, orig_size, final_size = smart_pdf_compress(
                pdf_file, output_file, dpi=120, quality=60
            )
            diff_pct = ((final_size - orig_size) / orig_size * 100) if orig_size else 0
            print(
                f"  [OK] {output_file.name} | Modo: {mode} | "
                f"{format_size(orig_size)} -> {format_size(final_size)} ({diff_pct:+.1f}%)"
            )
        except Exception as e:
            print(f"  [ERRO] {pdf_file.name}: {e}")

    print("\nProcessamento concluído.")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
