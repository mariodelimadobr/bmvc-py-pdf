#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ==================================================================
# YouTubeTranscriptionExtractor
# Extrai transcrição (opcionalmente traduzida) de vídeos do YouTube
# ==================================================================

import sys
import re
import csv
import json
import importlib.util

# pyright: reportPrivateImportUsage=false
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter
from deep_translator import GoogleTranslator


# ===========================
# LOAD ROUTES.PY
# ===========================
def load_routes_module() -> list:
    try:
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
    except Exception as e:
        print(f"[!] Erro ao carregar routes.py: {e}")
        sys.exit(1)


def get_defaults_from_routes(app_name: str) -> tuple[Path, Path]:
    routes = load_routes_module()
    for r in routes:
        if r.get("app", "") == app_name:
            return Path(r["input"]["path"]), Path(r["output"]["path"])
    raise RuntimeError(f"Rota não encontrada para {app_name}")


# ===========================
# CONFIG
# ===========================
APP_NAME = "YouTubeTranscriptionExtractor"

input_dir, output_dir = get_defaults_from_routes(APP_NAME)
input_dir.mkdir(parents=True, exist_ok=True)
output_dir.mkdir(parents=True, exist_ok=True)

# ========================
# Fonte de vídeos para teste
# ========================
ARRAY_SEARCH = {
    "Y0jSAWImghA": [
        "Titulo Original 1",
        "Titulo Personalizado 1",
        True,
    ],
    "iVTIBlnB83A": [
        "Titulo Original 2",
        "Titulo Personalizado 2",
        False,
    ],
    "N5qRlJEDE7Y": [
        "Titulo Original 3",
        "Titulo Personalizado 3",
        True,
    ],
}


# ===========================
# FUNCTIONS
# ===========================
def sync_json_to_csv():
    json_file = input_dir / "videos.json"
    csv_file = input_dir / "videos.csv"

    if not json_file.exists():
        return

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                print("[!] Formato inválido no videos.json.")
                return

        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(
                [
                    "video_id",
                    "title_original",
                    "title_personalizado",
                    "enable_transcript",
                ]
            )
            for video_id, titles in data.items():
                if isinstance(titles, list) and len(titles) >= 3:
                    writer.writerow([video_id, titles[0], titles[1], str(titles[2])])

        print(
            f"[OK] videos.csv atualizado com base no videos.json ({len(data)} registros)."
        )

    except Exception as e:
        print(f"[!] Erro ao sincronizar JSON para CSV: {e}")


def charge_external_source() -> dict:
    json_file = input_dir / "videos.json"
    csv_file = input_dir / "videos.csv"
    data = {}
    if json_file.exists():
        with open(json_file, "r", encoding="utf-8") as f:
            raw = json.load(f)
            for k, v in raw.items():
                if isinstance(v, list):
                    title_original = v[0] if len(v) > 0 else ""
                    title_custom = v[1] if len(v) > 1 else ""
                    enable_transcript = v[2] if len(v) > 2 else True
                    data[k] = [title_original, title_custom, enable_transcript]
    elif csv_file.exists():
        with open(csv_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                video_id = row.get("video_id", "").strip()
                title_original = row.get("title_original", "").strip()
                title_custom = row.get("title_personalizado", "").strip()
                enable_transcript = (
                    row.get("enable_transcript", "true").strip().lower() == "true"
                )
                if video_id:
                    data[video_id] = [title_original, title_custom, enable_transcript]
    else:
        print(
            f"[!] Nenhum arquivo videos.json ou videos.csv encontrado em: {input_dir}"
        )
        print(
            "    Copie 'videos.json.example' para 'videos.json' ou use a fonte interna."
        )
    return data


def extract_transcription(
    video_id: str, traduzir: bool = False, idioma_destino: str = "pt"
) -> str:
    """
    Extrai a transcrição de um vídeo YouTube.
    Compatível com youtube-transcript-api v1.2.2.
    """
    try:
        ytt_api = YouTubeTranscriptApi()
        transcripts_list = ytt_api.list(video_id)

        selected = None
        for t in transcripts_list:
            if t.language_code in ("pt", "pt-BR"):
                selected = t
                break
        if selected is None:
            selected = next(iter(transcripts_list))

        transcript_data = selected.fetch()

        if not traduzir:
            formatter = TextFormatter()
            return formatter.format_transcript(transcript_data)

        texto_original = " ".join([t.text for t in transcript_data])

        def dividir_em_blocos(texto, limite=4500):
            palavras = texto.split()
            blocos, atual, total = [], [], 0
            for palavra in palavras:
                total += len(palavra) + 1
                if total >= limite:
                    blocos.append(" ".join(atual))
                    atual, total = [palavra], len(palavra) + 1
                else:
                    atual.append(palavra)
            if atual:
                blocos.append(" ".join(atual))
            return blocos

        blocos = dividir_em_blocos(texto_original)
        traduzidos = [
            GoogleTranslator(source="auto", target=idioma_destino).translate(bloco)
            for bloco in blocos
        ]
        return "\n".join(traduzidos)

    except Exception as e:
        return f"Erro ao extrair transcrição: {str(e)}"


def save_transcription(video_id: str, titulo_custom: str, conteudo: str, idioma: str):
    nome_limpo = re.sub(
        r"\s+", " ", re.sub(r"[^\w\-]", " ", titulo_custom.strip())
    ).strip()
    nome_arquivo = f"{nome_limpo} - video {video_id} - transcricao {idioma}.txt"
    caminho = output_dir / nome_arquivo
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"  [OK] Transcrição salva em: {caminho.name}")


# ===========================
# EXECUTE
# ===========================
def main():
    print("=== YouTube Transcription Extractor ===\n")

    source_choice = (
        input("Usar fonte externa videos.json/csv? (S/n) [Enter = S]: ").strip().lower()
        or "s"
    )
    use_internal = source_choice == "n"

    translate_choice = (
        input("Traduzir transcrição automaticamente? (s/N) [Enter = N]: ")
        .strip()
        .lower()
        or "n"
    )
    translate_transcript = translate_choice == "s"

    output_lang = (
        input("Idioma de destino (ex: pt, en, it) [Enter = pt]: ").strip() or "pt"
    )

    if not use_internal:
        sync_json_to_csv()

    array_videos = ARRAY_SEARCH if use_internal else charge_external_source()
    if not array_videos:
        return

    print()
    for video_id, titulos in array_videos.items():
        if len(titulos) < 3 or not titulos[2]:
            continue
        titulo_original, titulo_custom, _ = titulos
        print(f"Processando: {titulo_custom} ({video_id}) ...")
        try:
            texto = extract_transcription(video_id, translate_transcript, output_lang)
            if not texto.startswith("Erro"):
                save_transcription(video_id, titulo_custom, texto, output_lang)
            else:
                print(f"  [X] {titulo_original}: {texto}")
        except Exception as e:
            print(f"  [!] Erro geral em {video_id} - {titulo_original}: {e}")

    print("\nProcesso concluído.")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
