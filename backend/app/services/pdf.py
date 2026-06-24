"""PDF export of the dossier (SECO-style deliverable).

Minimal first version built with reportlab. Renders the building profile, the
applicable obligations with their citations, and the LLM write-up when present.
"""

import io

from ..logger import get_logger
from ..schemas.dossier import Dossier

log = get_logger()


def render_dossier_pdf(dossier: Dossier) -> bytes:
    """Render a Dossier to PDF bytes. Raises RuntimeError if reportlab is missing."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            ListFlowable,
            ListItem,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
        )
    except ImportError as e:
        raise RuntimeError("reportlab is required for PDF export") from e

    styles = getSampleStyleSheet()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="BâtiScan LU — pré-évaluation")
    flow = []

    flow.append(Paragraph("BâtiScan LU — pré-évaluation", styles["Title"]))
    flow.append(Paragraph(dossier.adresse, styles["Heading2"]))
    flow.append(Spacer(1, 6 * mm))

    if dossier.bati3d:
        m = dossier.bati3d
        flow.append(Paragraph("Profil du bâtiment", styles["Heading3"]))
        for label, value, unit in [
            ("Emprise au sol", m.footprint_area_m2, "m²"),
            ("Hauteur", m.height_m, "m"),
            ("Volume", m.volume_m3, "m³"),
            ("Surface de toiture", m.roof_area_m2, "m²"),
            ("Étages estimés", m.estimated_storeys, ""),
        ]:
            if value is not None:
                flow.append(Paragraph(f"{label} : {value} {unit}".strip(), styles["Normal"]))
        flow.append(Spacer(1, 6 * mm))

    flow.append(
        Paragraph(f"Obligations applicables ({len(dossier.obligations)})", styles["Heading3"])
    )
    items = []
    for o in dossier.obligations:
        ref = o.reference
        cite = " / ".join(x for x in [ref.texte, ref.article] if x)
        items.append(
            ListItem(
                Paragraph(f"<b>{o.titre}</b><br/>{o.obligation}<br/><i>{cite}</i>", styles["Normal"])
            )
        )
    if items:
        flow.append(ListFlowable(items, bulletType="bullet"))
    flow.append(Spacer(1, 6 * mm))

    if dossier.redaction:
        flow.append(Paragraph("Synthèse", styles["Heading3"]))
        for para in dossier.redaction.split("\n\n"):
            if para.strip():
                flow.append(Paragraph(para.strip().replace("\n", "<br/>"), styles["Normal"]))

    doc.build(flow)
    log.info("PDF rendered for %s (%d obligations)", dossier.adresse, len(dossier.obligations))
    return buf.getvalue()
