# 📊 Projeto POPS — Análise de Banco de Horas (Omie)

> **Pergunta central:** *Investir mais tempo em discovery reduz esforço em delivery?*

## 🎯 O que é este projeto

Análise estratégica dos dados de horas registradas no Jira (via Clockwork) para o time de produto da Omie. O objetivo é avaliar produtividade, distribuição de esforço, custo por funcionalidade e qualidade do processo de apontamento.

## 📁 Estrutura do Projeto

```
Maricota/
├── README.md              ← Você está aqui
├── core/                  ← Documentação estratégica
│   ├── project_overview.md
│   ├── analysis_executive_summary.md
│   ├── methodology_framework.md
│   ├── action_plan.md
│   └── team_roles.md
├── data/                  ← Dados brutos (Excel)
│   ├── timesheet_2026-03-23_2026-03-30.xlsx
│   ├── totals_2026-03-23_2026-03-30.xlsx
│   ├── worklogs_2026-03-23_2026-03-30.xlsx
│   └── Planejamento de OKRs - POPs.xlsx
├── docs/                  ← Discovery e contexto
│   ├── data_dictionary.md
│   ├── meeting_notes_camila.md
│   └── discovery_questions.md
├── scripts/               ← Scripts de extração e análise
│   ├── extract_and_explore.py
│   ├── analyze_hours.py
│   └── requirements.txt
├── prompts/               ← Prompts para IA executora
│   ├── prompt_data_extraction.md
│   └── prompt_analysis.md
└── output/                ← Resultados gerados
```

## 🚀 Como Executar (para a IA executora ou dev)

### Pré-requisitos
- Python 3.10+
- Acesso ao repositório com os dados em `data/`

### Passos
```bash
# 1. Instalar dependências
pip install -r scripts/requirements.txt

# 2. Explorar e fazer profiling dos dados
python scripts/extract_and_explore.py

# 3. Executar análise estratégica
python scripts/analyze_hours.py

# 4. Resultados estarão em output/
```

## 📖 Documentação

| Documento | Descrição |
|-----------|-----------|
| [Visão Geral](core/project_overview.md) | Contexto, escopo e objetivos |
| [Resumo Executivo](core/analysis_executive_summary.md) | Diagnóstico e KPIs da análise anterior |
| [Metodologia](core/methodology_framework.md) | Framework de análise e diretrizes |
| [Plano de Ação](core/action_plan.md) | Ações priorizadas por horizonte |
| [Time](core/team_roles.md) | Classificação por papel e metas |
| [Dicionário de Dados](docs/data_dictionary.md) | Schema e relação entre arquivos |
| [Notas da Reunião](docs/meeting_notes_camila.md) | Insights da PM Camila |
| [Perguntas de Discovery](docs/discovery_questions.md) | Roteiro da análise |

## 🧠 Fluxo de Trabalho

```
Discovery (Claude)          →  Delivery (IA Executora)
─────────────────────────      ─────────────────────────
• Contexto e estratégia        • Lê prompts/ e docs/
• Perguntas de análise         • Executa scripts/
• Scripts preparados           • Gera relatórios em output/
• Prompts detalhados           • Valida hipóteses
```

## 👥 Responsáveis

- **Mariana Rodrigues** — Coordenação e orquestração
- **Claude (Discovery)** — Arquitetura, contexto e planejamento
- **IA Executora (Delivery)** — Execução de scripts e geração de relatórios
