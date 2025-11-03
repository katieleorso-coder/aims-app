import streamlit as st
import pandas as pd
import datetime as dt
import matplotlib.pyplot as plt
import os

# -------------------------
# Configurações iniciais
# -------------------------
st.set_page_config(page_title="AIMS — Escala Alberta (BR) - Corrigida", layout="wide")
st.title("🧠 AIMS — Escala Alberta de Desenvolvimento Infantil (versão completa — Brasil)")
st.markdown(
    "Preencha os itens observados, informe datas e a idade **corrigida será calculada automaticamente**. "
    "A idade será exibida em **meses (e anos, se aplicável)**. O CSV normativo brasileiro será carregado "
    "automaticamente se estiver na pasta do app."
)

# -------------------------
# 1) DADOS DO PACIENTE
# -------------------------
st.header("📋 Dados do paciente / avaliação")

col1, col2, col3 = st.columns([3, 2, 2])
with col1:
    nome = st.text_input("Nome do completo")
with col2:
    data_nasc = st.date_input("Data de nascimento (dd/mm/aaaa)", format="DD/MM/YYYY")
with col3:
    data_avaliacao = st.date_input(
        "Data da avaliação (dd/mm/aaaa)", value=dt.date.today(), format="DD/MM/YYYY"
    )

col4, col5 = st.columns([2, 2])
with col4:
    prematuro = st.checkbox("Prematuro (<37 sem.)?")
with col5:
    sem_gest_nasc = None
    if prematuro:
        sem_gest_nasc = st.number_input(
            "Semanas gestacionais ao nascer", min_value=20, max_value=40, value=35, step=1
        )

# -------------------------
# Idade cronológica e corrigida (em semanas e meses)
# -------------------------
idade_corr = None                 # em semanas
idade_corr_meses = None           # em meses (float)
idade_corr_aplicada = False       # flag p/ saber se correção foi aplicada
idade_cron = None                 # em semanas
meses_cron = None                 # idade cronológica em meses (float)
anos_cron = None

