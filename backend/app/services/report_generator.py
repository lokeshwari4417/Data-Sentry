"""
PDF Privacy Report Generator
Generates a downloadable audit report summarizing document privacy risk,
detected categories, severity distribution, verification outcomes, and security advice.
"""
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from app.core.config import settings

class PrivacyReportGenerator:
    @staticmethod
    def generate_pdf_report(
        output_path: str,
        document_name: str,
        risk_score: float,
        risk_level: str,
        total_entities: int,
        category_breakdown: dict,
        verification_passed: bool,
        redacted_count: int,
        details: dict = None
    ) -> str:
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=22,
            leading=26,
            textColor=colors.HexColor('#0B1220')
        )
        h2_style = ParagraphStyle(
            'H2',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            leading=18,
            textColor=colors.HexColor('#2563EB')
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#334155')
        )

        elements = []

        # Header Banner
        elements.append(Paragraph("DataSentry Privacy Protection & Audit Report", title_style))
        elements.append(Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')} | Document: <b>{document_name}</b>", body_style))
        elements.append(Spacer(1, 15))
        elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563EB"), spaceAfter=15))

        # Risk Summary Card Table
        level_color = "#14B8A6" if risk_level == "LOW" else ("#F59E0B" if risk_level == "MEDIUM" else "#EF4444")
        summary_data = [
            [
                Paragraph("<b>Overall Privacy Risk Score</b>", body_style),
                Paragraph(f"<font color='{level_color}' size='16'><b>{risk_score}/100 ({risk_level})</b></font>", body_style)
            ],
            [
                Paragraph("<b>Total Sensitive Findings</b>", body_style),
                Paragraph(f"<b>{total_entities}</b> entities identified", body_style)
            ],
            [
                Paragraph("<b>Permanently Redacted Items</b>", body_style),
                Paragraph(f"<b>{redacted_count}</b> items permanently eliminated", body_style)
            ],
            [
                Paragraph("<b>Forensic Verification Status</b>", body_style),
                Paragraph(
                    "<font color='#10B981'><b>PASSED - Zero Remaining Leaks</b></font>" if verification_passed else "<font color='#EF4444'><b>FAILED - Action Required</b></font>",
                    body_style
                )
            ]
        ]
        
        summary_table = Table(summary_data, colWidths=[200, 330])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 20))

        # Category Breakdown
        elements.append(Paragraph("Category Exposure Breakdown", h2_style))
        cat_rows = [["Sensitive Category", "Detections"]]
        for cat, cnt in category_breakdown.items():
            cat_rows.append([cat, str(cnt)])
        if len(cat_rows) == 1:
            cat_rows.append(["No sensitive categories detected", "0"])

        cat_table = Table(cat_rows, colWidths=[300, 230])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
            ('PADDING', (0, 0), (-1, -1), 6)
        ]))
        elements.append(cat_table)
        elements.append(Spacer(1, 20))

        # Verification & Security Notes
        elements.append(Paragraph("Irreversible Redaction & Forensic Verification Details", h2_style))
        elements.append(Paragraph(
            "DataSentry permanently eliminates confidential information by replacing underlying stream glyphs, "
            "scrubbing Word document XML nodes, and removing metadata. Ordinary text extraction will not recover the redacted values.",
            body_style
        ))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(
            "<i>Note: While DataSentry performs multi-layer structural verification, users should adhere to organizational data-handling policies prior to public distribution.</i>",
            body_style
        ))

        # Build document
        doc.build(elements)
        return output_path
