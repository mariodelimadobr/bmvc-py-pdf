#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import argparse
import importlib.util
from pathlib import Path


# ===========================
# LOAD ROUTES
# ===========================
def load_routes_module() -> list:
    root = Path(__file__).resolve().parents[2]
    routes_path = root / "app" / "builder" / "routes.py"
    if not routes_path.exists():
        raise FileNotFoundError(f"routes.py não encontrado em {routes_path}")

    spec = importlib.util.spec_from_file_location("routes", str(routes_path))
    if spec is None or spec.loader is None:
        raise ImportError("Falha ao criar ModuleSpec para routes.py")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore
    return getattr(module, "routes", [])


def get_route_config(app_name: str) -> dict:
    routes = load_routes_module()
    for r in routes:
        if r.get("app", "") == app_name:
            return r
    raise RuntimeError(f"Rota não encontrada para {app_name}")


# ===========================
# TREE GENERATOR
# ===========================
def generate_tree(
    directory: str,
    file_handler,
    prefix: str = "",
    is_last: bool = True,
    ignore_paths=None,
    max_depth=None,
    current_depth: int = 0,
):
    if ignore_paths is None:
        ignore_paths = [
            ".git",
            "__pycache__",
            ".idea",
            ".vscode",
            "venv",
            "env",
            ".env",
            "node_modules",
        ]

    if max_depth is not None and current_depth > max_depth:
        return

    branch = "└── " if is_last else "├── "
    base_name = os.path.basename(os.path.abspath(directory))
    file_handler.write(f"{prefix}{branch}{base_name}\n")
    next_prefix = prefix + ("    " if is_last else "│   ")

    try:
        items = list(os.scandir(directory))
        items.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
        items = [item for item in items if item.name not in ignore_paths]
        filtered_items = [
            item for item in items if item.is_dir() or item.name.endswith(".py")
        ]

        for i, item in enumerate(filtered_items):
            is_last_item = i == len(filtered_items) - 1
            if item.is_dir():
                generate_tree(
                    item.path,
                    file_handler,
                    prefix=next_prefix,
                    is_last=is_last_item,
                    ignore_paths=ignore_paths,
                    max_depth=max_depth,
                    current_depth=current_depth + 1,
                )
            else:
                file_handler.write(
                    f"{next_prefix}{'└── ' if is_last_item else '├── '}{item.name}\n"
                )

    except PermissionError:
        file_handler.write(f"{next_prefix}[Acesso negado]\n")
    except Exception as e:
        file_handler.write(f"{next_prefix}[Erro: {str(e)}]\n")


# ===========================
# MAIN
# ===========================
def main():
    app_name = "ProjectTree"
    route = get_route_config(app_name)

    input_path_str = route.get("input", {}).get("path", "")
    output_path_str = route.get("output", {}).get("path", "")

    if not output_path_str:
        raise RuntimeError(f"'output.path' não configurado na rota '{app_name}'.")

    output_dir = Path(output_path_str)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Se input.path estiver vazio, escaneia o próprio output_dir (BASE_DIR)
    default_scan_dir = Path(input_path_str) if input_path_str else output_dir

    parser = argparse.ArgumentParser(
        description=route.get(
            "about", "Gerador de árvore de diretórios para projetos Python"
        )
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=str(default_scan_dir),
        help=f"Caminho do diretório a ser explorado (padrão: {default_scan_dir})",
    )
    parser.add_argument(
        "-d",
        "--depth",
        type=int,
        default=None,
        help="Profundidade máxima da árvore (padrão: sem limite)",
    )
    parser.add_argument(
        "-i", "--ignore", nargs="+", default=None, help="Pastas a ignorar"
    )

    args = parser.parse_args()

    if not os.path.isdir(args.path):
        print(f"[ERRO] '{args.path}' não é um diretório válido.")
        return

    output_file = output_dir / "project_tree.md"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write(f"# {route.get('title', 'Project Tree')}\n\n")
        file.write(
            f"Árvore do projeto em `{args.path}` (apenas diretórios e arquivos `.py`):\n\n"
        )
        file.write("```text\n")
        generate_tree(args.path, file, ignore_paths=args.ignore, max_depth=args.depth)
        file.write("```\n")

    print(f"[OK] Árvore gerada com sucesso em: {output_file}")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
