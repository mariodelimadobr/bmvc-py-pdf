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
# ROTATE CLASS
# ===========================
class PDFRotatePages:
    def __init__(self, input_path: Path):
        """Carrega o arquivo PDF na memória."""
        self.input_path = input_path
        self.reader = PdfReader(str(input_path))
        self.writer = PdfWriter()

        for page in self.reader.pages:
            self.writer.add_page(page)

    @property
    def total_pages(self) -> int:
        """Retorna o total de páginas do PDF."""
        return len(self.writer.pages)

    def rotate_pages(self, pages, angle: int):
        """
        Gira as páginas especificadas.
        :param pages: Lista de números de página (base 1, ex: [1, 3]) ou 'all'.
        :param angle: Ângulo em graus (múltiplo de 90). Positivo = sentido horário.
        """
        if angle % 90 != 0:
            raise ValueError("O ângulo deve ser um múltiplo de 90 graus.")

        if pages == "all":
            indices = range(self.total_pages)
        else:
            indices = [p - 1 for p in pages if 1 <= p <= self.total_pages]

        for idx in indices:
            self.writer.pages[idx].rotate(angle)

        return self

    def save(self, output_path: Path):
        """Salva as alterações em um novo arquivo PDF."""
        with open(output_path, "wb") as output_file:
            self.writer.write(output_file)
        print(f"  [OK] Salvo: {output_path.name}")


# ===========================
# MAIN
# ===========================
def main():
    app_name = "PDFRotate"
    input_dir, output_dir = get_io_paths(app_name)
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted([f for f in input_dir.glob("*.pdf") if f.is_file()])

    if not pdf_files:
        print(f"[!] Nenhum arquivo PDF encontrado em: {input_dir}")
        return

    print("=== PDF Rotate Pages ===\n")
    print("Arquivos disponíveis:")
    for idx, f in enumerate(pdf_files, start=1):
        print(f"  [{idx}] {f.name}")

    choice = input("\nEscolha o número do arquivo (Enter = 1): ").strip() or "1"
    if not choice.isdigit() or not (1 <= int(choice) <= len(pdf_files)):
        print("[!] Opção inválida.")
        return

    selected_file = pdf_files[int(choice) - 1]
    pdf = PDFRotatePages(selected_file)
    print(f"\nArquivo: {selected_file.name} ({pdf.total_pages} página(s))")

    pages_input = (
        input("Páginas para girar (ex: 1,3 ou 'all') [Enter = all]: ").strip() or "all"
    )
    if pages_input.lower() == "all":
        pages = "all"
    else:
        try:
            pages = [
                int(p.strip()) for p in pages_input.split(",") if p.strip().isdigit()
            ]
            if not pages:
                print("[!] Nenhuma página válida informada.")
                return
        except ValueError:
            print("[!] Formato de páginas inválido.")
            return

    angle_input = (
        input("Ângulo em graus (90, -90, 180, 270) [Enter = 90]: ").strip() or "90"
    )
    try:
        angle = int(angle_input)
        if angle % 90 != 0:
            print("[!] O ângulo precisa ser múltiplo de 90.")
            return
    except ValueError:
        print("[!] Ângulo inválido.")
        return

    output_file = output_dir / f"{selected_file.stem}-rotated.pdf"
    try:
        pdf.rotate_pages(pages=pages, angle=angle).save(output_file)
    except Exception as e:
        print(f"  [ERRO] {e}")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
