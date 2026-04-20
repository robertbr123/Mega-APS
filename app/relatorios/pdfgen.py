"""Gera PDFs imprimíveis para busca ativa."""
from __future__ import annotations

import io
from datetime import date, datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
)

from app.config import settings
from app.licenca import estado_atual


def _rodape_licenciado(canvas, doc):
    """Watermark de rodapé em TODAS as páginas. Identifica para quem o sistema foi
    licenciado — se o PDF vazar, a origem fica rastreável."""
    est = estado_atual()
    cliente = est.cliente or "—"
    ibge = est.ibge or settings.municipio_ibge
    trial_tag = " · TRIAL" if est.trial else ""
    texto = f"Licenciado para: {cliente} — IBGE {ibge}{trial_tag} · Mega APS · Pág. {doc.page}"
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColorRGB(0.45, 0.45, 0.5)
    canvas.drawCentredString(A4[0] / 2, 8 * mm, texto)
    canvas.restoreState()


def _fmt_cpf(c):
    if not c: return ""
    n = "".join(x for x in c if x.isdigit())
    return f"{n[:3]}.{n[3:6]}.{n[6:9]}-{n[9:]}" if len(n) == 11 else c


def _fmt_cns(c):
    if not c: return ""
    n = "".join(x for x in c if x.isdigit())
    return f"{n[:3]} {n[3:7]} {n[7:11]} {n[11:]}" if len(n) == 15 else c


def _idade(dn):
    if not dn: return ""
    if isinstance(dn, str):
        try: dn = datetime.fromisoformat(dn).date()
        except Exception: return ""
    hoje = date.today()
    i = hoje.year - dn.year
    if (hoje.month, hoje.day) < (dn.month, dn.day): i -= 1
    return f"{i}a"


def gerar_pdf_busca_ativa(
    titulo: str,
    subtitulo: str,
    linhas: list[dict],
    equipe: str | None = None,
    ubs: str | None = None,
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=15 * mm, rightMargin=15 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=14, spaceAfter=2, textColor=colors.HexColor("#184bb2"))
    h2 = ParagraphStyle("H2", parent=styles["Heading3"], fontSize=10, spaceAfter=6, textColor=colors.HexColor("#475569"))
    p_info = ParagraphStyle("info", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#475569"))
    p_foot = ParagraphStyle("foot", parent=styles["Normal"], fontSize=7, textColor=colors.grey)

    elements = []

    # Cabeçalho
    elements.append(Paragraph(f"<b>Mega APS</b> — {titulo}", h1))
    elements.append(Paragraph(subtitulo, h2))
    hdr = f"Município: <b>{settings.municipio_nome}</b> (IBGE {settings.municipio_ibge})"
    if ubs: hdr += f" · UBS: <b>{ubs}</b>"
    if equipe: hdr += f" · Equipe: <b>{equipe}</b>"
    hdr += f" · Emitido em: {date.today().strftime('%d/%m/%Y')}"
    hdr += f" · <b>{len(linhas)} pacientes</b>"
    elements.append(Paragraph(hdr, p_info))
    elements.append(Spacer(1, 6))

    if not linhas:
        elements.append(Paragraph("Sem pacientes no critério atual.", styles["Normal"]))
    else:
        data = [["#", "Paciente", "Idade", "CNS/CPF", "Contato", "Equipe / UBS", "O que falta / Visita"]]
        for i, l in enumerate(linhas, 1):
            pend = l.get("pendencias") or l.get("pendencia") or ""
            if isinstance(pend, list):
                pend = " · ".join(pend)
            ident = _fmt_cns(l.get("nu_cns")) or _fmt_cpf(l.get("nu_cpf")) or ""
            equipe_ubs = f"{l.get('no_equipe') or '—'}\n{l.get('no_unidade_saude') or '—'}"
            data.append([
                str(i),
                Paragraph(f"<b>{l.get('no_cidadao') or '—'}</b>", styles["Normal"]),
                _idade(l.get("dt_nascimento")),
                ident,
                l.get("telefone") or "",
                Paragraph(equipe_ubs, p_info),
                Paragraph(str(pend), p_info),
            ])
        tbl = Table(data, colWidths=[10*mm, 45*mm, 12*mm, 30*mm, 22*mm, 35*mm, 36*mm], repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1d73f0")),
            ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
            ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",   (0, 0), (-1, -1), 8),
            ("LEADING",    (0, 0), (-1, -1), 9),
            ("VALIGN",     (0, 0), (-1, -1), "TOP"),
            ("GRID",       (0, 0), (-1, -1), 0.3, colors.HexColor("#cbd5e1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("TOPPADDING",    (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        elements.append(tbl)

    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "<b>Legenda:</b> Esta lista deve ser usada pelos(as) ACS em visita domiciliar / busca ativa. "
        "Registre no e-SUS (FAI/FAD/visita) a realização da ação.", p_foot,
    ))

    doc.build(elements, onFirstPage=_rodape_licenciado, onLaterPages=_rodape_licenciado)
    buffer.seek(0)
    return buffer.read()
