#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import importlib.util
from pathlib import Path
import requests
from bs4 import BeautifulSoup


# ===========================
# LOAD ROUTES
# ===========================
def load_routes_module() -> list:
    root = Path(__file__).resolve().parents[3]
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
# CORE FUNCTION
# ===========================
def test_environment(url: str = "https://example.com") -> None:
    print(f"Buscando informações de teste em: {url} ...\n")

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        page_title = (
            soup.title.string.strip()
            if soup.title and soup.title.string
            else "Título não encontrado"
        )

        print(f"  [OK] Título encontrado: '{page_title}'")
        print(
            "  [OK] Bibliotecas 'requests' e 'beautifulsoup4' funcionando perfeitamente."
        )

    except Exception as e:
        print(f"  [ERRO] Falha ao testar as bibliotecas: {e}")


# ===========================
# MAIN
# ===========================
def main():
    app_name = "Demo"
    route = get_route_config(app_name)

    print(f"=== {route.get('title', app_name)} ===\n")
    test_environment("https://example.com")
    print("\nProcessamento concluído.")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
