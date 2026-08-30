"""Motor semântico opcional com OpenAI Responses API e Structured Outputs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

RESULT_VALUES = ["Sim", "Não", "Parcial", "Não Aplicável"]
RISK_VALUES = ["Alto", "Médio", "Baixo", "Não Aplicável"]


def semantic_schema() -> dict[str, Any]:
    evidence_fields = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "code": {"type": "string"},
            "result": {"type": "string", "enum": RESULT_VALUES},
            "justification": {"type": "string", "minLength": 10},
            "evidence": {"type": "string", "minLength": 5},
        },
        "required": ["code", "result", "justification", "evidence"],
    }
    risk_fields = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "name": {"type": "string"},
            "level": {"type": "string", "enum": RISK_VALUES},
            "evidence": {"type": "string"},
            "consequence": {"type": "string"},
        },
        "required": ["name", "level", "evidence", "consequence"],
    }
    specialist_fields = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "verdict": {"type": "string"},
            "findings": {"type": "array", "items": {"type": "string"}},
            "evidence": {"type": "array", "items": {"type": "string"}},
            "recommended_action": {"type": "string"},
        },
        "required": ["verdict", "findings", "evidence", "recommended_action"],
    }
    timeline_fields = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "order": {"type": "integer", "minimum": 1},
            "actor": {"type": "string", "enum": ["Cliente", "Atendente", "Sistema", "Não identificado"]},
            "event": {"type": "string"},
            "effect": {"type": "string"},
            "evidence": {"type": "string"},
        },
        "required": ["order", "actor", "event", "effect", "evidence"],
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "executive_classification": {"type": "string"},
            "executive_summary": {"type": "string"},
            "positive_points": {"type": "string"},
            "improvement_points": {"type": "string"},
            "coaching": {"type": "string"},
            "criteria": {"type": "array", "items": evidence_fields},
            "inadherences": {"type": "array", "items": evidence_fields},
            "extra_point": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "result": {"type": "string", "enum": ["Sim", "Não"]},
                    "evidence": {"type": "string"},
                },
                "required": ["result", "evidence"],
            },
            "experience": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "resolved": {"type": "string", "enum": ["Sim", "Não"]},
                    "effort": {"type": "string", "enum": ["Baixo", "Médio", "Alto"]},
                    "friction": {"type": "string", "enum": ["Sim", "Não", "Não Aplicável"]},
                    "client_mood": {"type": "string", "enum": ["Negativo", "Neutro", "Positivo"]},
                    "agent_mood": {"type": "string", "enum": ["Negativo", "Neutro", "Positivo"]},
                    "recontact_probability": {"type": "string", "enum": ["Alta", "Média", "Baixa"]},
                    "contact_reason": {"type": "string"},
                    "evidence": {"type": "string"},
                },
                "required": ["resolved", "effort", "friction", "client_mood", "agent_mood", "recontact_probability", "contact_reason", "evidence"],
            },
            "risks": {"type": "array", "items": risk_fields},
            "root_cause": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "apparent_reason": {"type": "string"},
                    "identified_cause": {"type": "string"},
                    "root_cause": {"type": "string"},
                    "journey_owner": {"type": "string"},
                    "responsibility": {"type": "string", "enum": ["Processo", "Pessoa", "Plataforma", "Política", "Não identificado", "Não aplicado"]},
                    "evidence": {"type": "string"},
                },
                "required": ["apparent_reason", "identified_cause", "root_cause", "journey_owner", "responsibility", "evidence"],
            },
            "insights": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "operational": {"type": "string"},
                    "cx": {"type": "string"},
                    "resolution": {"type": "string"},
                    "operator_opportunity": {"type": "string"},
                },
                "required": ["operational", "cx", "resolution", "operator_opportunity"],
            },
            "operational_failures": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "failure": {"type": "string"},
                        "occurrences": {"type": "integer", "minimum": 0},
                        "evidence": {"type": "string"},
                    },
                    "required": ["failure", "occurrences", "evidence"],
                },
            },
            "action_plan": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "priority": {"type": "string"},
                        "action": {"type": "string"},
                        "owner": {"type": "string"},
                        "deadline": {"type": "string"},
                        "impact": {"type": "string"},
                    },
                    "required": ["priority", "action", "owner", "deadline", "impact"],
                },
            },
            "specialists": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "quality_auditor": specialist_fields,
                    "cx_analyst": specialist_fields,
                    "root_cause_specialist": specialist_fields,
                    "risk_compliance_monitor": specialist_fields,
                    "training_coach": specialist_fields,
                },
                "required": [
                    "quality_auditor", "cx_analyst", "root_cause_specialist",
                    "risk_compliance_monitor", "training_coach"
                ],
            },
            "timeline": {"type": "array", "items": timeline_fields},
            "storyteller": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "title": {"type": "string"},
                    "chronological_narrative": {"type": "string"},
                    "management_takeaway": {"type": "string"},
                    "evidence_anchors": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["title", "chronological_narrative", "management_takeaway", "evidence_anchors"],
            },
            "conclusion": {"type": "string"},
        },
        "required": [
            "executive_classification", "executive_summary", "positive_points",
            "improvement_points", "coaching", "criteria", "inadherences",
            "extra_point", "experience", "risks", "root_cause", "insights",
            "operational_failures", "action_plan", "specialists", "timeline",
            "storyteller", "conclusion"
        ],
    }


def run_semantic_analysis(
    api_key: str,
    model: str,
    masked_transcript: str,
    criteria_catalog: list[tuple[str, str, float]],
    inadherence_catalog: list[tuple[str, str]],
    prompt_path: Path,
    deterministic_context: dict[str, Any] | None = None,
    skill_paths: list[Path] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    from openai import OpenAI

    prompt_rules = prompt_path.read_text(encoding="utf-8", errors="replace")
    skill_contracts = []
    for skill_path in skill_paths or []:
        skill_contracts.append(
            skill_path.read_text(encoding="utf-8", errors="replace")
        )
    skills_text = "\n\n---\n\n".join(skill_contracts)
    criteria_text = "\n".join(f"- {code}: {name} (peso {weight})" for code, name, weight in criteria_catalog)
    inadherence_text = "\n".join(f"- {code}: {name}" for code, name in inadherence_catalog)
    instructions = f"""
