"""
============================================================================
 RUBÃO TEAM — COLETOR DE PESQUISA YOUTUBE
============================================================================
Objetivo
--------
Descobrir, ranquear e transcrever os ~50 vídeos mais relevantes do YouTube
sobre "Valores do Jiu-Jitsu", "Filosofia do Tatame" e "Drills Básicos de BJJ",
gerando uma base estruturada (JSON + CSV) para extrair padrões morais e
técnicos e documentar a metodologia escrita da Rubão Team.

Via legítima (importante)
-------------------------
Os Termos de Serviço do YouTube proíbem scraping não autorizado. Este script
usa a **YouTube Data API v3 (oficial)** para descoberta/ranqueamento e a
biblioteca **youtube-transcript-api** para legendas PÚBLICAS. Use o conteúdo
apenas para pesquisa interna e cite as fontes; não republique transcrições.

Instalação
----------
    pip install -r requirements.txt

Configuração
------------
Crie um arquivo `.env` ao lado deste script com:
    YOUTUBE_API_KEY=suachaveaqui
(Chave gratuita em https://console.cloud.google.com → ative "YouTube Data API v3")

Uso
---
    python coletor_youtube.py                 # execução padrão (50 vídeos)
    python coletor_youtube.py --total 30      # limita a 30 vídeos
    python coletor_youtube.py --sem-transcricao  # só metadados (economiza quota)

Saídas
------
    saida/rubao_pesquisa_youtube.json         # base completa (com transcrições)
    saida/rubao_pesquisa_youtube_resumo.csv   # planilha de conferência
============================================================================
"""

from __future__ import annotations

import os
import re
import csv
import json
import math
import time
import argparse
import logging
from pathlib import Path
from typing import Optional

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv é opcional; a env var pode vir do ambiente
    pass

# --------------------------------------------------------------------------- #
# Configuração
# --------------------------------------------------------------------------- #
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("coletor")

API_KEY = os.environ.get("YOUTUBE_API_KEY")

# Temas de pesquisa mapeados aos pilares da Metodologia GROUNDWORK.
# Cada tema tem várias queries para ampliar a cobertura antes do ranqueamento.
TEMAS: dict[str, list[str]] = {
    "valores": [
        "valores do jiu-jitsu",
        "respeito e humildade jiu jitsu",
        "disciplina jiu jitsu lições de vida",
        "bjj philosophy values respect",
    ],
    "filosofia_tatame": [
        "filosofia do tatame",
        "mentalidade jiu jitsu superação",
        "jiu jitsu mindset philosophy",
        "jiu jitsu para a vida fora do tatame",
    ],
    "drills_basicos": [
        "drills básicos jiu jitsu iniciante",
        "fundamentos bjj faixa branca",
        "solo drills bjj movimentos básicos",
        "bjj basic movements beginner drills",
    ],
}

PREF_LANGS_TRANSCRICAO = ["pt", "pt-BR", "en", "en-US"]
PREF_LANG_BUSCA = "pt"
MAX_POR_QUERY = 12          # busca ampla; o ranqueamento filtra depois
DEFAULT_TOTAL = 50          # nº final de vídeos
PAUSA_API = 0.3             # respeita rate limits (segundos)
SAIDA_DIR = Path(__file__).parent / "saida"


# --------------------------------------------------------------------------- #
# Núcleo
# --------------------------------------------------------------------------- #
def cliente_youtube():
    if not API_KEY:
        raise SystemExit(
            "ERRO: defina YOUTUBE_API_KEY no arquivo .env ou nas variáveis de ambiente.\n"
            "Crie a chave em https://console.cloud.google.com e ative a 'YouTube Data API v3'."
        )
    return build("youtube", "v3", developerKey=API_KEY, cache_discovery=False)


def buscar_videos(yt, query: str, max_results: int = MAX_POR_QUERY) -> list[dict]:
    """Descobre vídeos via API oficial (search.list)."""
    try:
        resp = (
            yt.search()
            .list(
                q=query,
                part="id,snippet",
                type="video",
                maxResults=max_results,
                relevanceLanguage=PREF_LANG_BUSCA,
                videoCaption="closedCaption",  # prioriza vídeos com legenda
                safeSearch="strict",
            )
            .execute()
        )
    except HttpError as e:
        log.warning("Falha na busca '%s': %s", query, e)
        return []

    out = []
    for item in resp.get("items", []):
        sn = item["snippet"]
        out.append(
            {
                "video_id": item["id"]["videoId"],
                "titulo": sn["title"],
                "canal": sn["channelTitle"],
                "publicado": sn["publishedAt"],
                "descricao": sn.get("description", "")[:300],
                "query": query,
            }
        )
    return out


def enriquecer_metricas(yt, video_ids: list[str]) -> dict[str, dict]:
    """Puxa estatísticas (views/likes/comentários) e duração — videos.list."""
    stats: dict[str, dict] = {}
    for i in range(0, len(video_ids), 50):  # a API aceita até 50 IDs por chamada
        lote = video_ids[i : i + 50]
        try:
            resp = (
                yt.videos()
                .list(part="statistics,contentDetails", id=",".join(lote))
                .execute()
            )
        except HttpError as e:
            log.warning("Falha ao puxar métricas: %s", e)
            continue
        for it in resp.get("items", []):
            s = it.get("statistics", {})
            stats[it["id"]] = {
                "views": int(s.get("viewCount", 0)),
                "likes": int(s.get("likeCount", 0)),
                "comentarios": int(s.get("commentCount", 0)),
                "duracao_iso": it.get("contentDetails", {}).get("duration", ""),
            }
        time.sleep(PAUSA_API)
    return stats


