# -*- coding: utf-8 -*-
import os
import sys
import subprocess
from pathlib import Path
from tkinter import messagebox

from app.builder.routes import routes


class InterfaceController:
    def get_routes(self, query: str = "") -> list:
        """Retorna as rotas filtradas por nome (app) ou título (title)."""
        term = query.strip().lower()
        if not term:
            return routes
        return [
            r
            for r in routes
            if term in r.get("app", "").lower() or term in r.get("title", "").lower()
        ]

    def run_app(self, route: dict):
        """Executa o script usando o mesmo interpretador Python do venv."""
        script_path = Path(route.get("script", ""))
        app_name = route.get("app", "App")

        if not script_path.exists():
            messagebox.showerror(
                "Erro",
                f"Script não encontrado para '{app_name}':\n{script_path}",
            )
            return

        try:
            creation_flags = 0
            if os.name == "nt":
                # Abre uma janela de console separada para visualizar logs e prints
                creation_flags = subprocess.CREATE_NEW_CONSOLE

            subprocess.Popen(
                [sys.executable, str(script_path)],
                cwd=str(script_path.parent),
                creationflags=creation_flags,
            )
        except Exception as e:
            messagebox.showerror(
                "Erro ao executar", f"Falha ao iniciar {app_name}:\n{e}"
            )

    def open_folder(self, folder_path: str):
        """Abre a pasta (input ou output) no explorador de arquivos do sistema."""
        if not folder_path:
            return

        path = Path(folder_path)
        path.mkdir(parents=True, exist_ok=True)

        try:
            if os.name == "nt":
                os.startfile(str(path))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as e:
            messagebox.showerror(
                "Erro", f"Não foi possível abrir a pasta:\n{path}\n\n{e}"
            )

    def show_about(self, route: dict):
        """Exibe os detalhes do app."""
        app_name = route.get("app", "App")
        title = route.get("title", "")
        about = route.get("about", "Sem descrição cadastrada.")
        script = route.get("script", "")

        msg = f"{title}\n\n{about}\n\nScript:\n{script}"
        messagebox.showinfo(f"About - {app_name}", msg)
