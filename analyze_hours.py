"""
analyze_hours.py — Análise Estratégica do Banco de Horas POPS

Responde as perguntas do discovery (docs/discovery_questions.md) usando
os dados da pasta data/. Gera relatório em output/analysis_report.md.

Análises:
1. Aderência por pessoa e papel
2. Qualidade do apontamento (padrões artificiais)
3. Distribuição de esforço por tipo de atividade
4. Discovery vs Delivery (por Épico)
5. Custo por funcionalidade (Épico)
6. Alinhamento com OKRs

Uso:
    python scripts/analyze_hours.py

Pré-requisito:
    Executar extract_and_explore.py antes para validar schema.
"""

import os
import sys
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

# --- Configuração ---
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_FILE = OUTPUT_DIR / "analysis_report.md"

# Classificação de papéis (de core/team_roles.md)
ROLE_MAP = {
    # QAs
    "Mirian": "QA", "Daniele": "QA", "Francielen": "QA", "Julia": "QA",
    # PDs
    "Juliana Moreira": "PD", "Felipe Sales": "PD", "Monica": "PD", "Alana": "PD",
    # PMs
    "Juliana": "PM", "Lais": "PM", "Camila": "PM", "Elis": "PM",
    "Tayane": "PM", "Leticia": "PM", "Hannah": "PM",
}

# Metas de aderência
ADHERENCE_TARGETS = {
    "PM": {"min": 0.40, "max": 0.50, "label": "40-50%"},
    "PD": {"min": 0.60, "max": 0.70, "label": "60-70%"},
    "Dev": {"min": 0.70, "max": 0.80, "label": "70-80%"},
    "QA": {"min": 0.70, "max": 0.80, "label": "70-80%"},
}

# Classificação Discovery vs Delivery por Issue Type
# ATENÇÃO: Estes valores são hipóteses. Ajustar após profiling!
DISCOVERY_TYPES = ["spike", "research", "prototype", "design", "análise", "discovery"]
DELIVERY_TYPES = ["story", "task", "sub-task", "development", "feature"]
QUALITY_TYPES = ["bug", "defeito", "test", "teste"]


def load_data():
    """Carrega os dados necessários."""
    data = {}
    
    # Worklogs (principal)
    worklogs_file = DATA_DIR / "worklogs_2026-03-23_2026-03-30.xlsx"
    if worklogs_file.exists():
        data["worklogs"] = pd.read_excel(worklogs_file)
        print(f"✅ worklogs: {len(data['worklogs'])} registros")
    
    # Totals
    totals_file = DATA_DIR / "totals_2026-03-23_2026-03-30.xlsx"
    if totals_file.exists():
        data["totals"] = pd.read_excel(totals_file)
        print(f"✅ totals: {len(data['totals'])} registros")
    
    # Timesheet
    timesheet_file = DATA_DIR / "timesheet_2026-03-23_2026-03-30.xlsx"
    if timesheet_file.exists():
        data["timesheet"] = pd.read_excel(timesheet_file)
        print(f"✅ timesheet: {len(data['timesheet'])} registros")
    
    # OKRs
    okrs_file = DATA_DIR / "Planejamento de OKRs - POPs.xlsx"
    if okrs_file.exists():
        data["okrs"] = pd.read_excel(okrs_file)
        print(f"✅ okrs: {len(data['okrs'])} registros")
    
    return data


def classify_role(name: str) -> str:
    """Classifica uma pessoa no papel correto."""
    if not isinstance(name, str):
        return "Desconhecido"
    for known_name, role in ROLE_MAP.items():
        if known_name.lower() in name.lower():
            return role
    return "Dev"  # Default


def classify_activity(issue_type: str) -> str:
    """Classifica tipo de atividade em Discovery/Delivery/Qualidade/Overhead."""
    if not isinstance(issue_type, str):
        return "Outros"
    t = issue_type.lower().strip()
    if any(d in t for d in DISCOVERY_TYPES):
        return "Discovery"
    elif any(d in t for d in QUALITY_TYPES):
        return "Qualidade"
    elif any(d in t for d in DELIVERY_TYPES):
        return "Delivery"
    else:
        return "Outros"


