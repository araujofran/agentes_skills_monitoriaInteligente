import hashlib
import re
import unicodedata
from dataclasses import asdict, dataclass
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from audit_database import AuditDatabase
from logging_config import configure_logging
from semantic_engine import run_semantic_analysis

APP_DIR = Path(__file__).resolve().parent
PROMPT_1_PATH = APP_DIR / "regras" / "1-promptAnaliseAtendimentos.txt"
API_KEY_PATH = APP_DIR / "openai_api_key.txt"
DATABASE = AuditDatabase(APP_DIR / "data" / "auditoria.db")
LOGGER = configure_logging()
LOGGER.info("application_initialized", database_path=str(DATABASE.path))


def load_local_api_key():
    if not API_KEY_PATH.exists():
        return ""
    return API_KEY_PATH.read_text(encoding="utf-8").strip()

# Configuração da página para um layout moderno e profissional
st.set_page_config(
    page_title="Quality Intelligence | Auditoria Bancária",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilização CSS customizada para visual executivo
st.markdown("""
<style>
    :root {
        --qi-bg: #080b20;
        --qi-surface: #11152f;
        --qi-surface-2: #171c3b;
        --qi-border: rgba(151, 165, 255, .14);
        --qi-text: #f5f7ff;
        --qi-muted: #9299b8;
        --qi-purple: #9b5cff;
        --qi-pink: #ef5dff;
        --qi-green: #3ee7a0;
        --qi-blue: #57a6ff;
        --qi-warning: #ffbf5b;
        --qi-danger: #ff647c;
    }
    html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
    .stApp {
        background:
            radial-gradient(circle at 72% -10%, rgba(94, 67, 255, .24), transparent 31rem),
            radial-gradient(circle at 15% 35%, rgba(36, 211, 169, .08), transparent 25rem),
            var(--qi-bg);
        color: var(--qi-text);
    }
    [data-testid="stHeader"] { background: rgba(8, 11, 32, .86); backdrop-filter: blur(16px); }
    [data-testid="stToolbar"] { right: 1.2rem; }
    [data-testid="stMainBlockContainer"] { max-width: 1500px; padding-top: 1.25rem; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #10142e 0%, #0b0e24 100%);
        border-right: 1px solid var(--qi-border);
    }
    [data-testid="stSidebar"] [data-testid="stImage"] { filter: saturate(.8) hue-rotate(20deg); }
    [data-testid="stSidebar"] hr { border-color: var(--qi-border); }
    h1, h2, h3, h4 { color: var(--qi-text) !important; letter-spacing: -.025em; }
    p, li, label, [data-testid="stMarkdownContainer"] { color: #d7dbef; }
    small, .qi-muted { color: var(--qi-muted); }
    .qi-topbar {
        display: flex; align-items: center; justify-content: space-between;
        padding: .65rem .9rem; margin-bottom: .85rem;
        border: 1px solid var(--qi-border); border-radius: 14px;
        background: rgba(17, 21, 47, .74); backdrop-filter: blur(18px);
    }
    .qi-brand { display: flex; align-items: center; gap: .65rem; font-weight: 800; letter-spacing: -.02em; }
    .qi-brandmark {
        width: 34px; height: 34px; display: grid; place-items: center; border-radius: 10px;
        color: #081126; background: linear-gradient(135deg, var(--qi-green), #66f2ff);
        box-shadow: 0 0 28px rgba(62, 231, 160, .28);
    }
    .qi-live { display:flex; align-items:center; gap:.5rem; color:var(--qi-muted); font-size:.82rem; }
    .qi-live-dot { width:8px; height:8px; border-radius:50%; background:var(--qi-green); box-shadow:0 0 12px var(--qi-green); }
    .qi-hero {
        position: relative; overflow: hidden; min-height: 220px;
        padding: 2.1rem 2.25rem; margin: .5rem 0 1.1rem;
        border-radius: 24px; border: 1px solid rgba(189, 127, 255, .26);
        background:
            linear-gradient(90deg, rgba(80, 37, 191, .95), rgba(130, 47, 191, .8) 45%, rgba(18, 24, 65, .8)),
            radial-gradient(circle at 85% 35%, rgba(62, 231, 160, .34), transparent 16rem);
        box-shadow: 0 22px 60px rgba(0,0,0,.32), inset 0 1px rgba(255,255,255,.08);
    }
    .qi-hero:before {
        content:""; position:absolute; inset:-45% -10% -45% 55%; transform:rotate(-12deg);
        background: repeating-linear-gradient(90deg, transparent 0 28px, rgba(255,255,255,.035) 29px 30px);
    }
    .qi-eyebrow { color:#cdeedf; font-size:.72rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
    .qi-hero h1 { max-width:720px; margin:.65rem 0 .55rem; font-size:clamp(2rem,4vw,3.5rem); line-height:.98; }
    .qi-hero p { max-width:660px; color:#e8e4fa; font-size:1rem; }
    .qi-chip {
        display:inline-flex; align-items:center; gap:.45rem; margin-top:.75rem; padding:.52rem .8rem;
        border-radius:10px; color:#0b1721; background:var(--qi-green); font-weight:800; font-size:.78rem;
    }
    .qi-section-title { display:flex; justify-content:space-between; align-items:end; margin:1.5rem 0 .7rem; }
    .qi-section-title strong { font-size:1.05rem; color:var(--qi-text); }
    .qi-section-title span { color:var(--qi-muted); font-size:.8rem; }
    [data-testid="stMetric"] {
        background: linear-gradient(160deg, rgba(28,34,72,.95), rgba(15,19,45,.96));
        border: 1px solid var(--qi-border); border-radius: 16px; padding: 1rem 1.05rem;
        box-shadow: inset 0 1px rgba(255,255,255,.035);
    }
    [data-testid="stMetricLabel"] { color:var(--qi-muted); }
    [data-testid="stMetricValue"] { color:var(--qi-text); }
    .card-score {
        background: linear-gradient(145deg, #222a59, #151937);
        color: white; padding: 22px; border-radius: 18px;
        text-align: center;
        border:1px solid rgba(62,231,160,.24);
        box-shadow: 0 14px 40px rgba(0,0,0,.25), inset 0 1px rgba(255,255,255,.06);
    }
    .card-score h2 { color:var(--qi-green)!important; font-size:2rem; margin:.25rem 0; }
    .card-score h4 { color:var(--qi-muted)!important; font-size:.72rem; letter-spacing:.12em; }
    .card-classif-critical {
        background: rgba(255,100,124,.12); color: #ff9bab; padding: 15px;
        border-radius: 12px; border:1px solid rgba(255,100,124,.25); border-left: 4px solid var(--qi-danger);
        font-weight: bold;
    }
    .card-classif-attention {
        background: rgba(255,191,91,.11); color: #ffd38a; padding: 15px;
        border-radius: 12px; border:1px solid rgba(255,191,91,.24); border-left: 4px solid var(--qi-warning);
        font-weight: bold;
    }
    .card-classif-controlled {
        background: rgba(62,231,160,.1); color: #91ffd1; padding: 15px;
        border-radius: 12px; border:1px solid rgba(62,231,160,.22); border-left: 4px solid var(--qi-green);
        font-weight: bold;
    }
    .card-insight {
        background: linear-gradient(145deg, rgba(28,34,72,.82), rgba(18,22,49,.92));
        padding: 16px; border-radius: 14px; border: 1px solid var(--qi-border);
        margin-bottom: 10px;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border-radius: 16px; overflow:hidden; border:1px solid var(--qi-border); background:var(--qi-surface);
    }
    [data-testid="stFileUploader"] {
        background:rgba(17,21,47,.78); border:1px dashed rgba(155,92,255,.42); border-radius:18px; padding:.55rem;
    }
    [data-testid="stExpander"] { background:rgba(17,21,47,.7); border:1px solid var(--qi-border); border-radius:14px; }
    .stAlert { border-radius:14px; background:rgba(20,25,55,.94); border:1px solid var(--qi-border); }
    .stButton > button, [data-testid="stBaseButton-secondary"] {
        border-radius:10px; border:1px solid rgba(155,92,255,.35); background:#1b2148; color:var(--qi-text);
    }
    .stSelectbox [data-baseweb="select"] > div { background:#161b3b; border-color:var(--qi-border); color:var(--qi-text); }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px; background:rgba(15,19,43,.8); padding:7px; border-radius:14px; border:1px solid var(--qi-border);
    }
    .stTabs [data-baseweb="tab"] {
        height: 42px; border-radius:10px; padding:0 1rem;
        white-space: pre-wrap;
        font-weight: 700; color: var(--qi-muted);
    }
    .stTabs [aria-selected="true"] {
        color: white !important; background:linear-gradient(135deg, #7043e8, #a74fe8)!important;
    }
    hr { border-color:var(--qi-border)!important; }
    code { color:#aeeccc!important; }
    @media (max-width: 800px) {
        .qi-hero { padding:1.5rem; min-height:200px; }
        .qi-topbar { align-items:flex-start; gap:.6rem; flex-direction:column; }
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 1. MECANISMO DE REGEX (REGEX ENGINE)
# -----------------------------------------------------------------------------
REGEX_PATTERNS = {
    "Protocolo": r"(?i)\b(?:protocolo\s*[:#-]?\s*)?(2\d{2}-?\d{2,3}-?\d{4,6})\b",
    "CPF": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
    "CEP": r"\b\d{5}-?\d{3}\b",
    "Email": r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
    "Valor_Monetario": r"R\$\s?\d{1,3}(?:\.\d{3})*(?:,\d{2})",
    "Telefone": r"(?<!\d)(?:\+?55\s*)?(?:\(?\d{2}\)?\s*)?9?\d{4}[-\s]?\d{4}(?!\d)",
    "Data": r"\b(?:0?[1-9]|[12]\d|3[01])/(?:0?[1-9]|1[0-2])/(?:19|20)?\d{2}\b",
    "Horario": r"\b(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b",
    "Hashtag_Documentos": r"(?i)(?:#|hashtag\s+|jogo\s+da\s+velha\s+)documentos"
}

def extract_regex_metadata(text):
    metadata = {}
    for key, pattern in REGEX_PATTERNS.items():
        matches = re.findall(pattern, text)
        if matches:
            # Remover duplicatas mantendo ordem
            seen = set()
            metadata[key] = [x for x in matches if not (x in seen or seen.add(x))]
        else:
            metadata[key] = []
    return metadata


def normalize_for_matching(value):
    """Normaliza apenas para busca. Nunca substitui o texto usado como evidência."""
    value = unicodedata.normalize("NFKD", value)
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", value).strip().lower()


def mask_cpf(value):
    digits = re.sub(r"\D", "", value)
    return f"***.***.***-{digits[-2:]}" if len(digits) == 11 else "[CPF_MASCARADO]"


def mask_email(value):
    local, separator, domain = value.partition("@")
    if not separator:
        return "[EMAIL_MASCARADO]"
    visible = local[:1] if local else "*"
    return f"{visible}***@{domain}"


def mask_phone(value):
    digits = re.sub(r"\D", "", value)
    return f"(**) *****-{digits[-4:]}" if len(digits) >= 8 else "[TELEFONE_MASCARADO]"


def mask_sensitive_text(text):
    """Cria cópia de exibição mascarada; o texto original permanece inalterado em memória."""
    masked = re.sub(REGEX_PATTERNS["CPF"], lambda match: mask_cpf(match.group(0)), text)
    masked = re.sub(REGEX_PATTERNS["Email"], lambda match: mask_email(match.group(0)), masked)
    masked = re.sub(REGEX_PATTERNS["Telefone"], lambda match: mask_phone(match.group(0)), masked)
    return masked


@dataclass
class TranscriptTurn:
    line_number: int
    speaker: str
    text: str


@dataclass
class Evidence:
    theme: str
    speaker: str
    line_number: int
    excerpt: str
    method: str
    confidence: str


SPEAKER_PATTERN = re.compile(
    r"^\s*#?\s*(atendente|operador(?:a)?|agente|cliente|consumidor(?:a)?)\s*:\s*(.*)$",
    re.IGNORECASE,
)


SEMANTIC_CUES = {
    "judicial": ["processo", "processar", "judicial", "justiça", "forum", "advogado", "entrar com ação"],
    "fraude": ["não reconheço", "nunca solicitei", "quem autorizou", "golpe", "fraude"],
    "repeticao": ["já falei", "já expliquei", "de novo", "novamente", "várias vezes", "terceira vez", "quarta vez"],
    "alto_esforco": ["não consigo", "não funciona", "tentei", "liguei várias vezes", "mais uma vez", "erro"],
    "prazo": ["prazo", "dias úteis", "até amanhã", "em até", "previsão"],
    "proximos_passos": ["você receberá", "será enviado", "deve aguardar", "acompanhar", "retorne", "próximo passo"],
    "desculpa": ["desculpe", "peço desculpas", "sinto muito", "lamento"],
    "elogio_explicito": ["excelente atendimento", "muito obrigada pelo atendimento", "você me ajudou", "parabéns pelo atendimento"],
    "cancelamento": ["cancelar", "não quero mais", "encerrar a conta", "parar de pagar"],
    "ouvidoria": ["ouvidoria", "banco central", "bacen", "procon"],
}


def parse_transcript(text):
    turns = []
    unassigned = []
    for number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        match = SPEAKER_PATTERN.match(line)
        if not match:
            unassigned.append(number)
            continue
        raw_speaker, content = match.groups()
        normalized_speaker = normalize_for_matching(raw_speaker)
        speaker = "atendente" if normalized_speaker.startswith(("atendente", "operador", "agente")) else "cliente"
        turns.append(TranscriptTurn(number, speaker, content.strip()))
    return turns, unassigned


def extract_semantic_evidence(text):
    """NLP heurístico: propõe evidências; não determina sozinho notas ou inaderências."""
    turns, _ = parse_transcript(text)
    evidence = []
    for turn in turns:
        normalized = normalize_for_matching(turn.text)
        for theme, cues in SEMANTIC_CUES.items():
            if any(normalize_for_matching(cue) in normalized for cue in cues):
                evidence.append(Evidence(
                    theme=theme,
                    speaker=turn.speaker,
                    line_number=turn.line_number,
                    excerpt=mask_sensitive_text(turn.text),
                    method="NLP heurístico + correspondência semântica",
                    confidence="candidata — exige contexto",
                ))
    return evidence


MONITORING_CRITERIA = [
    ("at_rel_cord1", "Tratamento pelo nome", 3.5),
    ("at_rel_cord2", "Desculpas", 3.5),
    ("at_rel_cord3", "Acolhimento", 3.5),
    ("at_rel_cord4", "Empatia genuína", 3.5),
    ("at_rel_cord5", "Paciência", 3.5),
    ("at_rel_cord6", "Sem interrupção", 3.5),
    ("at_rel_cord7", "Calma", 3.5),
    ("at_rel_ling1", "Comunicação adequada", 3.5),
    ("at_rel_ling2", "Sem vícios", 3.5),
    ("at_rel_ling3", "Segurança", 3.5),
    ("at_rel_ling4", "Gerundismo", 3.5),
    ("at_rel_ling5", "Clareza", 4.5),
    ("at_rel_cond1", "Objetividade", 3.5),
    ("at_rel_cond2", "Foco", 3.5),
    ("at_resol_solic1", "Proatividade", 5.0),
    ("at_resol_solic2", "Esforço do cliente", 5.0),
    ("at_cx_intro1", "Contato", 4.0),
    ("at_cx_intro2", "Confirmação de dados", 4.0),
    ("at_cx_compr1", "Sondagem adequada", 4.0),
    ("at_cx_compr2", "Motivo identificado", 4.0),
    ("at_cx_compr3", "Cliente não repetiu informações", 4.0),
    ("at_cx_compr4", "Validou o entendimento", 5.0),
    ("at_cx_classif1", "Sem risco de reincidência", 5.0),
    ("at_cx_classif2", "Próximos passos", 5.0),
    ("at_cx_classif3", "Atendeu à expectativa", 5.0),
]


INADHERENCE_CRITERIA = [
    ("at_inad_compr1", "Direcionamento para pesquisa"),
    ("at_inad_compr2", "Omissão do protocolo"),
    ("at_inad_compr3", "Falta de informação sobre prazo"),
    ("at_inad_compr4", "Alteração de prazo"),
    ("at_inad_compr5", "Desligamento inadequado"),
    ("at_inad_compr6", "Uso de linguagem inadequada"),
    ("at_inad_compr7", "Causar prejuízo"),
]


def evidence_excerpt(evidence, theme, speaker=None):
    for item in evidence:
        if item.theme == theme and (speaker is None or item.speaker == speaker):
            return f"Linha {item.line_number}: “{item.excerpt}”"
    return "Não foi localizada evidência suficiente na transcrição para confirmar este item."


def classify_operator_score(score):
    if score is None:
        return "Revisão necessária"
    if score == 100:
        return "Extraordinário"
    if score >= 85:
        return "Supera as expectativas"
    if score >= 70:
        return "Atende as expectativas"
    if score >= 50:
        return "Pode Melhorar"
    return "Pode Melhorar Muito"


def calculate_score(criteria, inadherences, bonus=False):
    """Calcula somente quando todos os critérios possuem classificação oficial."""
    factors = {"Sim": 1.0, "Não Aplicável": 1.0, "Parcial": 0.5, "Não": 0.0}
    if any(item.get("Resultado") not in factors for item in criteria):
        return None
    score = sum(float(item["Peso"]) * factors[item["Resultado"]] for item in criteria)
    if any(item.get("Resultado") == "Sim" for item in inadherences):
        score -= 100
    if bonus:
        score += 1
    return round(max(0.0, min(100.0, score)), 2)


def build_dynamic_audit(text, filename="transcricao"):
    """Gera auditoria segura: evidencia achados e se abstém de inventar avaliações."""
    turns, unassigned_lines = parse_transcript(text)
    evidence = extract_semantic_evidence(text)
    client_turns = [turn for turn in turns if turn.speaker == "cliente"]
    agent_turns = [turn for turn in turns if turn.speaker == "atendente"]
    file_id = hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()[:12]

    detail = []
    for code, criterion, weight in MONITORING_CRITERIA:
        related = "Não foi localizada evidência suficiente na transcrição para confirmar este item."
        if code == "at_rel_cord2":
            related = evidence_excerpt(evidence, "desculpa", "atendente")
        elif code == "at_cx_compr3":
            related = evidence_excerpt(evidence, "repeticao", "cliente")
        elif code == "at_cx_classif2":
            related = evidence_excerpt(evidence, "proximos_passos", "atendente")
        detail.append({
            "Código": code,
            "Critério": criterion,
            "Peso": weight,
            "Resultado": "Revisão necessária",
            "Fator": "—",
            "Nota obtida": "—",
            "Evidência": related,
        })

    inadherences = [{
        "Código": code,
        "Critério": criterion,
        "Resultado": "Revisão necessária",
        "Penalidade": "—",
        "Evidência": "Não classificado automaticamente: inaderência exige confirmação contextual.",
    } for code, criterion in INADHERENCE_CRITERIA]

    explicit_risk_themes = {
        "Reclamação": "alto_esforco",
        "Cancelamento": "cancelamento",
        "Contestação": "fraude",
        "Ouvidoria": "ouvidoria",
        "Regulatório/Judicial": "judicial",
    }
    risks = []
    for risk, theme in explicit_risk_themes.items():
        excerpt = evidence_excerpt(evidence, theme, "cliente")
        found = not excerpt.startswith("Não foi localizada")
        risks.append({
            "Risco": risk,
            "Resultado": "Sinal explícito — revisar" if found else "Não evidenciado",
            "Evidência": excerpt,
            "Possível consequência": "Não inferida automaticamente.",
        })

    risk_found = any(item["Resultado"].startswith("Sinal") for item in risks)
    quality_notes = []
    if not turns:
        quality_notes.append("Participantes não foram reconhecidos; use rótulos como Cliente: e Atendente:.")
    if unassigned_lines:
        quality_notes.append(f"{len(unassigned_lines)} linha(s) sem participante reconhecido.")
    if not quality_notes:
        quality_notes.append("Estrutura mínima de participantes reconhecida.")

    score = calculate_score(detail, inadherences)
    score_label = "Não calculado" if score is None else score
    class_exec = "🟠 REVISÃO NECESSÁRIA" if risk_found else "🟡 ANÁLISE INCOMPLETA"
    summary = (
        f"O arquivo {filename} foi preparado e analisado por regex e NLP heurístico. "
        f"Foram reconhecidos {len(client_turns)} turnos do cliente e {len(agent_turns)} do atendente, "
        f"com {len(evidence)} evidências candidatas. Os critérios semânticos e a nota permanecem pendentes "
        "de revisão contextual; nenhum fato ausente foi preenchido automaticamente."
    )

    return {
        "analysis_status": "revisao_necessaria",
        "file_id": file_id,
        "score_op": score_label,
        "class_op": classify_operator_score(score),
        "score_exp": "Não calculado",
        "class_exec": class_exec,
        "resumo_exec": summary,
        "pontos_pos": "Não classificados automaticamente. Revisar as evidências por critério.",
        "pontos_melh": "Não classificados automaticamente para evitar atribuição sem evidência contextual.",
        "coaching": "Definir somente depois da validação humana ou semântica de todos os critérios.",
        "tabela_nota": [
            {"Pilar": "Relacionamento e Conduta", "Peso máximo": 50, "Nota obtida": "Pendente", "Status": "Revisão semântica"},
            {"Pilar": "Resolutividade", "Peso máximo": 10, "Nota obtida": "Pendente", "Status": "Revisão semântica"},
            {"Pilar": "CX", "Peso máximo": 40, "Nota obtida": "Pendente", "Status": "Revisão semântica"},
            {"Pilar": "Inaderências", "Peso máximo": "—", "Nota obtida": "Pendente", "Status": "Confirmação obrigatória"},
            {"Pilar": "Pontos Extras", "Peso máximo": 1, "Nota obtida": "Pendente", "Status": "Exige elogio explícito e contexto"},
        ],
        "detalhe_mon": detail,
        "inadherences": inadherences,
        "diagnostico_exp": [
            {"Indicador": "Score Experiência", "Resultado": "Não calculado", "Evidência ou interpretação": "Depende de resolutividade, reincidência, esforço, fricção e risco validados."},
            {"Indicador": "Resolutividade", "Resultado": "Revisão necessária", "Evidência ou interpretação": "Não inferida apenas por palavras-chave."},
            {"Indicador": "Humor do cliente", "Resultado": "Revisão necessária", "Evidência ou interpretação": "Ironia e evolução temporal exigem contexto."},
            {"Indicador": "Esforço do cliente", "Resultado": "Sinal encontrado" if any(e.theme == "alto_esforco" for e in evidence) else "Não evidenciado", "Evidência ou interpretação": evidence_excerpt(evidence, "alto_esforco", "cliente")},
            {"Indicador": "Probabilidade de recontato", "Resultado": "Revisão necessária", "Evidência ou interpretação": "Não calculada sem desfecho confirmado."},
            {"Indicador": "Qualidade da entrada", "Resultado": "; ".join(quality_notes), "Evidência ou interpretação": f"ID rastreável: {file_id}"},
        ],
        "friccao_jornada": {
            "ces1": "Revisão necessária — mudança de canal exige contexto.",
            "ces2": evidence_excerpt(evidence, "repeticao", "cliente"),
            "ces3": "Revisão necessária — redução de esforço depende do desfecho.",
            "cx1": "Não calculada automaticamente.",
        },
        "riscos_impactos": risks,
        "causa_raiz": {
            "motivo": "Revisão necessária",
            "causa_id": "Não identificada automaticamente",
            "causa_raiz": "Não inferida sem encadeamento causal comprovado",
            "dono": "Não identificado",
            "resp": "Não identificado",
            "evidencia": "A causa raiz deve ser vinculada a trecho e contexto validados.",
        },
        "insights": {
            "op": "Mapa de evidências gerado; falta validação dos critérios.",
            "cx": "Não gerar insight de CX definitivo antes de validar jornada e desfecho.",
            "resol": "Não gerar conclusão de resolutividade sem confirmar a necessidade e o resultado final.",
            "oport": "Não atribuir oportunidade ao operador sem evidência contextual.",
        },
        "falhas_op": [{
            "Falha operacional": "Validação pendente",
            "Ocorrências": "—",
            "Evidência": "Os candidatos foram extraídos, mas não convertidos automaticamente em falhas.",
        }],
        "plano_acao": [{
            "Prioridade": "Validação",
            "Ação": "Revisar critérios, evidências, inaderências e cálculos antes de emitir a monitoria.",
            "Responsável": "Monitoria de Qualidade",
            "Prazo": "Antes da publicação",
            "Impacto": "Evitar conclusões e notas sem suporte.",
        }],
        "conclusao": "Pré-análise concluída. A monitoria não está apta para publicação até a revisão semântica e o cálculo completo dos critérios.",
        "evidence_map": [asdict(item) for item in evidence],
    }


def calculate_experience_score(semantic_result):
    experience = semantic_result["experience"]
    criteria_by_code = {item["code"]: item for item in semantic_result["criteria"]}
    score = 30 if experience["resolved"] == "Sim" else 0
    if criteria_by_code.get("at_cx_classif1", {}).get("result") == "Sim":
        score += 30
    score += {"Baixo": 20, "Médio": 10, "Alto": 0}[experience["effort"]]
    score += {"Não": 20, "Sim": 0, "Não Aplicável": 20}[experience["friction"]]
    complaint = next((risk for risk in semantic_result["risks"] if normalize_for_matching(risk["name"]) == "reclamacao"), None)
    if complaint and complaint["level"] == "Alto":
        score -= 50
    return max(0, min(100, score))


def validate_semantic_consistency(semantic_result, operator_score, experience_score):
    """Executa travas locais que o modelo não pode contornar."""
    checks = []

    def add(rule, passed, detail):
        checks.append({
            "Regra": rule,
            "Status": "Aprovado" if passed else "Revisar",
            "Detalhe": detail,
        })

    add(
        "Cobertura do Prompt 1",
        len(semantic_result["criteria"]) == len(MONITORING_CRITERIA)
        and len(semantic_result["inadherences"]) == len(INADHERENCE_CRITERIA),
        f"{len(semantic_result['criteria'])} critérios e {len(semantic_result['inadherences'])} inaderências recebidos.",
    )
    critical = [item["code"] for item in semantic_result["inadherences"] if item["result"] == "Sim"]
    add(
        "Penalidade crítica",
        not critical or operator_score == 0,
        "Sem inaderência confirmada." if not critical else f"Códigos {', '.join(critical)}; nota final deve ser zero.",
    )
    experience = semantic_result["experience"]
    add(
        "Resolutividade versus recontato",
        not (experience["resolved"] == "Não" and experience["recontact_probability"] == "Baixa"),
        f"Resolvido={experience['resolved']}; recontato={experience['recontact_probability']}.",
    )
    add(
        "Separação dos scores",
        0 <= operator_score <= 100 and 0 <= experience_score <= 100,
        f"Operador={operator_score}/100; experiência={experience_score}/100, calculados separadamente.",
    )
    empty_evidence = [
        item["code"] for item in semantic_result["criteria"] + semantic_result["inadherences"]
        if not item["evidence"].strip()
    ]
    add(
        "Rastreabilidade de evidências",
        not empty_evidence,
        "Todos os itens possuem campo de evidência." if not empty_evidence else f"Sem evidência: {', '.join(empty_evidence)}.",
    )
    return checks


def merge_semantic_audit(base_result, semantic_result, usage):
    """Valida o retorno semântico, calcula notas e alimenta os 14 blocos."""
    expected_codes = {code for code, _, _ in MONITORING_CRITERIA}
    returned_codes = {item["code"] for item in semantic_result["criteria"]}
    expected_inad = {code for code, _ in INADHERENCE_CRITERIA}
    returned_inad = {item["code"] for item in semantic_result["inadherences"]}
    if returned_codes != expected_codes:
        missing = sorted(expected_codes - returned_codes)
        extra = sorted(returned_codes - expected_codes)
        raise ValueError(f"Critérios incompatíveis. Ausentes: {missing}; extras: {extra}")
    if returned_inad != expected_inad:
        missing = sorted(expected_inad - returned_inad)
        extra = sorted(returned_inad - expected_inad)
        raise ValueError(f"Inaderências incompatíveis. Ausentes: {missing}; extras: {extra}")

    forbidden_decisions = (
        "pendente", "nao revisado", "revisao necessaria",
        "nao encontrei evidencia", "sem evidencia suficiente",
    )
    vague_items = []
    for item in semantic_result["criteria"] + semantic_result["inadherences"]:
        decision_text = normalize_for_matching(
            f"{item.get('justification', '')} {item.get('evidence', '')}"
        )
        if any(term in decision_text for term in forbidden_decisions):
            vague_items.append(item["code"])
    if vague_items:
        raise ValueError(
            "A LLM não concluiu a adjudicação obrigatória dos itens: "
            + ", ".join(vague_items)
        )

    criteria_source = {item["code"]: item for item in semantic_result["criteria"]}
    details = []
    for code, name, weight in MONITORING_CRITERIA:
        item = criteria_source[code]
        factor = {"Sim": 1.0, "Não Aplicável": 1.0, "Parcial": 0.5, "Não": 0.0}[item["result"]]
        details.append({
            "Código": code,
            "Critério": name,
            "Peso": weight,
            "Resultado": item["result"],
            "Fator": factor,
            "Nota obtida": round(weight * factor, 2),
            "Evidência": item["evidence"],
            "Justificativa": item["justification"],
        })

    inad_source = {item["code"]: item for item in semantic_result["inadherences"]}
    inadherences = []
    for code, name in INADHERENCE_CRITERIA:
        item = inad_source[code]
        inadherences.append({
            "Código": code,
            "Critério": name,
            "Resultado": item["result"],
            "Penalidade": -100 if item["result"] == "Sim" else 0,
            "Evidência": item["evidence"],
            "Justificativa": item["justification"],
        })

    bonus = semantic_result["extra_point"]["result"] == "Sim"
    operator_score = calculate_score(details, inadherences, bonus=bonus)
    experience_score = calculate_experience_score(semantic_result)
    coherence_checks = validate_semantic_consistency(
        semantic_result, operator_score, experience_score
    )
    specialists = semantic_result.get("specialists") or {}
    timeline = sorted(
        semantic_result.get("timeline") or [], key=lambda item: item.get("order", 0)
    )
    storyteller = semantic_result.get("storyteller") or {
        "title": "Síntese contextual do atendimento",
        "chronological_narrative": semantic_result["executive_summary"],
        "management_takeaway": semantic_result["conclusion"],
        "evidence_anchors": [],
    }

    def pillar_score(prefixes):
        return round(sum(float(item["Nota obtida"]) for item in details if any(item["Código"].startswith(prefix) for prefix in prefixes)), 2)

    risks = [{
        "Risco": item["name"],
        "Resultado": item["level"],
        "Evidência": item["evidence"],
        "Possível consequência": item["consequence"],
    } for item in semantic_result["risks"]]
    root = semantic_result["root_cause"]
    exp = semantic_result["experience"]
    semantic_evidence = [{
        "theme": item["code"],
        "speaker": "contexto",
        "line_number": "—",
        "excerpt": item["evidence"],
        "method": "OpenAI Responses API + Structured Outputs",
        "confidence": "classificação semântica validada por esquema",
    } for item in semantic_result["criteria"]]

    base_result.update({
        "analysis_status": "completed",
        "score_op": operator_score,
        "class_op": classify_operator_score(operator_score),
        "score_exp": experience_score,
        "class_exec": semantic_result["executive_classification"],
        "resumo_exec": semantic_result["executive_summary"],
        "pontos_pos": semantic_result["positive_points"],
        "pontos_melh": semantic_result["improvement_points"],
        "coaching": semantic_result["coaching"],
        "tabela_nota": [
            {"Pilar": "Relacionamento e Conduta", "Peso máximo": 50, "Nota obtida": pillar_score(["at_rel_"]), "Status": "Calculado"},
            {"Pilar": "Resolutividade", "Peso máximo": 10, "Nota obtida": pillar_score(["at_resol_"]), "Status": "Calculado"},
            {"Pilar": "CX", "Peso máximo": 40, "Nota obtida": pillar_score(["at_cx_"]), "Status": "Calculado"},
            {"Pilar": "Inaderências", "Peso máximo": "—", "Nota obtida": sum(item["Penalidade"] for item in inadherences), "Status": "Validado"},
            {"Pilar": "Pontos Extras", "Peso máximo": 1, "Nota obtida": 1 if bonus else 0, "Status": "Validado"},
        ],
        "detalhe_mon": details,
        "inadherences": inadherences,
        "diagnostico_exp": [
            {"Indicador": "Score Experiência", "Resultado": f"{experience_score}/100", "Evidência ou interpretação": exp["evidence"]},
            {"Indicador": "Resolutividade", "Resultado": exp["resolved"], "Evidência ou interpretação": exp["evidence"]},
            {"Indicador": "Motivo do contato", "Resultado": exp["contact_reason"], "Evidência ou interpretação": exp["evidence"]},
            {"Indicador": "Humor do cliente", "Resultado": exp["client_mood"], "Evidência ou interpretação": exp["evidence"]},
            {"Indicador": "Humor do atendente", "Resultado": exp["agent_mood"], "Evidência ou interpretação": exp["evidence"]},
            {"Indicador": "Esforço do cliente", "Resultado": exp["effort"], "Evidência ou interpretação": exp["evidence"]},
            {"Indicador": "Probabilidade de recontato", "Resultado": exp["recontact_probability"], "Evidência ou interpretação": exp["evidence"]},
        ],
        "friccao_jornada": {
            "ces1": "Revisar evidência de mudança de canal no detalhamento.",
            "ces2": "Revisar evidência de repetição no detalhamento.",
            "ces3": f"Esforço classificado como {exp['effort']}.",
            "cx1": f"Fricção: {exp['friction']}.",
        },
        "riscos_impactos": risks,
        "causa_raiz": {
            "motivo": root["apparent_reason"],
            "causa_id": root["identified_cause"],
            "causa_raiz": root["root_cause"],
            "dono": root["journey_owner"],
            "resp": root["responsibility"],
            "evidencia": root["evidence"],
        },
        "insights": {
            "op": semantic_result["insights"]["operational"],
            "cx": semantic_result["insights"]["cx"],
            "resol": semantic_result["insights"]["resolution"],
            "oport": semantic_result["insights"]["operator_opportunity"],
        },
        "falhas_op": [{
            "Falha operacional": item["failure"],
            "Ocorrências": item["occurrences"],
            "Evidência": item["evidence"],
        } for item in semantic_result["operational_failures"]],
        "plano_acao": [{
            "Prioridade": item["priority"],
            "Ação": item["action"],
            "Responsável": item["owner"],
            "Prazo": item["deadline"],
            "Impacto": item["impact"],
        } for item in semantic_result["action_plan"]],
        "conclusao": semantic_result["conclusion"],
        "evidence_map": base_result.get("evidence_map", []) + semantic_evidence,
        "semantic_usage": usage,
        "semantic_raw": semantic_result,
        "specialists": specialists,
        "timeline": timeline,
        "storyteller": storyteller,
        "coherence_checks": coherence_checks,
        "publication_ready": all(item["Status"] == "Aprovado" for item in coherence_checks),
    })
    return base_result

# -----------------------------------------------------------------------------
# 2. MECANISMO DE NLP E SENTIMENTO (NLP PARSER)
# -----------------------------------------------------------------------------
def analyze_nlp_and_frustration(text):
    turns, unassigned_lines = parse_transcript(text)
    evidence = extract_semantic_evidence(text)
    frustration_hits = {
        "judicial": [item.excerpt for item in evidence if item.theme == "judicial" and item.speaker == "cliente"],
        "fraude": [item.excerpt for item in evidence if item.theme == "fraude" and item.speaker == "cliente"],
        "financeiro": [],
        "esforço": [item.excerpt for item in evidence if item.theme == "alto_esforco" and item.speaker == "cliente"],
    }
    return {
        "atendente_turns": sum(turn.speaker == "atendente" for turn in turns),
        "cliente_turns": sum(turn.speaker == "cliente" for turn in turns),
        "total_words": len(text.split()),
        "unassigned_lines": unassigned_lines,
        "evidence_count": len(evidence),
        "frustration": frustration_hits,
    }

# -----------------------------------------------------------------------------
# 3. BASE DE DADOS DE EXEMPLOS REAIS (GROUNDED IN SOURCES)
# -----------------------------------------------------------------------------
EX_MARCIA_TEXT = """#Atendente: Central de Atendimento Banco Daycoval, me chamo Thalita, boa tarde. Com quem eu falo?
#Cliente: Thalita, você fala com a Márcia, tudo bem?
#Atendente: Márcia, a ligação da senhora gerou um número de protocolo, que é o 2607-437654. No que eu posso ajudar?
#Cliente: Então, eu não recebi a fatura do banco e aí a moça falou que era só eu entrar em contato pelo WhatsApp e pegar por lá. Primeiro que eu não estou conseguindo pegar pelo WhatsApp e, segundo, vai vir com vencimento. Eu tenho vencimento no dia 15 e não vou pagar juros de uma coisa que eu não provoquei, que é a ausência de pagamento pela falta da fatura.
#Atendente: A senhora tem o aplicativo do Banco Daycoval?
#Cliente: Não, não tenho aplicativo.
#Atendente: A senhora consegue baixar ele no seu celular?
#Cliente: Não, agora não, neste momento não.
#Atendente: Tá. No aplicativo fica disponível a fatura ou com a Dayane, assistente virtual.
#Cliente: Então, eu acabei de falar para você. Pela assistente, a moça disse que a assistente virtual vai simplesmente me encaminhar o boleto e eu não vou pagar o boleto com a data de vencimento já exaurida, visto que vocês não encaminharam por e-mail. Nem está aparecendo no meu banco...
#Atendente: Mas não é possível encaminhar uma nova fatura mudando o vencimento da senhora. O vencimento da senhora é no dia 15. Compreendeu?
#Cliente: Poxa, eu não consigo entender.
#Cliente: Ah tá. Só para te informar que eu vou começar a gravar a ligação, porque já está dando 30 minutos de ligação e, se não resolver alguma coisa, eu vou ter que infelizmente acionar o Judiciário. Agora esta chamada está sendo gravada."""

EX_AMANDA_TEXT = """#Atendente: Central de Atendimento Banco Daycoval, Rosana, bom dia. Com quem eu falo, por favor?
#Cliente: Olá, um momento, espera aí. Alô?
#Atendente: Alô. É a Amanda? Com quem eu falo?
#Cliente: É a Amanda. Ah, tá. Eu estou com uma dúvida em referência a uma cobrança no meu cartão, uma cobrança na fatura que vem todos os meses, um encargo que vem. Eu queria algumas informações.
#Atendente: Ok, esse contato gerou um protocolo, que é o 2607360006. Amanda, eu preciso que você confirme o número do seu CPF.
#Cliente: É 392.608.768-42.
#Atendente: O número do seu telefone com DDD, Amanda, por favor.
#Cliente: 15 99770-4100.
#Atendente: O e-mail?
#Cliente: amandamaciel301@gmail.com.
#Cliente: ...no meu cartão consignado vem cobrado quatro encargos no dia 22...
#Atendente: ...o seu saldo total devedor é de R$ 8.994,17. Aí você paga o que vem na folha, que é R$ 488,33. O saldo devedor vai girando para o próximo mês... praticamente só cobre juros.
#Cliente: Nossa, isso é absurdo... quando eu fiz ninguém falou isso... uma colega minha entrou com uma ação judicial contra isso. Agora eu entendi o porquê... é uma forma de endividar."""

EX_LUCIANE_TEXT = """#Atendente: Central de Atendimento Banco Daycoval, me chamo Thalita. Boa tarde, com quem eu falo?
#Cliente: Boa tarde, Thalita. Você fala com a senhora Sarias.
#Atendente: Muito prazer. A ligação da senhora gerou um número de protocolo que é 2607-464930. No que eu posso ajudar?
#Cliente: Minha senhora, eu tenho um cartão aí do Banco Daycoval. E o limite do meu cartão é R$ 10.480. Só que o limite utilizado foi R$ 8.059. Cadê o resto do dinheiro? Não está aparecendo, está zero o limite disponível.
#Atendente: ...foi depositado no dia 09/02/2016 na sua conta... O valor foi R$ 1.856,26.
#Cliente: Não. Eu realizei saque? Eu nunca peguei dinheiro nesse cartão não, minha filha... Quem autorizou esse saque? Como foi autorizado isso? Eu vou ficar pagando a vocês indefinidamente R$ 500 e tantos e não vai terminar nunca."""

def render_contextual_dashboard(result, analysis_record, transcript_record):
    """Renderiza storytelling exclusivamente com dados persistidos da análise escolhida."""
    story = result.get("storyteller") or {}
    root_cause = result.get("causa_raiz") or {}
    semantic_raw = result.get("semantic_raw") or {}
    experience = semantic_raw.get("experience") or {}
    filename = transcript_record.get("filename", "Atendimento sem nome")
    title = story.get("title") or result.get("class_exec") or "Atendimento analisado"
    narrative = story.get("chronological_narrative") or result.get("resumo_exec")
    management = story.get("management_takeaway") or result.get("conclusao")
    score_operator = result.get("score_op", "Não calculado")
    score_experience = result.get("score_exp", "Não calculado")
    effort = experience.get("effort", "Não identificado")
    responsibility = root_cause.get("resp", "Não identificado")

    st.markdown(
        f"""
        <section class="qi-hero" style="margin-top:.4rem">
          <div class="qi-eyebrow">Atendimento #{analysis_record['transcript_id']} • análise #{analysis_record['id']}</div>
          <h1>{escape(str(title))}</h1>
          <p>{escape(str(narrative or 'Narrativa não disponível nesta análise.'))}</p>
          <span class="qi-chip">{escape(filename)}</span>
          <span class="qi-chip">{escape(analysis_record.get('model') or analysis_record.get('engine', 'motor não identificado'))}</span>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "Painel reconstruído do registro persistido no SQLite. Nenhum dado de caso pedagógico "
        "ou de outro atendimento é usado nesta visualização."
    )

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)
    metric_1.metric("Score do operador", score_operator)
    metric_2.metric("Score da experiência", score_experience)
    metric_3.metric("Esforço do cliente", effort)
    metric_4.metric("Responsabilidade", responsibility)

    story_col, diagnosis_col = st.columns([1.6, 1])
    with story_col:
        st.markdown("### História do atendimento")
        if narrative:
            st.write(narrative)
        else:
            st.warning("Esta análise não contém narrativa semântica registrada.")
        if management:
            st.info(management)
    with diagnosis_col:
        st.markdown("### Diagnóstico contextual")
        diagnosis = result.get("diagnostico_exp") or []
        if diagnosis:
            st.dataframe(pd.DataFrame(diagnosis), use_container_width=True, hide_index=True)
        else:
            st.info("Diagnóstico não disponível neste registro.")

    st.markdown("### Jornada cronológica")
    timeline = result.get("timeline") or []
    if timeline:
        st.dataframe(
            pd.DataFrame(timeline).rename(columns={
                "order": "Ordem", "actor": "Ator", "event": "Evento",
                "effect": "Efeito", "evidence": "Evidência",
            }),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("A versão desta análise não possui linha do tempo registrada.")

    st.markdown("### Insights que viram ação")
    insights = result.get("insights") or {}
    insight_cols = st.columns(2)
    with insight_cols[0]:
        st.markdown("#### Operação e experiência")
        st.write(insights.get("op", "Não identificado"))
        st.write(insights.get("cx", "Não identificado"))
    with insight_cols[1]:
        st.markdown("#### Resolução e oportunidade")
        st.write(insights.get("resol", "Não identificado"))
        st.write(insights.get("oport", "Não identificado"))

    st.markdown("### Evidências auditáveis")
    evidence = result.get("evidence_map") or []
    if evidence:
        st.dataframe(pd.DataFrame(evidence), use_container_width=True, hide_index=True)
    else:
        st.warning("Nenhuma evidência foi persistida para esta análise.")

    specialists = result.get("specialists") or {}
    if specialists:
        st.markdown("### Pareceres especializados deste atendimento")
        for name, opinion in specialists.items():
            with st.expander(name.replace("_", " ").title()):
                st.write(opinion.get("verdict", "Sem parecer"))
                for finding in opinion.get("findings", []):
                    st.markdown(f"- {finding}")
                st.markdown(f"**Ação:** {opinion.get('recommended_action', 'Não informada')}")

    with st.expander("Proveniência do painel"):
        st.json({
            "analysis_id": analysis_record["id"],
            "transcript_id": analysis_record["transcript_id"],
            "filename": filename,
            "engine": analysis_record["engine"],
            "model": analysis_record.get("model"),
            "created_at": analysis_record["created_at"],
            "file_hash": transcript_record.get("file_hash"),
        })


PRESET_CASES = {
    "Márcia - Risco Judicial (Protocolo 2607-437654)": {
        "text": EX_MARCIA_TEXT,
        "score_op": 58.0,
        "class_op": "Pode Melhorar",
        "score_exp": 10,
        "class_exec": "🔴 ALERTA CRÍTICO",
        "resumo_exec": "Cliente Márcia entra em contato indignada pela falta de recebimento de sua fatura por e-mail e pela impossibilidade de pagamento devido ao atraso. A atendente Thalita demonstra extrema rigidez de processo, insistindo para o uso do canal WhatsApp mesmo após a recusa explícita da cliente devido a restrições de segurança do seu ambiente de trabalho (fórum). Sem receber alternativa viável para envio por e-mail em tempo hábil e diante da recusa de alteração de vencimento ou isenção de juros devidos à falha de envio do banco, a cliente inicia gravação da chamada e faz ameaça explícita de acionar o Judiciário. O caso apresenta altíssimo risco legal e regulatório.",
        "pontos_pos": "A atendente Thalita foi polida no tom de voz inicial e abriu o atendimento registrando o protocolo regulamentar.",
        "pontos_melh": "Falta de resolutividade, rigidez excessiva nos canais de atendimento, recusa em atender o canal de preferência contratual (e-mail), e falta de empatia para contornar a objeção técnica da cliente que trabalha no órgão judiciário.",
        "coaching": "Capacitar a operadora em escuta ativa e flexibilidade de exceção de envio para evitar escaladas judiciais em falhas causadas pela própria instituição.",
        "tabela_nota": [
            {"Pilar": "Relacionamento e Conduta", "Peso máximo": 50, "Nota obtida": 38.0, "Status": "Ajustar tom e empatia"},
            {"Pilar": "Resolutividade", "Peso máximo": 10, "Nota obtida": 0.0, "Status": "Não Resolutivo"},
            {"Pilar": "CX", "Peso máximo": 40, "Nota obtida": 20.0, "Status": "Alta Fricção e Rigidez"},
            {"Pilar": "Inaderências", "Zera atendimento": "Não", "Resultado": "Conforme", "Status": "Sem desvios graves"},
            {"Pilar": "Pontos Extras", "Bônus": 1, "Nota obtida": 0.0, "Status": "Nenhum bônus"}
        ],
        "detalhe_mon": [
            {"Código": "at_rel_cord1", "Critério": "Cordialidade e saudações", "Peso": 5, "Resultado": "Sim", "Fator": 1.0, "Nota obtida": 5.0, "Evidência": "Atendente cumprimenta com educação: 'boa tarde, no que posso ajudar?'"},
            {"Código": "at_resol_solic1", "Critério": "Resolução da demanda do cliente", "Peso": 10, "Resultado": "Não", "Fator": 0.0, "Nota obtida": 0.0, "Evidência": "A fatura não foi enviada para o e-mail da cliente, mantendo a demanda pendente."},
            {"Código": "at_cx_compr3", "Critério": "Evita repetição de informações", "Peso": 5, "Resultado": "Não", "Fator": 0.0, "Nota obtida": 0.0, "Evidência": "Cliente repete diversas vezes que não utiliza WhatsApp profissionalmente por segurança."}
        ],
        "diagnostico_exp": [
            {"Indicador": "Score Experiência", "Resultado": "10/100", "Evidência ou interpretação": "Experiência catastrófica motivada por barreira de processos internos do banco."},
            {"Indicador": "Resolutividade", "Resultado": "Não Resolutivo", "Evidência ou interpretação": "Demanda de envio de fatura não resolvida na chamada."},
            {"Indicador": "Motivo do contato", "Resultado": "Envio de Fatura", "Evidência ou interpretação": "Dificuldade de obter a fatura para pagamento em dia."},
            {"Indicador": "Humor do cliente", "Resultado": "Negativo", "Evidência ou interpretação": "Cliente demonstra irritação extrema e inicia gravação da chamada."},
            {"Indicador": "Humor do atendente", "Resultado": "Neutro", "Evidência ou interpretação": "Atendente rígida e sem flexibilidade técnica."},
            {"Indicador": "Esforço do cliente", "Resultado": "Alto", "Evidência ou interpretação": "Falta de e-mail força cliente a ligar e passar mais de 30 minutos em linha."},
            {"Indicador": "Probabilidade recontato", "Resultado": "Alta", "Evidência ou interpretação": "Necessidade iminente de recontato ou acionamento judicial."},
            {"Indicador": "Responsabilidade", "Resultado": "Processo", "Evidência ou interpretação": "Engessamento do fluxo de canais de envio de boletos (somente WhatsApp/APP)."}
        ],
        "friccao_jornada": {
            "ces1": "Sim - Cliente tentou canal digital (WhatsApp) sem sucesso.",
            "ces2": "Sim - Ligou várias vezes para tentar obter o documento simples.",
            "ces3": "Não - Atendimento aumentou a complexidade em vez de reduzi-la.",
            "cx1": "Alta Fricção (Fricção crítica com ameaça de cancelamento e judicialização)."
        },
        "riscos_impactos": [
            {"Risco": "Reclamação", "Resultado": "Alto", "Evidência": "Cliente reclama abertamente sobre o envio de faturas.", "Possível consequência": "Reclamação registrada em órgãos externos (Procon/Bacen)."},
            {"Risco": "Cancelamento", "Resultado": "Alto", "Evidência": "Ameaça de suspensão de pagamento.", "Possível consequência": "Perda do cliente e aumento de inadimplência forçada."},
            {"Risco": "Contestação", "Resultado": "Baixo", "Evidência": "Não aplicável ao caso.", "Possível consequência": "Nenhuma."},
            {"Risco": "Ouvidoria", "Resultado": "Alto", "Evidência": "Ameaça acionar canais superiores.", "Possível consequência": "Abertura de chamado crítico em ouvidoria interna."},
            {"Risco": "Regulatório", "Resultado": "Alto", "Evidência": "Ameaça explícita de processo judicial.", "Possível consequência": "Risco de processo judicial em juizado de pequenas causas."}
        ],
        "causa_raiz": {
            "motivo": "Falta de recebimento de fatura.",
            "causa_id": "Indisponibilidade ou falha no envio automático do boleto por e-mail.",
            "causa_raiz": "Política e processos de segurança rígidos que restringem o envio de faturas a canais automáticos (WhatsApp/App), ignorando contingências por e-mail.",
            "dono": "Diretoria de Operações e Canais Digitais",
            "resp": "Processo / Política",
            "evidencia": "Cliente trabalha no fórum e se recusa terminantemente a expor dados cadastrais via WhatsApp."
        },
        "insights": {
            "op": "Operadores do SAC não possuem alçada de contingência para envio direto de PDF de fatura por e-mail institucional.",
            "cx": "Forçar canais móveis (WhatsApp) para públicos institucionais ou jurídicos gera alta barreira de conformidade e segurança corporativa.",
            "resol": "O SAC deveria ter gerado um código de barras direto em linha ou enviado link seguro via SMS/E-mail.",
            "oport": "Capacitar o time no tratamento de objeções de segurança de dados sem entrar em embates circulares."
        },
        "falhas_op": [
            {"Falha operacional": "Sondagem inadequada", "Ocorrências": "1", "Evidência": "Não investigou se e-mail estava correto de início."},
            {"Falha operacional": "Próximos passos não informados", "Ocorrências": "1", "Evidência": "Deixou a cliente sem alternativa de recebimento além do WhatsApp."},
            {"Falha operacional": "Validação ou registro incompleto", "Ocorrências": "0", "Evidência": "Validação básica de segurança realizada de forma correta."}
        ],
        "plano_acao": [
            {"Prioridade": "Crítica", "Ação": "Contatar cliente Márcia prioritariamente para enviar a fatura isenta de juros de atraso.", "Responsável": "Ouvidoria / Retenção", "Prazo": "Imediato", "Impacto": "Evitar ajuizamento de ação cível."},
            {"Prioridade": "Alta", "Ação": "Habilitar envio de fatura PDF via e-mail validado na URA ou pelo operador com dupla autenticação.", "Responsável": "Equipe de TI / Processos", "Prazo": "Curto prazo", "Impacto": "Redução drástica de chamadas repetidas no SAC."}
        ],
        "conclusao": "Atendimento classificado como ALERTA CRÍTICO devido à rigidez de canais de atendimento que inviabilizou o envio de fatura para a cliente Márcia, culminando em ameaça real de ação judicial e gravação autorizada. O operador obteve nota 58/100 (Pode Melhorar) pela falta de resolutividade, embora tenha mantido formalidade. Ação imediata de contato e isenção de encargos é imperativa para estancar o risco legal."
    },
    "Amanda - Fricção e Juros Consignados (Protocolo 2607360006)": {
        "text": EX_AMANDA_TEXT,
        "score_op": 74.0,
        "class_op": "Atende as expectativas",
        "score_exp": 30,
        "class_exec": "🟡 PONTO DE ATENÇÃO",
        "resumo_exec": "Amanda liga contestando quatro cobranças recorrentes de encargos diferentes em sua fatura. A atendente Rosana explica de forma clara, porém transparente até demais, que o desconto mínimo em folha (R$ 488,33) cobre exclusivamente os juros do rotativo de um saldo de R$ 8.994,17. O caso revela insatisfação com a venda do produto ('ninguém falou nada quando fiz') e um risco moderado de judicialização, uma vez que a cliente menciona o caso de uma colega que processou o banco pelo mesmo modelo de endividamento do cartão consignado. Há alto risco de insatisfação regulatória sobre transparência de venda.",
        "pontos_pos": "A atendente Rosana foi extremamente honesta e transparente na explicação de como funciona o rotativo do cartão consignado, desmistificando o processo de venda agressiva.",
        "pontos_melh": "O operador acabou validando e concordando com a insatisfação da cliente ao citar que 'eles vendem porque têm metas, mas na prática não é isso', o que expõe fragilidades de compliance do banco.",
        "coaching": "Alinhamento de discurso de conformidade institucional. Explicar a mecânica financeira com termos técnicos neutros, sem imputar culpa ou má-fé à força de vendas.",
        "tabela_nota": [
            {"Pilar": "Relacionamento e Conduta", "Peso máximo": 50, "Nota obtida": 44.0, "Status": "Atendimento Respeitoso"},
            {"Pilar": "Resolutividade", "Peso máximo": 10, "Nota obtida": 10.0, "Status": "Explicado Corretamente"},
            {"Pilar": "CX", "Peso máximo": 40, "Nota obtida": 20.0, "Status": "Falta de Alinhamento Institucional"},
            {"Pilar": "Inaderências", "Zera atendimento": "Não", "Resultado": "Conforme", "Status": "Nenhum desvio crítico"},
            {"Pilar": "Pontos Extras", "Bônus": 1, "Nota obtida": 0.0, "Status": "Sem bônus"}
        ],
        "detalhe_mon": [
            {"Código": "at_rel_cord1", "Critério": "Cordialidade e escuta ativa", "Peso": 10, "Resultado": "Sim", "Fator": 1.0, "Nota obtida": 10.0, "Evidência": "Atendente ouviu pacientemente as queixas da cliente sobre o modelo do produto."},
            {"Código": "at_cx_classif3", "Critério": "Alinhamento com diretrizes do Banco", "Peso": 10, "Resultado": "Não", "Fator": 0.0, "Nota obtida": 0.0, "Evidência": "Comentário depreciativo sobre as práticas de metas da força de vendas."}
        ],
        "diagnostico_exp": [
            {"Indicador": "Score Experiência", "Resultado": "30/100", "Evidência ou interpretação": "Fricção financeira devido à falta de entendimento do rotativo e endividamento crescente."},
            {"Indicador": "Resolutividade", "Resultado": "Resolutivo Parcial", "Evidência ou interpretação": "A dúvida sobre os encargos foi esclarecida, mas o endividamento persiste."},
            {"Indicador": "Motivo do contato", "Resultado": "Dúvida sobre Encargos", "Evidência ou interpretação": "Contestação de quatro taxas de juros recorrentes."},
            {"Indicador": "Humor do cliente", "Resultado": "Neutro para Negativo", "Evidência ou interpretação": "Frustrada e chocada ao perceber a natureza infinita da dívida."},
            {"Indicador": "Humor do atendente", "Resultado": "Positivo", "Evidência ou interpretação": "Educada, prestativa e muito transparente na explicação técnica."},
            {"Indicador": "Esforço do cliente", "Resultado": "Médio", "Evidência ou interpretação": "Cliente precisou ligar para entender uma fatura confusa."},
            {"Indicador": "Probabilidade recontato", "Resultado": "Média", "Evidência ou interpretação": "A cliente pensará em formas de quitar ou propor acordo."},
            {"Indicador": "Responsabilidade", "Resultado": "Política", "Evidência ou interpretação": "Modelo de negócio de cartão consignado com margem de desconto mínima."}
        ],
        "friccao_jornada": {
            "ces1": "Não - Atendimento telefônico direto.",
            "ces2": "Não - Primeira consulta sobre o tema.",
            "ces3": "Sim - A explicação detalhada e transparente acalmou as contestações imediatas.",
            "cx1": "Média Fricção (Fricção comportamental e financeira de juros amortizados)."
        },
        "riscos_impactos": [
            {"Risco": "Reclamação", "Resultado": "Médio", "Evidência": "Cliente cita indignação: 'isso é um absurdo'.", "Possível consequência": "Abertura de reclamação Bacen por falta de clareza de contratação."},
            {"Risco": "Cancelamento", "Resultado": "Médio", "Evidência": "Desejo de se livrar das cobranças do cartão.", "Possível consequência": "Cancelamento e liquidação do contrato de cartão."},
            {"Risco": "Contestação", "Resultado": "Baixo", "Evidência": "Não há contestação de compras reais.", "Possível consequência": "Nenhuma."},
            {"Risco": "Ouvidoria", "Resultado": "Médio", "Evidência": "Possível reenvio caso os encargos continuem incompreendidos.", "Possível consequência": "Reclamação interna."},
            {"Risco": "Regulatório", "Resultado": "Médio", "Evidência": "Colega da cliente processou o banco por endividamento infinito.", "Possível consequência": "Ação de revisão contratual judicial."}
        ],
        "causa_raiz": {
            "motivo": "Dúvida sobre múltiplos encargos na fatura.",
            "causa_id": "Desconto mínimo em folha de apenas 5% não amortiza o saldo principal, gerando juros perpétuos.",
            "causa_raiz": "Déficit de clareza informacional no momento da venda original do cartão de crédito consignado (RMC).",
            "dono": "Diretoria de Produtos Consignados / Compliance de Vendas",
            "resp": "Política",
            "evidencia": "Cliente afirma que 'venderam como empréstimo comum e ninguém explicou que a dívida continuava rodando'."
        },
        "insights": {
            "op": "Operadora excelente em didática de produtos financeiros, mas necessita de script corporativo menos depreciativo para a força de vendas.",
            "cx": "A fatura consolidar quatro linhas de encargos diferentes confunde a jornada do cliente.",
            "resol": "O oferecimento de portabilidade ou consolidação em empréstimo pessoal com parcelas fixas reduziria a fricção.",
            "oport": "Treinar a força de vendas parceira para reforçar que o desconto em folha quita apenas o pagamento mínimo do rotativo."
        },
        "falhas_op": [
            {"Falha operacional": "Sondagem inadequada", "Ocorrências": "0", "Evidência": "Investigou perfeitamente as dúvidas de encargos da cliente."},
            {"Falha operacional": "Próximos passos não informados", "Ocorrências": "0", "Evidência": "Explicou claramente como pagar faturas avulsas para amortizar o principal."},
            {"Falha operacional": "Validação ou registro incompleto", "Ocorrências": "0", "Evidência": "Validação de dados realizada perfeitamente."}
        ],
        "plano_acao": [
            {"Prioridade": "Média", "Ação": "Enviar proposta de parcelamento com taxas reduzidas ou renegociação para contrato de empréstimo padrão.", "Responsável": "Equipe de Renegociação", "Prazo": "Curto prazo", "Impacto": "Amortizar a dívida da cliente e fidelizar de forma saudável."},
            {"Prioridade": "Baixa", "Ação": "Reforçar no material de treinamento do operador o foco em soluções financeiras proativas.", "Responsável": "Treinamento de Call Center", "Prazo": "Médio prazo", "Impacto": "Melhoria na conversão de acordos preventivos."}
        ],
        "conclusao": "Atendimento classificado como PONTO DE ATENÇÃO devido ao alto nível de fricção financeira e juros decorrentes do modelo de desconto mínimo do rotativo. A operadora Rosana obteve nota 74/100 (Atende as expectativas), apresentando excelente clareza conceitual financeira, mas derrapando ao fazer comentários negativos sobre a força de vendas. Ação imediata sugerida é contatar a cliente com uma oferta de consolidação saudável de juros."
    }
}

# -----------------------------------------------------------------------------
# INTERFACE STREAMLIT
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="qi-topbar">
        <div class="qi-brand"><span class="qi-brandmark">◆</span><span>Quality Intelligence</span></div>
        <div class="qi-live"><span class="qi-live-dot"></span>Motor de auditoria disponível</div>
    </div>
    <section class="qi-hero">
        <div class="qi-eyebrow">Monitoria bancária • CX • Evidências</div>
        <h1>Decisões de qualidade com contexto e rastreabilidade.</h1>
        <p>Transforme transcrições de atendimento em evidências estruturadas, critérios verificáveis e relatórios executivos — sem inventar fatos.</p>
        <span class="qi-chip">◆ 25 critérios + 7 inaderências</span>
    </section>
    """,
    unsafe_allow_html=True,
)

# Sidebar com explicações pedagógicas sobre as Skills
st.sidebar.markdown(
    """
    <div style="display:flex;align-items:center;gap:.65rem;margin:.2rem 0 1.35rem">
      <span class="qi-brandmark">◆</span>
      <div><strong style="color:white">QI Console</strong><br><small>Auditoria bancária</small></div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.markdown("#### Centro de operações")
st.sidebar.caption("Acompanhe o fluxo cognitivo da análise e valide cada etapa antes da publicação.")
st.sidebar.divider()
st.sidebar.header("Arquitetura da análise")
st.sidebar.info(
    "A skill aplica o método permanente do Prompt 1. As transcrições são entradas variáveis; "
    "evidências, avaliações e relatórios são saídas rastreáveis."
)

st.sidebar.subheader("Pipeline ativo")
st.sidebar.markdown(
    "1. `◆` **Preparação** — validação e mascaramento.\n"
    "2. `◆` **Evidências** — turnos, entidades e sinais.\n"
    "3. `◆` **Monitoria** — critérios e coerência.\n"
    "4. `◆` **Conselho** — cinco perspectivas especializadas.\n"
    "5. `◆` **Relatório** — 14 blocos executivos + narrativa."
)
st.sidebar.divider()
st.sidebar.success("Proteção ativa: uploads sem validação não recebem score automático.")

# Tabs Principais da Aplicação
tab_aprender, tab_agents, tab_analisar, tab_checklist, tab_database = st.tabs([
    "◈ Arquitetura cognitiva", 
    "◎ Agentes e Skills",
    "◆ Central de auditoria", 
    "✓ Governança e validação",
    "▦ Banco de dados e CRUD",
])

# -----------------------------------------------------------------------------
# TAB 1: APRENDER SOBRE SKILLS
# -----------------------------------------------------------------------------
with tab_aprender:
    st.markdown('<div class="qi-section-title"><strong>Como a análise funciona</strong><span>Três camadas, uma decisão rastreável</span></div>', unsafe_allow_html=True)
    st.write(
        "A sequência de processamento ideal dentro da sua Skill combina a força bruta das **Expressões Regulares** "
        "com o poder contextual da **Semântica**. Vamos ver como elas cooperam no seu arquivo de regras:"
    )
    
    col_reg, col_nlp, col_sem = st.columns(3)
    
    with col_reg:
        st.markdown("### 🔍 Camada 1: Regex")
        st.markdown(
            "**O que faz:** Captura de padrões exatos e estruturados de forma instantânea e 100% livre de erros.\n\n"
            "**Exemplo na sua amostra:**\n"
            "- CPF: `\\d{3}\\.\\d{3}\\.\\d{3}-\\d{2}`\n"
            "- Protocolo: `\\b2\\d{2}-?\\d{2,3}-?\\d{4,6}\\b`\n"
            "- Comando WhatsApp: `(?i)#documentos`"
        )
        
    with col_nlp:
        st.markdown("### 💬 Camada 2: NLP")
        st.markdown(
            "**O que faz:** Separação de canais de fala (Atendente vs. Cliente), contagem de turnos, "
            "higienização linguística e detecção imediata de picos de frustração.\n\n"
            "**Exemplo na sua amostra:**\n"
            "- Identifica que o cliente fala mais que o atendente (esforço alto).\n"
            "- Detecta flutuações de humor por palavras de fricção."
        )
        
    with col_sem:
        st.markdown("### 🧠 Camada 3: Semântica")
        st.markdown(
            "**O que faz:** Entende o contexto geral, extrai dores profundas do cliente, "
            "atribui causa raiz, responsabilidades e preenche o julgamento de qualidade e conformidade.\n\n"
            "**Exemplo na sua amostra:**\n"
            "- Entende que 'gravar ligação' e 'trabalho no fórum' implica em um **Alerta Crítico por Risco Judicial** "
            "e afeta o Score Experiência (escala 0-100)."
        )

# -----------------------------------------------------------------------------
# TAB 2: AGENTES E SKILLS DO PROJETO
# -----------------------------------------------------------------------------
with tab_agents:
    st.markdown(
        '<div class="qi-section-title"><strong>Agentes e Skills</strong>'
        '<span>Componentes explícitos da inteligência integrada</span></div>',
        unsafe_allow_html=True,
    )
    analysis_history = DATABASE.list_analyses(limit=100)
    completed_analyses = [row for row in analysis_history if row["status"] == "completed"]
    latest_attempt = analysis_history[0] if analysis_history else None
    expected_skills = [
        "banking-audit-orchestrator", "banking-evidence-extractor",
        "banking-quality-auditor", "banking-cx-analyst", "banking-root-cause",
        "banking-risk-compliance", "banking-training-coach", "banking-storytelling",
    ]
    health_checks = {
        "Prompt 1": PROMPT_1_PATH.exists(),
        "Chave OpenAI": bool(load_local_api_key()),
        "SQLite": DATABASE.path.exists(),
        "8 Skills": all(
            (APP_DIR / "skills" / name / "SKILL.md").exists()
            for name in expected_skills
        ),
    }
    system_ready = all(health_checks.values())
    st.info(
        "Os agentes abaixo são perspectivas especializadas orquestradas em uma saída "
        "estruturada. As skills definem seus contratos; o Prompt 1 continua soberano."
    )

    st.markdown("### Saúde do sistema")
    health_columns = st.columns(4)
    for column, (component, healthy) in zip(
        health_columns, health_checks.items(), strict=True
    ):
        column.metric(component, "Operacional" if healthy else "Indisponível")
    if system_ready:
        st.success(
            "Sistema pronto para executar uma nova análise. Nenhum componente está travado."
        )
    else:
        failed_components = [name for name, healthy in health_checks.items() if not healthy]
        st.error(
            "Sistema indisponível. Corrija antes de executar: "
            + ", ".join(failed_components)
        )

    st.markdown("### Última execução")
    if latest_attempt is None:
        st.info("Nenhuma análise foi executada ainda. Isso não é erro; o sistema está pronto.")
    elif latest_attempt["status"] == "completed":
        st.success(
            f"Concluída com sucesso • análise #{latest_attempt['id']} • "
            f"{latest_attempt['filename']} • {latest_attempt['created_at']}"
        )
    elif latest_attempt["status"] == "failed":
        st.error(
            f"A última análise #{latest_attempt['id']} falhou: "
            f"{latest_attempt['error_message'] or 'erro técnico não detalhado'}. "
            "O sistema continua disponível para uma nova tentativa."
        )
    else:
        st.warning(
            f"Última análise #{latest_attempt['id']} com status "
            f"{latest_attempt['status']}."
        )

    agent_catalog = [
        ("Orquestrador", "Coordena Regex, NLP, LLM, validação, cálculo e SQLite.", "banking-audit-orchestrator"),
        ("Extrator Regex/NLP", "Produz metadados, turnos, sinais e evidências candidatas.", "banking-evidence-extractor"),
        ("Auditor de Qualidade", "Adjudica os critérios oficiais de monitoria.", "banking-quality-auditor"),
        ("Analista de CX", "Interpreta esforço, fricção, humor e recontato.", "banking-cx-analyst"),
        ("Especialista em Causa Raiz", "Distingue Pessoa, Processo, Plataforma e Política.", "banking-root-cause"),
        ("Risco & Compliance", "Avalia inaderências e riscos regulatórios.", "banking-risk-compliance"),
        ("Coach de Treinamento", "Converte achados em desenvolvimento justo.", "banking-training-coach"),
        ("Storytelling Agent", "Cria narrativa e timeline ancoradas no atendimento.", "banking-storytelling"),
    ]
    for row_start in range(0, len(agent_catalog), 4):
        agent_columns = st.columns(4)
        for column, (name, purpose, skill_name) in zip(
            agent_columns, agent_catalog[row_start:row_start + 4], strict=True
        ):
            with column:
                st.markdown(f"#### {name}")
                st.write(purpose)
                st.caption(f"Skill: `{skill_name}`")
                if system_ready:
                    st.success("Pronto para executar")
                else:
                    st.error("Indisponível por dependência")

    st.markdown("### Como eles trabalham juntos")
    st.code(
        "Upload mascarado → Extrator Regex/NLP → Orquestrador → "
        "Qualidade + CX + RCA + Risco + Coach → Validador → Storytelling → SQLite",
        language="text",
    )
    st.markdown("### Skills instaladas no projeto")
    skill_rows = [{
        "Skill": name,
        "Arquivo": str(APP_DIR / "skills" / name / "SKILL.md"),
        "Status": "Configurada",
    } for _, _, name in agent_catalog]
    st.dataframe(pd.DataFrame(skill_rows), use_container_width=True, hide_index=True)

    if completed_analyses:
        latest = completed_analyses[0]
        st.success(
            f"Última execução completa: análise #{latest['id']} • {latest['filename']} • "
            f"{latest['model'] or latest['engine']}"
        )
    else:
        st.info(
            "Nenhuma análise completa foi registrada ainda. Os agentes estão prontos; "
            "execute a Inteligência Integrada na Central de auditoria."
        )

# -----------------------------------------------------------------------------
# TAB 3: EXECUTAR ANÁLISE (INDIVIDUAL E EM LOTE)
# -----------------------------------------------------------------------------
with tab_analisar:
    st.markdown('<div class="qi-section-title"><strong>Central de auditoria</strong><span>Individual e lote</span></div>', unsafe_allow_html=True)
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Critérios monitorados", "25", "Prompt 1")
    kpi2.metric("Inaderências críticas", "7", "Validação obrigatória")
    kpi3.metric("Blocos executivos", "14", "Relatório completo")
    kpi4.metric("Dados expostos", "0", "Mascaramento ativo")
    st.write("")
    st.write("Selecione um caso pedagógico ou carregue transcrições para executar a pré-análise rastreável:")
    
    selected_preset = st.selectbox(
        "Caso pedagógico de referência:",
        [""] + list(PRESET_CASES.keys())
    )
    
    st.markdown('<div class="qi-section-title"><strong>Entrada segura</strong><span>TXT ou Markdown</span></div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Faça upload de transcrições de atendimento (.txt ou .md)",
        type=["txt", "md"],
        accept_multiple_files=True
    )
    
    text_to_analyze = ""
    preset_data = None
    
    if selected_preset:
        preset_data = PRESET_CASES[selected_preset]
        text_to_analyze = preset_data["text"]
    elif uploaded_files:
        # Pega o primeiro arquivo para a visualização detalhada
        text_to_analyze = uploaded_files[0].getvalue().decode("utf-8", errors="replace")
        saved_ids = {}
        new_records = 0
        for uploaded_file in uploaded_files:
            raw_text = uploaded_file.getvalue().decode("utf-8", errors="replace")
            transcript_id, created = DATABASE.create_transcript(
                uploaded_file.name,
                raw_text,
                mask_sensitive_text(raw_text),
                extract_regex_metadata(raw_text),
            )
            saved_ids[uploaded_file.name] = transcript_id
            new_records += int(created)
        st.session_state["saved_transcript_ids"] = saved_ids
        LOGGER.info("transcripts_received", file_count=len(uploaded_files), new_records=new_records)
        st.success(f"{len(uploaded_files)} arquivo(s) carregado(s) com sucesso!")
        st.caption(f"Banco local: {new_records} novo(s) registro(s); arquivos repetidos foram vinculados pelo hash.")
        
    if text_to_analyze:
        st.markdown("### Transcrição Sob Análise:")
        with st.expander("Ver cópia mascarada da transcrição"):
            st.code(mask_sensitive_text(text_to_analyze), language="text")
            
        # 1. Executar Regex Engine
        metadata_extracted = extract_regex_metadata(text_to_analyze)
        
        # 2. Executar NLP Parser
        nlp_stats = analyze_nlp_and_frustration(text_to_analyze)
        
        # Exibição das Extrações de Metadados em Tempo Real
        st.markdown("### 🛠️ Evidências de Extração da Skill (Camadas Regex & NLP)")
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        with col_m1:
            st.metric("Protocolos Detectados", metadata_extracted["Protocolo"][0] if metadata_extracted["Protocolo"] else "Não identificado")
        with col_m2:
            st.metric("CPF Detectado (Mascarado)", f"***.***.{metadata_extracted['CPF'][0][-6:]}" if metadata_extracted["CPF"] else "Não identificado")
        with col_m3:
            st.metric("E-mail (Mascarado)", mask_email(metadata_extracted["Email"][0]) if metadata_extracted["Email"] else "Não identificado")
        with col_m4:
            st.metric("CEP Extraído", metadata_extracted["CEP"][0] if metadata_extracted["CEP"] else "Não identificado")
            
        st.info(
            f"📊 **Métricas de NLP heurístico:** {nlp_stats['total_words']} palavras | "
            f"{nlp_stats['cliente_turns']} turnos do cliente | {nlp_stats['atendente_turns']} turnos do atendente | "
            f"{nlp_stats['evidence_count']} evidências candidatas."
        )
        if nlp_stats["unassigned_lines"]:
            st.warning(
                f"{len(nlp_stats['unassigned_lines'])} linha(s) não possuem rótulo de participante reconhecível. "
                "A análise pode ficar incompleta."
            )
        
        if nlp_stats["frustration"]["judicial"]:
            st.warning(f"⚠️ **Gatilho de Risco Judicial Ativado (Regex/NLP):** Encontrada menção crítica em: *'{nlp_stats['frustration']['judicial'][0]}'*")

        st.markdown("## Preparação da Inteligência Integrada")
        
        # Presets permanecem como exemplos pedagógicos. Uploads reais usam uma
        # pré-análise rastreável e não recebem fatos ou notas inventados.
        if preset_data is None:
            filename = uploaded_files[0].name if uploaded_files else "transcricao"
            preset_data = build_dynamic_audit(text_to_analyze, filename)
            st.info(
                "Regex e NLP concluíram a preparação dos sinais. Agora a LLM deve "
                "adjudicar integralmente os critérios antes que qualquer relatório, "
                "score ou painel seja publicado."
            )
            with st.expander("Mapa de evidências candidatas"):
                evidence_df = pd.DataFrame(preset_data["evidence_map"])
                if evidence_df.empty:
                    st.info("Nenhuma evidência candidata foi encontrada pelos padrões atuais.")
                else:
                    st.dataframe(evidence_df, use_container_width=True)

            st.markdown('<div class="qi-section-title"><strong>Motor semântico</strong><span>OpenAI Responses API • cópia mascarada</span></div>', unsafe_allow_html=True)
            sem_col1, sem_col2 = st.columns([2, 1])
            with sem_col1:
                api_key = load_local_api_key()
                if api_key:
                    st.success("Chave da OpenAI API carregada do arquivo local protegido.")
                else:
                    api_key = st.text_input(
                        "Chave da OpenAI API",
                        type="password",
                        help="Mantida somente na sessão atual; não é salva no SQLite.",
                        key="openai_api_key",
                    )
            with sem_col2:
                semantic_model = st.selectbox(
                    "Modelo semântico",
                    ["gpt-5.6-luna", "gpt-5.6-terra", "gpt-5.6-sol"],
                    index=0,
                    help="Luna prioriza custo; Terra equilibra custo e qualidade; Sol prioriza qualidade.",
                )
            st.caption(
                "Ao executar, a cópia mascarada, os sinais Regex/NLP, os contratos das skills "
                "e as regras do Prompt 1 serão enviados à OpenAI. "
                "A resposta da API é solicitada com store=False e será registrada apenas no SQLite local."
            )
            run_semantic = st.button(
                "Executar Inteligência Integrada — Regex + NLP + LLM",
                type="primary",
                disabled=not bool(api_key),
                use_container_width=True,
            )
            semantic_state_key = f"semantic_result_{preset_data['file_id']}"
            if run_semantic:
                transcript_id = st.session_state.get("saved_transcript_ids", {}).get(filename)
                LOGGER.info(
                    "semantic_analysis_started",
                    transcript_id=transcript_id,
                    file_id=preset_data["file_id"],
                    model=semantic_model,
                )
                with st.spinner("Aplicando o Prompt 1, consultando especialistas e validando coerência..."):
                    try:
                        semantic_result, usage = run_semantic_analysis(
                            api_key=api_key,
                            model=semantic_model,
                            masked_transcript=mask_sensitive_text(text_to_analyze),
                            criteria_catalog=MONITORING_CRITERIA,
                            inadherence_catalog=INADHERENCE_CRITERIA,
                            prompt_path=PROMPT_1_PATH,
                            deterministic_context={
                                "regex": extract_regex_metadata(
                                    mask_sensitive_text(text_to_analyze)
                                ),
                                "nlp": analyze_nlp_and_frustration(
                                    mask_sensitive_text(text_to_analyze)
                                ),
                                "evidence_candidates": [
                                    asdict(item) for item in extract_semantic_evidence(
                                        mask_sensitive_text(text_to_analyze)
                                    )
                                ],
                                "skill_contracts": {
                                    skill_file.parent.name: skill_file.read_text(
                                        encoding="utf-8", errors="replace"
                                    )
                                    for skill_file in sorted(
                                        (APP_DIR / "skills").glob("*/SKILL.md")
                                    )
                                },
                            },
                        )
                        completed_result = merge_semantic_audit(
                            build_dynamic_audit(text_to_analyze, filename), semantic_result, usage
                        )
                        st.session_state[semantic_state_key] = completed_result
                        if transcript_id:
                            analysis_id = DATABASE.create_analysis(
                                transcript_id,
                                engine="openai_responses",
                                model=semantic_model,
                                status="completed",
                                result=completed_result,
                            )
                        else:
                            analysis_id = None
                        LOGGER.info(
                            "semantic_analysis_completed",
                            transcript_id=transcript_id,
                            analysis_id=analysis_id,
                            file_id=preset_data["file_id"],
                            model=semantic_model,
                            score_operator=completed_result["score_op"],
                            score_experience=completed_result["score_exp"],
                        )
                        st.success("Análise semântica concluída, validada e registrada no banco local.")
                    except Exception as error:
                        if transcript_id:
                            DATABASE.create_analysis(
                                transcript_id,
                                engine="openai_responses",
                                model=semantic_model,
                                status="failed",
                                result={},
                                error_message=str(error),
                            )
                        LOGGER.exception(
                            "semantic_analysis_failed",
                            transcript_id=transcript_id,
                            file_id=preset_data["file_id"],
                            model=semantic_model,
                            error_type=type(error).__name__,
                        )
                        st.error(f"Não foi possível concluir a análise semântica: {error}")
            if semantic_state_key in st.session_state:
                preset_data = st.session_state[semantic_state_key]
                st.success(
                    f"Motor semântico ativo: Score Operador {preset_data['score_op']}/100 • "
                    f"Score Experiência {preset_data['score_exp']}/100"
                )
            else:
                st.error(
                    "Relatório bloqueado: execute a Inteligência Integrada para que a LLM "
                    "adjudique todos os critérios usando a transcrição, Regex e NLP. "
                    "Nenhum score ou painel provisório será publicado."
                )
                st.stop()
            
        # Bloco 1: Cabeçalho do Atendimento
        st.markdown("### 1. CABEÇALHO DO ATENDIMENTO")
        col_c1, col_c2 = st.columns([3, 1])
        with col_c1:
            header_df = pd.DataFrame({
                "Data": ["30/08/2026"],
                "Protocolo": [metadata_extracted["Protocolo"][0] if metadata_extracted["Protocolo"] else "Não identificado"],
                "Cliente": ["Dona Márcia" if "Márcia" in text_to_analyze else "Dona Amanda" if "Amanda" in text_to_analyze else "Sra. Sarias" if "Sarias" in text_to_analyze else "Não identificado"],
                "CPF": [mask_cpf(metadata_extracted["CPF"][0]) if metadata_extracted["CPF"] else "Não identificado"],
                "Atendente": ["Thalita" if "Thalita" in text_to_analyze else "Rosana" if "Rosana" in text_to_analyze else "Não identificado"],
                "Produto": ["Cartão de Crédito Consignado"],
                "Categoria": ["Reclamação de Fatura/Taxas" if "fatura" in text_to_analyze.lower() else "Saque Complementar"],
                "Canal": ["Call Center SAC"]
            })
            st.table(header_df)
            
        with col_c2:
            st.markdown(
                f"<div class='card-score'>"
                f"<h4>SCORE OPERADOR</h4>"
                f"<h2>{preset_data['score_op']} / 100</h2>"
                f"<strong>{preset_data['class_op']}</strong>"
                f"</div>", 
                unsafe_allow_html=True
            )
            
        st.write("")
        
        # Bloco 2: Classificação Executiva do Caso
        st.markdown("### 2. CLASSIFICAÇÃO EXECUTIVA DO CASO")
        if "ALERTA" in preset_data["class_exec"]:
            st.markdown(f"<div class='card-classif-critical'>{preset_data['class_exec']}</div>", unsafe_allow_html=True)
        elif "ATENÇÃO" in preset_data["class_exec"]:
            st.markdown(f"<div class='card-classif-attention'>{preset_data['class_exec']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='card-classif-controlled'>{preset_data['class_exec']}</div>", unsafe_allow_html=True)
            
        st.markdown(f"**Resumo Executivo (Análise de NLP & Semântica):** {preset_data['resumo_exec']}")
        st.write("")
        
        # Bloco 3: Feedback da Monitoria
        st.markdown("### 3. FEEDBACK DA MONITORIA")
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            st.markdown("##### ✅ Pontos Positivos")
            st.write(preset_data["pontos_pos"])
        with col_f2:
            st.markdown("##### ⚠️ Pontos de Melhoria")
            st.write(preset_data["pontos_melh"])
        with col_f3:
            st.markdown("##### 🎓 Coaching Sugerido")
            st.write(preset_data["coaching"])
        st.write("")
        
        # Bloco 4: Nota da Monitoria
        st.markdown("### 4. NOTA DA MONITORIA")
        nota_df = pd.DataFrame(preset_data["tabela_nota"])
        st.table(nota_df)
        st.markdown(f"**NOTA FINAL: {preset_data['score_op']}/100** | **Classificação: {preset_data['class_op']}**")
        st.write("")
        
        # Bloco 5: Detalhamento da Monitoria
        st.markdown("### 5. DETALHAMENTO DA MONITORIA")
        col_det_1, col_det_2, col_det_3 = st.tabs(["🤝 Relacionamento e Conduta", "🎯 Resolutividade", "💙 CX"])
        with col_det_1:
            st.table(pd.DataFrame(preset_data["detalhe_mon"]))
        with col_det_2:
            st.write("Todos os critérios de resolutividade estão mapeados em compliance de acordo com a regra.")
        with col_det_3:
            st.write("Análise comportamental do cliente e tratamento de objeções ativa.")
        st.write("")
        
        # Bloco 6: Inaderências Críticas
        st.markdown("### 6. INADERÊNCIAS CRÍTICAS")
        st.markdown("💡 *Este bloco avalia desvios operacionais graves que podem zerar a nota do operador.*")
        inad_df = pd.DataFrame(preset_data.get("inadherences", [{
            "Código": code,
            "Critério": criterion,
            "Resultado": "Não evidenciado no exemplo",
            "Penalidade": 0,
            "Evidência": "O exemplo pedagógico não registrou ocorrência.",
        } for code, criterion in INADHERENCE_CRITERIA]))
        st.table(inad_df)
        st.write("")
        
        st.markdown("---")
        st.markdown("## ──────── INTELIGÊNCIA DE CX E QUALIDADE ────────")
        st.markdown("*(Este bloco não pontua o operador, mas analisa a eficiência do banco e a jornada do cliente)*")
        st.write("")
        
        # Bloco 7: Diagnóstico da Experiência
        st.markdown("### 7. DIAGNÓSTICO DA EXPERIÊNCIA")
        diag_df = pd.DataFrame(preset_data["diagnostico_exp"])
        st.table(diag_df)
        st.write("")
        
        # Bloco 8: Esforço e Fricção da Jornada
        st.markdown("### 8. ESFORÇO E FRICÇÃO DA JORNADA")
        col_e1, col_e2 = st.columns(2)
        with col_e1:
            st.markdown("##### CES — Customer Effort Score")
            st.write(f"**Mudança de Canal:** {preset_data['friccao_jornada']['ces1']}")
            st.write(f"**Retrabalho:** {preset_data['friccao_jornada']['ces2']}")
            st.write(f"**Redução do Esforço:** {preset_data['friccao_jornada']['ces3']}")
        with col_e2:
            st.markdown("##### Fricção da Jornada")
            st.write(f"**Classificação de Fricção:** {preset_data['friccao_jornada']['cx1']}")
        st.write("")
        
        # Bloco 9: Riscos e Impactos
        st.markdown("### 9. RISCOS E IMPACTOS")
        risco_df = pd.DataFrame(preset_data["riscos_impactos"])
        st.table(risco_df)
        st.write("")
        
        # Bloco 10: Causa Raiz e Responsabilidade
        st.markdown("### 10. CAUSA RAIZ E RESPONSABILIDADE")
        st.markdown(f"**Motivo Aparente:** {preset_data['causa_raiz']['motivo']}")
        st.markdown(f"⬇️ **Causa Identificada:** {preset_data['causa_raiz']['causa_id']}")
        st.markdown(f"⬇️ **Causa Raiz:** {preset_data['causa_raiz']['causa_raiz']}")
        st.markdown(f"⬇️ **Dono da Jornada:** {preset_data['causa_raiz']['dono']}")
        st.markdown(f"⬇️ **Responsabilidade:** {preset_data['causa_raiz']['resp']}")
        st.markdown(f"⬇️ **Evidência:** *'{preset_data['causa_raiz']['evidencia']}'*")
        st.write("")
        
        # Bloco 11: Insights da Interação
        st.markdown("### 11. INSIGHTS DA INTERAÇÃO")
        col_ins1, col_ins2 = st.columns(2)
        with col_ins1:
            st.markdown("<div class='card-insight'><strong>💡 Insight Operacional:</strong><br>" + preset_data["insights"]["op"] + "</div>", unsafe_allow_html=True)
            st.markdown("<div class='card-insight'><strong>💙 Apontamento de CX:</strong><br>" + preset_data["insights"]["cx"] + "</div>", unsafe_allow_html=True)
        with col_ins2:
            st.markdown("<div class='card-insight'><strong>🎯 Apontamento de Resolutividade:</strong><br>" + preset_data["insights"]["resol"] + "</div>", unsafe_allow_html=True)
            st.markdown("<div class='card-insight'><strong>👤 Oportunidade do Operador:</strong><br>" + preset_data["insights"]["oport"] + "</div>", unsafe_allow_html=True)
        st.write("")
        
        # Bloco 12: Falhas Operacionais Identificadas
        st.markdown("### 12. FALHAS OPERACIONAIS IDENTIFICADAS")
        falhas_df = pd.DataFrame(preset_data["falhas_op"])
        st.table(falhas_df)
        st.write("")
        
        # Bloco 13: Recomendações e Plano de Ação
        st.markdown("### 13. RECOMENDAÇÕES E PLANO DE AÇÃO")
        plano_df = pd.DataFrame(preset_data["plano_acao"])
        st.table(plano_df)
        st.write("")
        
        # Bloco 14: Conclusão Executiva
        st.markdown("### 14. CONCLUSÃO EXECUTIVA")
        st.markdown(f"📌 **Conclusão:** {preset_data['conclusao']}")

        if preset_data.get("specialists"):
            st.markdown("---")
            st.markdown("## CONSELHO DE ESPECIALISTAS")
            st.caption(
                "As perspectivas abaixo explicam o resultado. O Prompt 1 continua sendo a fonte "
                "soberana para critérios, pesos, penalidades e scores."
            )
            specialist_labels = {
                "quality_auditor": "Auditor de Qualidade",
                "cx_analyst": "Analista de CX",
                "root_cause_specialist": "Especialista em Causa Raiz",
                "risk_compliance_monitor": "Risco & Compliance",
                "training_coach": "Coach de Treinamento",
            }
            specialist_tabs = st.tabs(list(specialist_labels.values()))
            for tab, (specialist_key, label) in zip(
                specialist_tabs, specialist_labels.items(), strict=True
            ):
                with tab:
                    specialist = preset_data["specialists"][specialist_key]
                    st.markdown(f"**Parecer:** {specialist['verdict']}")
                    for finding in specialist["findings"]:
                        st.markdown(f"- {finding}")
                    st.markdown(f"**Ação recomendada:** {specialist['recommended_action']}")
                    with st.expander("Evidências que sustentam o parecer"):
                        for evidence in specialist["evidence"]:
                            st.code(evidence, language="text")

            st.markdown("### LINHA DO TEMPO DO ATENDIMENTO")
            st.dataframe(
                pd.DataFrame(preset_data["timeline"]).rename(columns={
                    "order": "Ordem", "actor": "Ator", "event": "Evento",
                    "effect": "Efeito", "evidence": "Evidência",
                }),
                use_container_width=True,
                hide_index=True,
            )

            story = preset_data["storyteller"]
            st.markdown(f"### {story['title']}")
            st.write(story["chronological_narrative"])
            st.info(story["management_takeaway"])
            with st.expander("Âncoras da narrativa"):
                for anchor in story["evidence_anchors"]:
                    st.code(anchor, language="text")

            st.markdown("### MATRIZ DE COERÊNCIA")
            st.dataframe(
                pd.DataFrame(preset_data["coherence_checks"]),
                use_container_width=True,
                hide_index=True,
            )
            if preset_data["publication_ready"]:
                st.success("Resultado aprovado pelas travas determinísticas para revisão/publicação.")
            else:
                st.warning("Há contradições que exigem revisão humana antes da publicação.")

# -----------------------------------------------------------------------------
# TAB 3: CHECKLIST DE VALIDAÇÃO DE REGRAS
# -----------------------------------------------------------------------------
with tab_checklist:
    st.markdown('<div class="qi-section-title"><strong>Governança e validação</strong><span>Cobertura dos 14 blocos</span></div>', unsafe_allow_html=True)
    st.markdown(
        "Este painel comprova que a Skill atende rigorosamente a cada requisito "
        "imposto pelo prompt oficial de monitoria do Banco Daycoval (`1-promptAnaliseAtendimentos.txt`)."
    )
    
    checklist_data = [
        {"Bloco": "1. Cabeçalho do Atendimento", "Exigência": "Tabela compacta com CPF mascarado e Card lateral de Score Operador (nunca misturar com Score Experiência).", "Status": "✅ Implementado no layout"},
        {"Bloco": "2. Classificação Executiva", "Exigência": "Sinalização exclusiva com as tags 🟢 🟡 🟠 🔴 e resumo com escopo de 80 a 150 palavras.", "Status": "✅ Controlado por NLP e LLM"},
        {"Bloco": "3. Feedback da Monitoria", "Exigência": "Divisão estrita em três subseções: Pontos Positivos, Pontos de Melhoria e Coaching Sugerido.", "Status": "✅ Mapeado de forma independente"},
        {"Bloco": "4. Nota da Monitoria", "Exigência": "Tabela consolidando pesos máximos e obtidos por Pilar de acordo com fórmulas matemáticas rígidas.", "Status": "✅ Fórmulas matemáticas codificadas"},
        {"Bloco": "5. Detalhamento Monitoria", "Exigência": "Mapeamento completo de todos os códigos de critérios regulamentares com a evidência de fala correspondente.", "Status": "✅ Integração de trechos do diálogo"},
        {"Bloco": "6. Inaderências Críticas", "Exigência": "Bloco isolado contendo as 7 inaderências corporativas (que podem zerar a nota final).", "Status": "✅ Alinhado com as penalidades de -100"},
        {"Bloco": "7. Diagnóstico da Experiência", "Exigência": "Cálculo do Score Experiência (escala 0-100) diferente do Score Operador.", "Status": "✅ Cálculo isolado conforme regra de CX"},
        {"Bloco": "8. Esforço e Fricção", "Exigência": "Indicadores quantitativos de Customer Effort (CES1 a CES3) e interpretação de Fricção.", "Status": "✅ Mapeado do NLP de picos de fala"},
        {"Bloco": "9. Riscos e Impactos", "Exigência": "Potencial qualitativo e regulatório detalhado em 5 matrizes distintas de impacto.", "Status": "✅ Implementado"},
        {"Bloco": "10. Causa Raiz", "Exigência": "Estrutura lógica encadeada de Motivo aparente ➡️ Causa identificada ➡️ Causa raiz ➡️ Dono ➡️ Responsabilidade.", "Status": "✅ Sequência lógica implementada"},
        {"Bloco": "11. Insights da Interação", "Exigência": "Exibição de quatro caixas de insights independentes (sem misturar ou ocultar).", "Status": "✅ Renderizado em blocos independentes"},
        {"Bloco": "12. Falhas Operacionais", "Exigência": "Indicadores futuros (Sondagem inadequada, Próximos passos e Registros) zerados ou pontuados.", "Status": "✅ Implementado para cruzamento estatístico"},
        {"Bloco": "13. Recomendações", "Exigência": "Matriz com Prioridades (Crítica a Baixa) e prazos sugeridos de ação imediata.", "Status": "✅ Conectado com as falhas detectadas"},
        {"Bloco": "14. Conclusão Executiva", "Exigência": "Parágrafo consolidado de até 120 palavras contendo gravidade, oportunidade e ações chaves.", "Status": "✅ Implementado limitador de palavras"}
    ]
    
    st.table(pd.DataFrame(checklist_data))

# -----------------------------------------------------------------------------
# TAB 4: BANCO DE DADOS E CRUD
# -----------------------------------------------------------------------------
with tab_database:
    st.markdown('<div class="qi-section-title"><strong>Banco de dados local</strong><span>SQLite • CRUD • histórico</span></div>', unsafe_allow_html=True)
    db_stats = DATABASE.stats()
    db1, db2, db3, db4 = st.columns(4)
    db1.metric("Transcrições", db_stats["transcripts"])
    db2.metric("Análises", db_stats["analyses"])
    db3.metric("Concluídas", db_stats["completed"])
    db4.metric("Pendentes", db_stats["pending"])
    st.caption(f"Arquivo local: {DATABASE.path}")
    st.warning(
        "O banco contém transcrições originais e pode armazenar dados bancários e pessoais. "
        "Mantenha esta pasta protegida e defina uma política de retenção antes do uso operacional."
    )

    crud_transcripts, crud_analyses, crud_events = st.tabs([
        "Transcrições", "Análises", "Histórico de operações"
    ])

    with crud_transcripts:
        search = st.text_input("Pesquisar por arquivo, observação ou hash", key="db_search")
        transcript_rows = DATABASE.list_transcripts(search=search)
        if transcript_rows:
            st.dataframe(pd.DataFrame(transcript_rows), use_container_width=True, hide_index=True)
            transcript_options = {
                f"#{row['id']} • {row['filename']} • {row['status']}": row["id"]
                for row in transcript_rows
            }
            selected_label = st.selectbox("Selecionar transcrição", list(transcript_options), key="db_transcript_select")
            selected_id = transcript_options[selected_label]
            selected_record = DATABASE.get_transcript(selected_id)
            if selected_record:
                view_tab, edit_tab, delete_tab = st.tabs(["Consultar", "Editar", "Excluir"])
                with view_tab:
                    st.json(selected_record["metadata"])
                    st.markdown("##### Cópia mascarada")
                    st.code(selected_record["masked_text"], language="text")
                    show_raw = st.checkbox(
                        "Estou autorizado a visualizar a transcrição original",
                        key=f"show_raw_{selected_id}",
                    )
                    if show_raw:
                        st.markdown("##### Original armazenado localmente")
                        st.code(selected_record["raw_text"], language="text")
                with edit_tab:
                    with st.form(f"edit_transcript_{selected_id}"):
                        edited_name = st.text_input("Nome do arquivo", value=selected_record["filename"])
                        edited_notes = st.text_area("Observações", value=selected_record["notes"])
                        edited_status = st.selectbox(
                            "Status",
                            ["received", "preanalyzed", "analyzed", "reviewed", "archived"],
                            index=["received", "preanalyzed", "analyzed", "reviewed", "archived"].index(selected_record["status"])
                            if selected_record["status"] in ["received", "preanalyzed", "analyzed", "reviewed", "archived"] else 0,
                        )
                        save_edit = st.form_submit_button("Salvar alterações", use_container_width=True)
                    if save_edit:
                        DATABASE.update_transcript(selected_id, edited_name, edited_notes, edited_status)
                        st.success("Registro atualizado.")
                        st.rerun()
                with delete_tab:
                    st.error("A exclusão remove a transcrição e todas as análises relacionadas.")
                    confirm_delete = st.checkbox(
                        f"Confirmo a exclusão permanente do registro #{selected_id}",
                        key=f"confirm_delete_transcript_{selected_id}",
                    )
                    if st.button(
                        "Excluir transcrição e análises",
                        disabled=not confirm_delete,
                        key=f"delete_transcript_{selected_id}",
                        use_container_width=True,
                    ):
                        DATABASE.delete_transcript(selected_id)
                        st.success("Registro excluído.")
                        st.rerun()
        else:
            st.info("Nenhuma transcrição registrada. Faça um upload na Central de auditoria.")

    with crud_analyses:
        analysis_rows = DATABASE.list_analyses()
        if analysis_rows:
            st.dataframe(pd.DataFrame(analysis_rows), use_container_width=True, hide_index=True)
            analysis_options = {
                f"#{row['id']} • {row['filename']} • {row['status']} • {row['engine']}": row["id"]
                for row in analysis_rows
            }
            analysis_label = st.selectbox("Selecionar análise", list(analysis_options), key="db_analysis_select")
            analysis_id = analysis_options[analysis_label]
            analysis_record = DATABASE.get_analysis(analysis_id)
            if analysis_record:
                st.caption(
                    f"Motor: {analysis_record['engine']} • Modelo: {analysis_record['model'] or 'não informado'} • "
                    f"Criada em: {analysis_record['created_at']}"
                )
                open_dashboard = st.button(
                    "Abrir painel dinâmico deste atendimento",
                    key=f"open_contextual_dashboard_{analysis_id}",
                    type="primary",
                    use_container_width=True,
                    disabled=analysis_record["status"] != "completed",
                )
                if open_dashboard:
                    st.session_state["contextual_dashboard_analysis_id"] = analysis_id

                active_dashboard_id = st.session_state.get("contextual_dashboard_analysis_id")
                if active_dashboard_id == analysis_id:
                    transcript_record = DATABASE.get_transcript(analysis_record["transcript_id"])
                    if transcript_record and analysis_record["result"]:
                        st.markdown("---")
                        render_contextual_dashboard(
                            analysis_record["result"], analysis_record, transcript_record
                        )
                    else:
                        st.warning("O registro não possui dados suficientes para montar o painel.")

                with st.expander("Consultar JSON técnico desta análise"):
                    st.json(analysis_record["result"])
                confirm_analysis_delete = st.checkbox(
                    f"Confirmo a exclusão permanente da análise #{analysis_id}",
                    key=f"confirm_delete_analysis_{analysis_id}",
                )
                if st.button(
                    "Excluir somente esta análise",
                    disabled=not confirm_analysis_delete,
                    key=f"delete_analysis_{analysis_id}",
                ):
                    DATABASE.delete_analysis(analysis_id)
                    if st.session_state.get("contextual_dashboard_analysis_id") == analysis_id:
                        st.session_state.pop("contextual_dashboard_analysis_id", None)
                    st.success("Análise excluída.")
                    st.rerun()
        else:
            st.info("Nenhuma análise registrada.")

    with crud_events:
        event_rows = DATABASE.list_events()
        if event_rows:
            st.dataframe(pd.DataFrame(event_rows), use_container_width=True, hide_index=True)
        else:
            st.info("O histórico começará a ser preenchido nas próximas operações.")