if data_avaliacao and data_nasc:
    dias = (data_avaliacao - data_nasc).days
    semanas_cron = int(dias / 7)
    meses_cron = dias / 30.4375   # média de dias por mês
    anos_cron = meses_cron / 12
    idade_cron = semanas_cron

    # Inicializa com cronológica (valor default)
    idade_corr = semanas_cron
    idade_corr_meses = meses_cron
    idade_corr_aplicada = False

    # Aplica correção SOMENTE se:
    # - checkbox prematuro está marcada
    # - semanas ao nascer < 37  (sua regra)
    # - e idade cronológica < 104 semanas (2 anos)
    if prematuro and sem_gest_nasc is not None and sem_gest_nasc < 37 and semanas_cron < 104:
        semanas_faltantes = 40 - int(sem_gest_nasc)          # corrige com base em 40 semanas
        idade_corr = semanas_cron - semanas_faltantes
        if idade_corr < 0:
            idade_corr = 0
        # converte semanas corrigidas para meses (média)
        idade_corr_meses = idade_corr / 4.345                # 1 mês ≈ 4.345 semanas
        idade_corr_aplicada = True

    # Se > 104 semanas, não corrige (já default é cronológica)
    if semanas_cron >= 104:
        idade_corr = semanas_cron
        idade_corr_meses = meses_cron
        idade_corr_aplicada = False

    # Conversão para texto legível (com base na idade corrigida usada)
    anos_display = int(idade_corr_meses // 12)
    meses_display = int(idade_corr_meses % 12)

    if anos_display >= 1:
        st.info(
            f"🧮 Idade corrigida (uso para percentil se aplicável): **{int(round(idade_corr_meses))} meses** "
            f"({anos_display} ano(s) e {meses_display} mês(es))"
        )
    else:
        st.info(f"🧮 Idade corrigida (uso para percentil se aplicável): **{int(round(idade_corr_meses))} meses**")

st.write("---")

# -------------------------
# 2) ITENS AIMS — 58 ITENS
# -------------------------
st.header("🔹 Itens observados (marque o que o bebê apresenta)")

def render_group(title, items, prefix):
    st.subheader(f"{title} ({len(items)} itens)")
    cols = st.columns(3)
    checks = []
    for i, it in enumerate(items):
        with cols[i % 3]:
            checks.append(st.checkbox(it, key=f"{prefix}_{i}"))
    return checks

prono = [
    "1. Levanta cabeça (vira a cabeça para tirar o nariz da superfície)",
    "2. Levanta cabeça 45° (não consegue manter a cabeça na linha média)",
    "3. Sustenta cabeça em extensão (levanta a cabeça 45°, cotovelos para trás)",
    "4. Apoia antebraços com sustentação do peito (levanta a cabeça mais que 45°, cotovelos alinhados com ombros)",
    "5. Apoia em mãos (cabeça em 90°, levanta levemente cotovelos)",
    "6. Alinhamento simétrico de ombros/escápulas (cotovelos à frente dos ombros)",
    "7. Controle cefálico em extensão maior (cotovelos estendidos, trasnferência de peso lateral)",
    "8. Rola de prono para supino (sem rotação de tronco)",
    "9. Extensão torácica e controle postural (transferência ativa de peso para um lado)",
    "10. Eleva MMSS e MMII simultaneamente (padrão extensor ativo)",
    "11. Pivoteia (flexão lateral de tronco)",
    "12. Fica de joelhos sobre quatro pontos (maior suporte de peso em quadris)",
    "13. Rola de prono para supino (com rotação)",
    "14. Apoiado em decúbito lateral (dissociação de MMII, estabilidade de ombro)",
    "15. Arrastar-se recíproco (braços e pernas)",
    "16. Ajoelhar-se sobre quatro pontos para sentar-se",
    "17. Engatinhar recíproco (com flexão lateral de tronco)",
    "18. Alcançar a partir de quatro apoios",
    "19. Fica de joelhos sobre quatro pontos (quadris alinhados sob a pelve)",
    "20. Engatinhar recíproco (com rotação de tronco)",
    "21. Posição de joelhos sobre quatro pontos modificada (um MI com apoio à frente)",
]
supino = [
    "22. Deitado em supino (rotação da cabeça e mão na boca)",
    "23. Rotação da cabeça para a linha média",
    "24. Cabeça na linha média, movimenta os braços, mas não consegue trazer para linha média",
    "25. Flexores de pescoço ativos, mãos na linha média",
    "26. Alcança mãos no joelho",
    "27. Mãos nos pés",
    "28. Empurra-se para extensão com as pernas",
    "29. Rola de supino para prono sem rotação",
    "30. Rola de supino para prono com rotação",
]
sentado = [
    "31. Senta com apoio (levanta e mantém cabeça na linha média)",
    "32. Senta com apoio das mãos (tripod)",
    "33. Empurra-se para sentar",
    "34. Senta com sustentação (não consegue manter a posição)",
    "35. Senta com apoio de braços (movimento da cabeça independente de tronco)",
    "36. Senta sem apoio de braços (não mantém por muito tempo)",
    "37. Transferência de peso sentado (para frente e para trás)",
    "38. Senta sem apoio de braços (braços se movem longe do corpo)",
    "39. Faz alcance com rotação de tronco",
    "40. Passa de sentado para prono",
    "41. Passa de sentado para posição de joelhos sobre quatro pontos",
    "42. Senta sem apoio de braços (com variabilida de membros inferiores)",
]
em_pe = [
    "43. Em pé, com apoio (apresenta flexão intermitente)",
    "44. Em pé, com apoio, mantém cabeça alinhada com o corpo",
    "45. Em pé, com apoio, mantém quadris alinhados com os ombros",
    "46. Puxa-se para em pé com apoio (com extensão de joelhos)",
    "47. Puxa-se para em pé e permanece na posição",
    "48. Em pé, com apoio e rotação de tronco",
    "49. Marcha lateral com apoio, sem rotação",
    "50. Passa para em pér a partir de semiajolehado",
    "51. Abaixa-se com controle",
    "52. Marcha lateral com apoio, com rotação",
    "53. Fica em pé de forma independente (pouco tempo)",
    "54. Marcha independente (marcha inicial, passos curtos)",
    "55. Passa para em pé a partir de cócoras",
    "56. Passa para em pé a partir da posição quadrúpede",
    "57. Marcha independente",
    "58. Posição de cócoras (mantém a posição por meio de reações de equilíbrio)",
]

checks_prono = render_group("Prono", prono, "prono")
checks_supino = render_group("Supino", supino, "supino")
checks_sentado = render_group("Sentado", sentado, "sentado")
checks_empe = render_group("Em pé", em_pe, "empe")

# -------------------------
# 3) PONTUAÇÃO
# -------------------------
score_prono = sum(checks_prono)
score_supino = sum(checks_supino)
score_sentado = sum(checks_sentado)
score_empe = sum(checks_empe)
score_total = score_prono + score_supino + score_sentado + score_empe
max_score = 58

st.write("---")
st.header("📊 Resultado bruto")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Prono", f"{score_prono}/{len(prono)}")
col2.metric("Supino", f"{score_supino}/{len(supino)}")
col3.metric("Sentado", f"{score_sentado}/{len(sentado)}")
col4.metric("Em pé", f"{score_empe}/{len(em_pe)}")
st.metric("Escore total (bruto)", f"{score_total}/{max_score}")

# -------------------------
# 4) CSV NORMATIVO AUTOMÁTICO (auto-deteção de semanas vs meses)
# -------------------------
st.write("---")
st.header("📈 Conversão para percentil (tabela normativa brasileira)")

csv_path = "aims_percentis_brasil.csv"
df_norm = None
percentil_label = None
norm_row = None

def safe_float(x):
    try:
        return float(str(x).strip())
    except:
        return None

if os.path.exists(csv_path):
    df_norm = pd.read_csv(csv_path)

    # ------ auto-deteção e normalização da coluna de idade em MESES ------
    # Caso 1: já tem 'idade_meses' -> usa direto
    if "idade_meses" in df_norm.columns:
        df_norm["idade_meses"] = pd.to_numeric(df_norm["idade_meses"], errors="coerce")
        st.write("CSV: coluna 'idade_meses' encontrada — usando valores como meses.")
    # Caso 2: tem 'idade_semanas' -> precisamos decidir se os valores são semanas ou meses (nem sempre nome é fiel)
    elif "idade_semanas" in df_norm.columns:
        # tenta converter para numérico, checa máximo observado
        temp = pd.to_numeric(df_norm["idade_semanas"], errors="coerce")
        max_val = temp.max(skipna=True)
        st.write(f"CSV: coluna 'idade_semanas' encontrada — max = {max_val}")
        # heurística: se max > 24, provavelmente os valores estão em SEMANAS
        if pd.notna(max_val) and max_val > 24:
            # interpretar como semanas -> converter para meses
            df_norm["idade_meses"] = temp / 4.345
            st.write("Interpretação: 'idade_semanas' contém semanas (convertendo para meses).")
        else:
            # interpretar como meses (já em meses)
            df_norm["idade_meses"] = temp  # não converte
            st.write("Interpretação: 'idade_semanas' contém meses (usando direto como meses).")
    else:
        st.error("O CSV normativo não contém coluna 'idade_meses' nem 'idade_semanas'.")
        st.stop()

    # Garante que colunas de percentis sejam numéricas
    for col in ["p5", "p10", "p25", "p50", "p75", "p90"]:
        if col in df_norm.columns:
            df_norm[col] = pd.to_numeric(df_norm[col], errors="coerce")
        else:
            df_norm[col] = pd.NA

    st.success(f"✅ CSV normativo carregado automaticamente: {csv_path}")

    # Escolhe a idade de referência em meses:
    # - usa a idade corrigida em meses se a correção foi aplicada
    # - caso contrário usa a idade cronológica em meses
    idade_ref_meses = None
    if idade_corr_aplicada:
        idade_ref_meses = idade_corr_meses
        st.write(f"Usando idade corrigida para referência: {round(idade_corr_meses,1)} meses")
    else:
        idade_ref_meses = meses_cron if meses_cron is not None else 0
        st.write(f"Usando idade cronológica para referência: {round(idade_ref_meses,1)} meses")

    # encontra linha mais próxima por coluna idade_meses
    df_norm["dif"] = (df_norm["idade_meses"] - (idade_ref_meses or 0)).abs()
    if df_norm["dif"].isna().all():
        st.error("A coluna 'idade_meses' no CSV contém apenas valores inválidos.")
    else:
        norm_row = df_norm.loc[df_norm["dif"].idxmin()]

        raw_p5 = safe_float(norm_row.get("p5"))
        raw_p10 = safe_float(norm_row.get("p10"))
        raw_p25 = safe_float(norm_row.get("p25"))
        raw_p50 = safe_float(norm_row.get("p50"))
        raw_p75 = safe_float(norm_row.get("p75"))
        raw_p90 = safe_float(norm_row.get("p90"))

        if None in [raw_p5, raw_p10, raw_p25, raw_p50, raw_p75, raw_p90]:
            st.error("⚠️ CSV normativo contém células vazias ou inválidas nas colunas de percentil.")
            percentil_label = None
        else:
            if score_total < raw_p5:
                percentil_label = "<5"
            elif score_total < raw_p10:
                percentil_label = "5–9"
            elif score_total < raw_p25:
                percentil_label = "10–24"
            elif score_total < raw_p50:
                percentil_label = "25–49"
            elif score_total < raw_p75:
                percentil_label = "50–74"
            elif score_total < raw_p90:
                percentil_label = "75–89"
            else:
                percentil_label = "≥90"

            st.success(
                f"Escore {score_total} → Faixa percentílica estimada: **{percentil_label}** "
                f"(idade referência: {round(norm_row['idade_meses'], 1)} meses)"
            )

        # gráfico em MESES — sempre mostrado quando CSV presente
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(df_norm["idade_meses"], df_norm["p5"], label="p5", linestyle="--")
        ax.plot(df_norm["idade_meses"], df_norm["p10"], label="p10", linestyle="--")
        ax.plot(df_norm["idade_meses"], df_norm["p25"], label="p25")
        ax.plot(df_norm["idade_meses"], df_norm["p50"], label="p50", linewidth=2)
        ax.plot(df_norm["idade_meses"], df_norm["p75"], label="p75")
        ax.plot(df_norm["idade_meses"], df_norm["p90"], label="p90", linestyle="--")

        # plota o ponto do bebê usando a idade de referência em meses (corrigida se aplicável)
        if idade_ref_meses is not None:
            ax.scatter([idade_ref_meses], [score_total], color="red", zorder=5, label="Bebê avaliado")

        ax.set_xlabel("Idade (meses)")
        ax.set_ylabel("Escore bruto AIMS")
        ax.set_title("Curvas percentílicas — referência brasileira (AIMS)")
        ax.legend()
        st.pyplot(fig)
else:
    st.warning(
        "⚠️ CSV normativo não encontrado. Coloque o arquivo 'aims_percentis_brasil.csv' na pasta do app para cálculo de percentis e gráfico."
    )

# -------------------------
# 5) RESUMO NA TELA
# -------------------------
st.write("---")
st.header("📄 Resumo rápido")

if st.button("Mostrar resumo da avaliação"):
    st.subheader("Resumo da Avaliação")
    st.write(f"**Nome:** {nome or '—'}")
    if data_nasc:
        st.write(f"**Data de nascimento:** {data_nasc.strftime('%d/%m/%Y')}")
    if data_avaliacao:
        st.write(f"**Data da avaliação:** {data_avaliacao.strftime('%d/%m/%Y')}")
    # mostra cronológica em meses/anos também
    if meses_cron is not None:
        anos_c = int(meses_cron // 12)
        meses_c = int(meses_cron % 12)
        if anos_c >= 1:
            st.write(f"**Idade cronológica:** {int(round(meses_cron))} meses ({anos_c} ano(s) e {meses_c} mês(es))")
        else:
            st.write(f"**Idade cronológica:** {int(round(meses_cron))} meses")

    if idade_corr_meses is not None:
        anos_corr = int(idade_corr_meses // 12)
        meses_corr = int(idade_corr_meses % 12)
        if anos_corr >= 1:
            st.write(f"**Idade corrigida:** {int(round(idade_corr_meses))} meses ({anos_corr} ano(s) e {meses_corr} mês(es))")
        else:
            st.write(f"**Idade corrigida:** {int(round(idade_corr_meses))} meses")

    st.write(f"**Escore bruto total:** {score_total}/{max_score}")
    st.write("**Subescores:**")
    st.write(f"- Prono: {score_prono}/{len(prono)}")
    st.write(f"- Supino: {score_supino}/{len(supino)}")
    st.write(f"- Sentado: {score_sentado}/{len(sentado)}")
    st.write(f"- Em pé: {score_empe}/{len(em_pe)}")

    if percentil_label and norm_row is not None:
        st.write(
            f"**Faixa percentílica estimada:** {percentil_label} "
            f"(idade referência {round(norm_row['idade_meses'],1)} meses)"
        )
    else:
        st.write("**Faixa percentílica estimada:** — (CSV não carregado ou inválido)")
    st.write("---")
    st.info(
        "Interpretação final deve ser feita por profissional qualificado — use a tabela normativa oficial para decisões clínicas."
    )

# -------------------------
# 6) OBSERVAÇÕES E EXPORTAÇÃO
# -------------------------
st.write("---")
st.header("🗒 Observações e exportação")

obs = st.text_area("Observações clínicas (tônus, simetrias, recomendações):", height=140)

out = {
    "Nome": nome,
    "Data_nasc": data_nasc.strftime("%d/%m/%Y") if data_nasc else "",
    "Data_avaliacao": data_avaliacao.strftime("%d/%m/%Y") if data_avaliacao else "",
    "Idade_cron_meses": round(meses_cron or 0, 1),
    "Idade_corr_meses": round(idade_corr_meses or 0, 1),
    "Score_prono": score_prono,
    "Score_supino": score_supino,
    "Score_sentado": score_sentado,
    "Score_empe": score_empe,
    "Score_total": score_total,
    "Max_score": max_score,
    "Percentil_estimado": percentil_label or "",
    "Observacoes": obs,
}

df_out = pd.DataFrame([out])
st.download_button(
    "💾 Baixar resultado (CSV)",
    df_out.to_csv(index=False).encode("utf-8"),
    f"AIMS_result_{nome or 'avaliacao'}.csv",
    "text/csv",
)

st.caption(
    "App desenvolvido para apoio clínico à AIMS. Para interpretação precisa utilize a tabela normativa brasileira (Saccani et al., 2012) e o julgamento profissional."
)