def analyze_adherence(totals: pd.DataFrame) -> str:
    """Análise 1: Aderência por pessoa e papel."""
    lines = ["## 1. Aderência Individual e por Papel\n"]
    
    # Detectar colunas (nomes podem variar)
    cols = totals.columns.tolist()
    lines.append(f"**Colunas disponíveis:** `{', '.join(cols)}`\n")
    
    # Heurística: buscar colunas de nome, esperado, apontado
    user_col = next((c for c in cols if any(k in c.lower() for k in ['user', 'usuário', 'nome', 'name', 'member'])), cols[0])
    
    # Buscar colunas numéricas que possam ser horas
    numeric_cols = totals.select_dtypes(include='number').columns.tolist()
    
    if len(numeric_cols) >= 2:
        lines.append(f"**Coluna de usuário:** `{user_col}`")
        lines.append(f"**Colunas numéricas:** `{', '.join(numeric_cols)}`\n")
        
        # Adicionar papel
        totals["Papel"] = totals[user_col].apply(classify_role)
        
        lines.append("### Por Papel")
        role_stats = totals.groupby("Papel")[numeric_cols].mean()
        lines.append(role_stats.to_markdown())
        lines.append("")
        
        lines.append("### Detalhamento Individual")
        lines.append(totals[[user_col, "Papel"] + numeric_cols].to_markdown(index=False))
    else:
        lines.append("> ⚠️ Não foi possível identificar colunas de horas adequadas.")
        lines.append(f"> Colunas encontradas: {cols}")
    
    lines.append("\n---\n")
    return "\n".join(lines)


def analyze_quality(timesheet: pd.DataFrame) -> str:
    """Análise 2: Qualidade do apontamento."""
    lines = ["## 2. Qualidade do Apontamento\n"]
    
    cols = timesheet.columns.tolist()
    lines.append(f"**Colunas disponíveis:** `{', '.join(cols)}`\n")
    
    # Buscar coluna de usuário e colunas de horas diárias
    user_col = next((c for c in cols if any(k in c.lower() for k in ['user', 'usuário', 'nome', 'name', 'member'])), cols[0])
    
    # Colunas de data geralmente são as numéricas após o nome
    numeric_cols = timesheet.select_dtypes(include='number').columns.tolist()
    
    if len(numeric_cols) >= 2:
        # Calcular desvio padrão por pessoa
        timesheet["std_diario"] = timesheet[numeric_cols].std(axis=1)
        timesheet["media_diaria"] = timesheet[numeric_cols].mean(axis=1)
        timesheet["cv"] = timesheet["std_diario"] / timesheet["media_diaria"].replace(0, np.nan)
        
        lines.append("### Variabilidade por Pessoa")
        lines.append("| Pessoa | Média Diária | Desvio Padrão | CV | Padrão |")
        lines.append("|--------|-------------|---------------|-----|--------|")
        
        for _, row in timesheet.iterrows():
            std = row.get("std_diario", 0)
            cv = row.get("cv", 0)
            padrao = "🔴 Artificial" if (std < 0.3 and row["media_diaria"] > 0) else "🟢 Natural"
            if pd.isna(cv):
                padrao = "⚪ Sem dados"
                cv = 0
            lines.append(
                f"| {row[user_col]} | {row['media_diaria']:.2f}h | {std:.2f}h | {cv:.2f} | {padrao} |"
            )
        
        # Resumo
        n_artificial = len(timesheet[(timesheet["std_diario"] < 0.3) & (timesheet["media_diaria"] > 0)])
        n_natural = len(timesheet) - n_artificial
        lines.append(f"\n**Resumo:** {n_natural} naturais, {n_artificial} artificiais " +
                     f"({n_artificial/len(timesheet)*100:.1f}% artificial)")
    else:
        lines.append("> ⚠️ Dados insuficientes para análise de qualidade.")
    
    lines.append("\n---\n")
    return "\n".join(lines)