def score_relevancia(v: dict) -> float:
    """Engajamento ponderado com log-suavização (evita que 1 viral domine tudo)."""
    views = v.get("views", 0)
    likes = v.get("likes", 0)
    coment = v.get("comentarios", 0)
    return (
        math.log1p(views) * 0.5
        + math.log1p(likes) * 0.3
        + math.log1p(coment) * 0.2
    )


def obter_transcricao(video_id: str) -> tuple[Optional[str], Optional[str]]:
    """Baixa legenda pública (PT preferencial, fallback EN)."""
    try:
        lista = YouTubeTranscriptApi.list_transcripts(video_id)
        try:
            t = lista.find_transcript(["pt", "pt-BR"])
        except NoTranscriptFound:
            t = lista.find_transcript(["en", "en-US"])
        texto = " ".join(seg["text"] for seg in t.fetch())
        texto = re.sub(r"\s+", " ", texto).strip()
        return texto, t.language_code
    except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable):
        return None, None
    except Exception as e:  # rede, parsing etc.
        log.debug("Transcrição indisponível p/ %s: %s", video_id, e)
        return None, None


def equilibrar_por_tema(df_rows: list[dict], total: int) -> list[dict]:
    """Pega os melhores por score, mas garante equilíbrio entre os 3 temas."""
    por_tema: dict[str, list[dict]] = {}
    for r in df_rows:
        por_tema.setdefault(r["tema"], []).append(r)
    for tema in por_tema:
        por_tema[tema].sort(key=lambda x: x["score"], reverse=True)

    cota = max(1, total // max(1, len(por_tema)))
    selecionados: list[dict] = []
    for tema, itens in por_tema.items():
        selecionados.extend(itens[: cota + 3])  # folga p/ completar depois

    selecionados.sort(key=lambda x: x["score"], reverse=True)
    # dedup preservando ordem
    vistos, final = set(), []
    for r in selecionados:
        if r["video_id"] in vistos:
            continue
        vistos.add(r["video_id"])
        final.append(r)
    return final[:total]


# --------------------------------------------------------------------------- #
# Pipeline
# --------------------------------------------------------------------------- #
def main():
    parser = argparse.ArgumentParser(description="Coletor de pesquisa YouTube — Rubão Team")
    parser.add_argument("--total", type=int, default=DEFAULT_TOTAL, help="nº final de vídeos")
    parser.add_argument("--sem-transcricao", action="store_true", help="coleta só metadados")
    args = parser.parse_args()

    yt = cliente_youtube()
    SAIDA_DIR.mkdir(exist_ok=True)

    # 1) DESCOBERTA
    log.info("Descobrindo vídeos em %d temas...", len(TEMAS))
    brutos: list[dict] = []
    for tema, queries in TEMAS.items():
        for q in queries:
            for v in buscar_videos(yt, q):
                v["tema"] = tema
                brutos.append(v)
            time.sleep(PAUSA_API)

    # dedup por video_id
    unicos = {v["video_id"]: v for v in brutos}
    log.info("Encontrados %d vídeos únicos.", len(unicos))

    # 2) MÉTRICAS + SCORE
    metr = enriquecer_metricas(yt, list(unicos.keys()))
    rows = []
    for vid, v in unicos.items():
        v.update(metr.get(vid, {}))
        v["score"] = round(score_relevancia(v), 4)
        rows.append(v)

    # 3) TOP-N EQUILIBRADO
    top = equilibrar_por_tema(rows, args.total)
    log.info("Selecionados %d vídeos para coleta.", len(top))

    # 4) TRANSCRIÇÃO
    registros = []
    for i, row in enumerate(top, 1):
        texto, lang = (None, None)
        if not args.sem_transcricao:
            texto, lang = obter_transcricao(row["video_id"])
        registros.append(
            {
                **row,
                "idioma_legenda": lang,
                "tem_transcricao": bool(texto),
                "n_palavras": len(texto.split()) if texto else 0,
                "transcricao": texto or "",
                "url": f"https://www.youtube.com/watch?v={row['video_id']}",
            }
        )
        marca = "✓" if texto else "·"
        log.info("[%2d/%2d] %s %s", i, len(top), marca, row["titulo"][:60])
        if not args.sem_transcricao:
            time.sleep(0.4)

    # 5) SALVAR
    json_path = SAIDA_DIR / "rubao_pesquisa_youtube.json"
    csv_path = SAIDA_DIR / "rubao_pesquisa_youtube_resumo.csv"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(registros, f, ensure_ascii=False, indent=2)

    campos = ["tema", "titulo", "canal", "publicado", "views", "likes",
              "comentarios", "score", "idioma_legenda", "tem_transcricao",
              "n_palavras", "url"]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(registros)

    com_transc = sum(r["tem_transcricao"] for r in registros)
    log.info("=" * 60)
    log.info("CONCLUÍDO: %d vídeos | %d com transcrição", len(registros), com_transc)
    log.info("JSON: %s", json_path)
    log.info("CSV : %s", csv_path)
    log.info("Próximo passo: rode o prompt de extração (prompt_extracao.md) sobre o JSON.")


if __name__ == "__main__":
    main()
