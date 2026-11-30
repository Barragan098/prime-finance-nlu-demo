from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional, Dict, List
import re

try:
    from dateutil import parser as dtparser
except Exception:  # pragma: no cover
    dtparser = None  # type: ignore


@dataclass
class Intent:
    name: str
    amount: Optional[str] = None
    desc: Optional[str] = None
    # recorrência
    periodo: Optional[str] = None
    day: Optional[str] = None
    # evento
    title: Optional[str] = None
    when: Optional[str] = None
    # parcelado
    amount_total: Optional[str] = None
    installments: Optional[str] = None
    # intervalos (se usados em outros pontos)
    de: Optional[str] = None
    ate: Optional[str] = None
    # consulta saldo
    escopo: Optional[str] = None


# ---------- Normalização ----------
ALIASES: Dict[str, str] = {
    "merc": "mercado",
    "merc.": "mercado",
    "mercado": "mercado",
    "cart": "cartão",
    "cartao": "cartão",
    "pix": "pix",
    "boleto": "boleto",
}


def _norm_spaces(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def _apply_aliases(text: str) -> str:
    tokens = _norm_spaces(text).split(" ")
    out: List[str] = []
    for t in tokens:
        t_low = t.lower()
        out.append(ALIASES.get(t_low, t_low))
    return " ".join(out)


def _to_float_str(num: str) -> str:
    # 1.234,56 -> 1234.56 ; 99 -> 99
    return num.replace(".", "").replace(",", ".")


def _extract_time_today(hour_text: str) -> str:
    h_txt = hour_text.replace("h", ":").replace(".", ":")
    if len(h_txt) <= 2 and h_txt.isdigit():
        h_txt = f"{int(h_txt):02d}:00"
    if dtparser:
        t = dtparser.parse(h_txt).time()
    else:
        hh, mm = h_txt.split(":")
        t = (
            datetime.now()
            .replace(hour=int(hh), minute=int(mm), second=0, microsecond=0)
            .time()
        )
    d = date.today()
    return datetime.combine(d, t).isoformat()


def _norm_scope(text: str) -> str:
    """Normaliza o escopo de tempo para consulta de saldo."""
    text = text.lower()
    if "hoje" in text:
        return "dia"
    if "semana" in text:
        return "semana"
    if "ano" in text or "anual" in text:
        return "ano"
    if "geral" in text or "total" in text:
        return "tudo"
    # "mês", "mensal", "atual" ou default
    return "mes"


# ---------- Padrões ----------
# 1) Parcelado: "gastei 300 em 3x mercado"
PAT_INSTALLMENTS = re.compile(
    r"\b(?:gastei|paguei|comprei)\s+(?P<amount>\d+(?:[.,]\d{2})?)\s+em\s+(?P<n>\d+)x\s+(?P<desc>[a-zA-ZÀ-ÿ\s]+)",
    re.IGNORECASE | re.UNICODE,
)

# 2) Recorrente explícito: "pagamento recorrente de 150 todo dia 10"
PAT_RECURR_EXPL = re.compile(
    r"\bpagamento\s+recorrente(?:\s+de)?\s+(?P<amount>\d+(?:[.,]\d{2})?).*?\btodo\s+dia\s+(?P<day>\d{1,2})\b",
    re.IGNORECASE | re.UNICODE,
)

# 3) Recorrente "todo mês ...": inclui
#    "todo mês dia 5 pagar academia 99" e "todo mês aluguel 1200 no dia 1"
PAT_RECURR_MES = re.compile(
    r"\btodo(?:s)?\s+m[eê]s(?:es)?\b\s*(?:dia\s+(?P<day>\d{1,2}))?.*?(?:(?:pagar|pagamento\s+de)\s+)?(?P<desc>[a-zA-ZÀ-ÿ\s]+?)\s+(?P<amount>\d+(?:[.,]\d{2})?)\b",
    re.IGNORECASE | re.UNICODE,
)


# 4) Income: "entrou 1000 pix" | "recebi 500"
PAT_INCOME = re.compile(
    r"\b(?:entrou|recebi|caiu|entrada)\b.*?(?P<amount>\d+(?:[.,]\d{2})?)\s*(?P<desc>[a-zA-ZÀ-ÿ\s]+)?",
    re.IGNORECASE | re.UNICODE,
)

# 5) Expense: "gastei 80 merc" (amount first)
PAT_EXPENSE = re.compile(
    r"\b(?:gastei|paguei|comprei)\b\s+(?P<amount>\d+(?:[.,]\d{2})?)\s*(?P<desc>[a-zA-ZÀ-ÿ\s]+)?",
    re.IGNORECASE | re.UNICODE,
)

# 5.1) Expense: "comprei mercado 80" (amount last)
PAT_EXPENSE_AMT_LAST = re.compile(
    r"\b(?:gastei|paguei|comprei)\b\s+(?P<desc>[a-zA-ZÀ-ÿ\s]+?)\s+(?P<amount>\d+(?:[.,]\d{2})?)\b",
    re.IGNORECASE | re.UNICODE,
)


# 6) Consulta de Saldo: "qual meu saldo do mês"
PAT_BALANCE = re.compile(
    r"\b(?:qual\s+meu|meu)?\s*saldo\b(?P<escopo>.*)?",
    re.IGNORECASE | re.UNICODE,
)

# 7) Evento/agenda: "marcar na agenda reunião hoje às 22:38"
PAT_EVENT = re.compile(
    r"\b(?:marcar\s+na\s+agenda|agenda)\b.*?(?P<title>[a-zA-ZÀ-ÿ\s]+?)\s+hoje\s+(?:às|as)\s+(?P<hour>\d{1,2}(?::|\.|h)\d{2}|\d{1,2})",
    re.IGNORECASE | re.UNICODE,
)


def parse(text: str) -> Optional[Intent]:
    """
    Parser PT-BR. Prioridades:
      (1) add_installments
      (2) add_recurring_payment (explícito ou 'todo mês ...')
      (3) income
      (4) expense
      (5) add_event
    """
    if not text or not text.strip():
        return None

    s = _norm_spaces(text.lower())

    # 1) Parcelado (Nx)
    m = PAT_INSTALLMENTS.search(s)
    if m:
        amount = _to_float_str(m.group("amount"))
        installments = m.group("n")
        desc = _apply_aliases(m.group("desc"))
        return Intent(
            name="add_installments",
            amount_total=amount,
            installments=installments,
            desc=desc,
        )

    # 2) Recorrente explícito
    m = PAT_RECURR_EXPL.search(s)
    if m:
        amount = _to_float_str(m.group("amount"))
        day = m.group("day")
        return Intent(
            name="add_recurring_payment",
            amount=amount,
            day=day,
            periodo="mensal",
            desc=None,
        )

    # 3) Recorrente "todo mês ..."
    m = PAT_RECURR_MES.search(s)
    if m:
        rec_amount = _to_float_str(m.group("amount"))
        rec_day: Optional[str] = m.group("day") or None
        rec_desc = _apply_aliases(m.group("desc") or "")
        if not rec_day:
            md = re.search(r"\bno\s+dia\s+(\d{1,2})\b", s)
            if md:
                rec_day = md.group(1)
        return Intent(
            name="add_recurring_payment",
            amount=rec_amount,
            day=rec_day,
            periodo="mensal",
            desc=_norm_spaces(rec_desc) or None,
        )

    # 4) Income
    m = PAT_INCOME.search(s)
    if m:
        inc_amount = _to_float_str(m.group("amount"))
        inc_desc = _apply_aliases((m.group("desc") or "").strip()) or None
        return Intent(name="income", amount=inc_amount, desc=inc_desc)

    # 5) Expense (amount first)
    m = PAT_EXPENSE.search(s)
    if m:
        exp_amount = _to_float_str(m.group("amount"))
        exp_desc = _apply_aliases((m.group("desc") or "").strip()) or None
        return Intent(name="expense", amount=exp_amount, desc=exp_desc)

    # 5.1) Expense (amount last)
    m = PAT_EXPENSE_AMT_LAST.search(s)
    if m:
        exp_amount = _to_float_str(m.group("amount"))
        exp_desc = _apply_aliases((m.group("desc") or "").strip()) or None
        return Intent(name="expense", amount=exp_amount, desc=exp_desc)

    # 6) Evento agenda
    m = PAT_EVENT.search(s)
    if m:
        title = _norm_spaces(m.group("title"))
        hour = m.group("hour")
        when_iso = _extract_time_today(hour)
        return Intent(name="add_event", title=title, when=when_iso)

    # 7) Consulta de Saldo
    m = PAT_BALANCE.search(s)
    if m:
        escopo_raw = (m.group("escopo") or "").strip()
        escopo = _norm_scope(escopo_raw)
        return Intent(name="get_balance", escopo=escopo)

    return None
