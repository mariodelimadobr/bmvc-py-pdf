# -*- coding: utf-8 -*-
import tkinter as tk
from app.controller.interface import InterfaceController


class InterfaceView:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.controller = InterfaceController()

        self.root.title("Python PDF Manager")
        self.root.geometry("820x680")
        self.root.minsize(640, 480)
        self.root.configure(bg="#f5f5f5")

        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *_: self.render_cards())

        self._build_top_bar()
        self._build_scrollable_area()
        self.render_cards()

    def _build_top_bar(self):
        top_frame = tk.Frame(self.root, bg="#f5f5f5", padx=12, pady=10)
        top_frame.pack(fill=tk.X)

        label = tk.Label(
            top_frame,
            text="Filter Apps:",
            bg="#f5f5f5",
            font=("Segoe UI", 10),
        )
        label.pack(side=tk.LEFT, padx=(0, 8))

        entry = tk.Entry(
            top_frame,
            textvariable=self.filter_var,
            font=("Segoe UI", 10),
            relief=tk.SOLID,
            bd=1,
        )
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=2)
        entry.focus_set()

    def _build_scrollable_area(self):
        container = tk.Frame(self.root, bg="#f5f5f5")
        container.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))

        self.canvas = tk.Canvas(container, bg="#f5f5f5", highlightthickness=0)
        scrollbar = tk.Scrollbar(
            container, orient=tk.VERTICAL, command=self.canvas.yview
        )

        self.cards_frame = tk.Frame(self.canvas, bg="#f5f5f5")
        self.cards_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.cards_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width),
        )

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Scroll com a roda do mouse
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def render_cards(self):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        query = self.filter_var.get()
        filtered_routes = self.controller.get_routes(query)

        if not filtered_routes:
            empty_label = tk.Label(
                self.cards_frame,
                text="Nenhum app encontrado para o filtro informado.",
                bg="#f5f5f5",
                fg="#666666",
                font=("Segoe UI", 10, "italic"),
                pady=20,
            )
            empty_label.pack(fill=tk.X)
            return

        for route in filtered_routes:
            self._create_card(route)

    def _create_card(self, route: dict):
        app_name = route.get("app", "App")
        title = route.get("title", app_name)
        input_path = route.get("input", {}).get("path", "")
        output_path = route.get("output", {}).get("path", "")

        card = tk.LabelFrame(
            self.cards_frame,
            text=app_name,
            bg="#f8f8f8",
            fg="#333333",
            font=("Segoe UI", 9),
            padx=12,
            pady=10,
            bd=1,
            relief=tk.GROOVE,
        )
        card.pack(fill=tk.X, pady=6, padx=2)

        # Título em negrito
        title_label = tk.Label(
            card,
            text=title,
            bg="#f8f8f8",
            fg="#000000",
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        )
        title_label.pack(fill=tk.X, pady=(0, 8))

        # Linha 1 de botões: Run, Input, Output
        btn_row = tk.Frame(card, bg="#f8f8f8")
        btn_row.pack(fill=tk.X, pady=(0, 5))

        btn_style = {
            "font": ("Segoe UI", 9),
            "relief": tk.GROOVE,
            "bd": 1,
            "bg": "#ffffff",
            "activebackground": "#e9e9e9",
            "padx": 10,
            "pady": 3,
            "cursor": "hand2",
        }

        tk.Button(
            btn_row,
            text="▶  Run",
            command=lambda r=route: self.controller.run_app(r),
            **btn_style,
        ).pack(side=tk.LEFT, padx=(0, 8))

        if input_path:
            tk.Button(
                btn_row,
                text="📁 Input",
                command=lambda p=input_path: self.controller.open_folder(p),
                **btn_style,
            ).pack(side=tk.LEFT, padx=(0, 8))

        if output_path:
            tk.Button(
                btn_row,
                text="📁 Output",
                command=lambda p=output_path: self.controller.open_folder(p),
                **btn_style,
            ).pack(side=tk.LEFT, padx=(0, 8))

        # Linha 2: botão About
        about_row = tk.Frame(card, bg="#f8f8f8")
        about_row.pack(fill=tk.X)

        tk.Button(
            about_row,
            text="ℹ  About",
            command=lambda r=route: self.controller.show_about(r),
            **btn_style,
        ).pack(side=tk.LEFT)


def start_interface():
    root = tk.Tk()
    InterfaceView(root)
    root.mainloop()