def analyze_effort_distribution(worklogs: pd.DataFrame) -> str:
    """Análise 3: Distribuição de esforço."""
    lines = ["## 3. Distribuição de Esforço\n"]
    
    cols = worklogs.columns.tolist()
    lines.append(f"**Colunas disponíveis:** `{', '.join(cols)}`\n")
    
    # Buscar colunas chave
    hours_col = next((c for c in cols if any(k in c.lower() for k in ['hours', 'horas', 'time', 'logged'])), None)
    type_col = next((c for c in cols if any(k in c.lower() for k in ['type', 'tipo', 'issue type'])), None)
    epic_col = next((c for c in cols if any(k in c.lower() for k in ['epic', 'épico'])), None)
    project_col = next((c for c in cols if any(k in c.lower() for k in ['project', 'projeto'])), None)
    
    if hours_col and type_col:
        # Por tipo de atividade
        lines.append("### Por Tipo de Atividade")
        by_type = worklogs.groupby(type_col)[hours_col].agg(['sum', 'count'])
        by_type.columns = ['Total Horas', 'Registros']
        by_type['%'] = (by_type['Total Horas'] / by_type['Total Horas'].sum() * 100).round(1)
        by_type = by_type.sort_values('Total Horas', ascending=False)
        lines.append(by_type.to_markdown())
        lines.append("")
        
        # Discovery vs Delivery
        worklogs["Categoria"] = worklogs[type_col].apply(classify_activity)
        lines.append("### Discovery vs Delivery")
        by_cat = worklogs.groupby("Categoria")[hours_col].agg(['sum', 'count'])
        by_cat.columns = ['Total Horas', 'Registros']
        by_cat['%'] = (by_cat['Total Horas'] / by_cat['Total Horas'].sum() * 100).round(1)
        lines.append(by_cat.to_markdown())
        
        # Razão D/D
        disc = by_cat.loc["Discovery", "Total Horas"] if "Discovery" in by_cat.index else 0
        deliv = by_cat.loc["Delivery", "Total Horas"] if "Delivery" in by_cat.index else 1
        ratio = disc / deliv if deliv > 0 else 0
        ideal = "✅ Na faixa ideal (0.15-0.25)" if 0.15 <= ratio <= 0.25 else "⚠️ Fora da faixa ideal"
        lines.append(f"\n**Razão Discovery/Delivery:** {ratio:.2f} — {ideal}")
        lines.append("")
    
    if hours_col and epic_col:
        # Por Épico (top 15)
        lines.append("### Top 15 Épicos por Horas")
        by_epic = worklogs.groupby(epic_col)[hours_col].sum().sort_values(ascending=False).head(15)
        lines.append("| Épico | Horas | % do Total |")
        lines.append("|-------|-------|------------|")
        total = worklogs[hours_col].sum()
        for epic, hours in by_epic.items():
            lines.append(f"| {epic} | {hours:.1f} | {hours/total*100:.1f}% |")
        lines.append("")
    
    if hours_col and project_col:
        lines.append("### Por Projeto")
        by_proj = worklogs.groupby(project_col)[hours_col].sum().sort_values(ascending=False)
        lines.append(by_proj.to_markdown())
        lines.append("")
    
    if not hours_col:
        lines.append("> ⚠️ Coluna de horas não encontrada. Colunas: " + str(cols))
    
    lines.append("\n---\n")
    return "\n".join(lines)


def generate_analysis_report(data: dict) -> str:
    """Gera relatório completo de análise."""
    lines = []
    lines.append("# Relatório de Análise — Projeto POPS")
    lines.append(f"> Gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"> Período: 23/03/2026 – 30/03/2026")
    lines.append("")
    lines.append("> **Pergunta central:** *Investir mais tempo em Discovery reduz esforço em Delivery?*")
    lines.append("")
    lines.append("---\n")
    
    # Análise 1: Aderência
    if "totals" in data:
        lines.append(analyze_adherence(data["totals"]))
    else:
        lines.append("## 1. Aderência\n> ⚠️ Arquivo totals não disponível.\n---\n")
    
    # Análise 2: Qualidade
    if "timesheet" in data:
        lines.append(analyze_quality(data["timesheet"]))
    else:
        lines.append("## 2. Qualidade\n> ⚠️ Arquivo timesheet não disponível.\n---\n")
    
    # Análise 3: Distribuição
    if "worklogs" in data:
        lines.append(analyze_effort_distribution(data["worklogs"]))
    else:
        lines.append("## 3. Distribuição\n> ⚠️ Arquivo worklogs não disponível.\n---\n")
    
    # Seção final
    lines.append("## 4. Conclusões e Próximos Passos\n")
    lines.append("> Esta seção deve ser preenchida pela IA executora após análise dos resultados acima.")
    lines.append("")
    lines.append("### Perguntas Respondidas")
    lines.append("- [ ] P1.1: O apontamento reflete a realidade?")
    lines.append("- [ ] P1.2: Quais lacunas o modelo tem?")
    lines.append("- [ ] P2.1: Onde o tempo está sendo investido?")
    lines.append("- [ ] P2.2: Quanto tempo vai para cada Épico?")
    lines.append("- [ ] P3.1: Quanto custa uma funcionalidade?")
    lines.append("- [ ] Pergunta Central: Discovery reduz esforço em Delivery?")
    lines.append("")
    lines.append("### Dados Adicionais Necessários")
    lines.append("- [ ] Mapeamento pessoa → Squad (pendente com Camila)")
    lines.append("- [ ] Dados de períodos anteriores (para análise temporal)")
    lines.append("- [ ] Custo/hora médio do time (para cálculo financeiro)")
    
    return "\n".join(lines)


# --- Main ---
if __name__ == "__main__":
    print("=" * 50)
    print("📊 POPS Strategic Analysis")
    print("=" * 50)
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    print("\n📂 Carregando dados...")
    data = load_data()
    
    if not data:
        print("❌ Nenhum dado encontrado.")
        sys.exit(1)
    
    print(f"\n📝 Gerando análise...")
    report = generate_analysis_report(data)
    
    OUTPUT_FILE.write_text(report, encoding="utf-8")
    print(f"\n✅ Relatório salvo em: {OUTPUT_FILE}")
    print("=" * 50)