Você é um motor de auditoria de atendimentos bancários. Analise exclusivamente a transcrição mascarada.
Nunca invente fatos, intenções, políticas ou ações. Toda classificação deve citar uma evidência textual.
Quando não houver evidência suficiente, use Não Aplicável somente se a regra permitir; caso contrário,
use a classificação mais conservadora sustentada pelo diálogo e explique a insuficiência.
Retorne exatamente um item para cada critério e inaderência, mantendo os códigos.
Não exponha dados pessoais. Não use pesquisa externa.

DECISÃO OBRIGATÓRIA:
- Regex e NLP são sensores; você é a camada adjudicadora final.
- Classifique todos os itens. Nunca devolva "pendente", "não revisado", "revisão necessária",
  "não encontrei evidência" ou equivalentes.
- Em `evidence`, use um trecho literal ou uma síntese contextual específica do diálogo.
- Se o resultado for Não, explique qual comportamento esperado não ocorreu e ancore a conclusão
  no momento relevante do atendimento.
- Use Não Aplicável apenas quando o próprio contexto demonstrar que o critério não foi acionado;
  explique concretamente esse contexto.
- Não converta ausência de fato em fato positivo e não invente falas.

Trabalhe como um conselho de cinco perspectivas: Auditor de Qualidade, Analista de CX,
Especialista em Causa Raiz, Monitor de Risco & Compliance e Coach de Treinamento.
Essas perspectivas são consultivas: nunca podem alterar códigos, pesos, fórmulas ou classificações
definidas no Prompt 1. O Coach não deve atribuir ao operador uma falha sistêmica.
O Storyteller deve narrar cronologicamente apenas fatos já sustentados pela transcrição e pelo
resultado validado, anexando âncoras textuais. O exemplo recebido como referência não é evidência
e jamais deve ser reproduzido como se pertencesse ao atendimento analisado.

CRITÉRIOS OBRIGATÓRIOS:
{criteria_text}

INADERÊNCIAS OBRIGATÓRIAS:
{inadherence_text}

REGRAS COMPLETAS DO PROMPT 1:
{prompt_rules}

CONTRATOS DAS SKILLS ESPECIALIZADAS:
{skills_text}
"""
    context_text = json.dumps(
        deterministic_context or {}, ensure_ascii=False, indent=2, default=str
    )
    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=(
            f"SINAIS DETERMINÍSTICOS DE REGEX E NLP:\n{context_text}\n\n"
            f"TRANSCRIÇÃO MASCARADA:\n\n{masked_transcript}"
        ),
        reasoning={"effort": "medium"},
        text={
            "format": {
                "type": "json_schema",
                "name": "banking_service_audit",
                "strict": True,
                "schema": semantic_schema(),
            }
        },
        store=False,
    )
    result = json.loads(response.output_text)
    usage = {
        "response_id": response.id,
        "model": response.model,
        "status": response.status,
        "input_tokens": getattr(response.usage, "input_tokens", None),
        "output_tokens": getattr(response.usage, "output_tokens", None),
        "total_tokens": getattr(response.usage, "total_tokens", None),
    }
    return result, usage
