# Módulo 5 — Engenharia de Agentes (Pesquisa YouTube)

Automação para coletar evidências (valores morais + técnicas) e fundamentar a
**metodologia escrita** da Rubão Team.

## Conteúdo da pasta
| Arquivo | O que é |
|---------|---------|
| `coletor_youtube.py` | Script de descoberta, ranqueamento e transcrição (via API oficial) |
| `requirements.txt` | Dependências Python |
| `prompt_extracao.md` | Prompt de sistema do agente que extrai padrões das transcrições |
| `saida/` | Gerada na execução: JSON + CSV com os vídeos e transcrições |

## Passo a passo
```bash
# 1. Instalar dependências (use um ambiente virtual)
python -m venv .venv && .venv\Scripts\activate     # Windows
pip install -r requirements.txt

# 2. Configurar a chave da API (gratuita)
#    Crie um arquivo .env nesta pasta com:
#    YOUTUBE_API_KEY=suachaveaqui
#    Chave: https://console.cloud.google.com  ->  ativar "YouTube Data API v3"

# 3. Rodar a coleta
python coletor_youtube.py                 # 50 vídeos (padrão)
python coletor_youtube.py --total 30      # menos vídeos
python coletor_youtube.py --sem-transcricao   # só metadados (economiza quota)

# 4. Extrair padrões: rode o prompt de prompt_extracao.md sobre saida/rubao_pesquisa_youtube.json
```

## ⚠️ Conformidade
- Usa a **YouTube Data API v3 oficial** + legendas **públicas** (sem scraping).
- Conteúdo destinado a **pesquisa interna**. Cite as fontes; não republique transcrições.
- A API tem cota diária gratuita (10.000 unidades/dia) — suficiente para esta coleta.
