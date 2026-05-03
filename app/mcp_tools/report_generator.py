from typing import Dict, Any, List
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class ReportGeneratorTool:
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskHigh',
            parent=self.styles['Normal'],
            textColor=colors.red,
            fontSize=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskMedium',
            parent=self.styles['Normal'],
            textColor=colors.orange,
            fontSize=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskLow',
            parent=self.styles['Normal'],
            textColor=colors.green,
            fontSize=12,
            fontName='Helvetica-Bold'
        ))
    
    def generate_review_report(self,
                              contract_name: str,
                              contract_type: str,
                              detected_clauses: Dict[str, Any],
                              risk_results: List[Dict[str, Any]],
                              recommendations: List[Dict[str, Any]],
                              overall_risk: str) -> Dict[str, Any]:
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"contract_review_{timestamp}.pdf"
        filepath = self.output_dir / filename
        
        try:
            doc = SimpleDocTemplate(
                str(filepath),
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            story = []
            
            story.append(Paragraph("Contract Risk Review Report", self.styles['CustomTitle']))
            story.append(Spacer(1, 0.2 * inch))
            
            story.append(Paragraph(f"<b>Contract Name:</b> {contract_name}", self.styles['Normal']))
            story.append(Paragraph(f"<b>Contract Type:</b> {contract_type}", self.styles['Normal']))
            story.append(Paragraph(f"<b>Review Date:</b> {datetime.now().strftime('%B %d, %Y')}", self.styles['Normal']))
            story.append(Paragraph(f"<b>Overall Risk Level:</b> {overall_risk.upper()}", 
                                 self.styles[f'Risk{overall_risk.capitalize()}']))
            story.append(Spacer(1, 0.3 * inch))
            
            story.append(Paragraph("Executive Summary", self.styles['Heading1']))
            summary_text = self._generate_executive_summary(detected_clauses, risk_results, overall_risk)
            story.append(Paragraph(summary_text, self.styles['Normal']))
            story.append(Spacer(1, 0.2 * inch))
            
            story.append(Paragraph("Detected Clauses", self.styles['Heading1']))
            clauses_table = self._create_clauses_table(detected_clauses)
            if clauses_table:
                story.append(clauses_table)
            story.append(Spacer(1, 0.2 * inch))
            
            story.append(PageBreak())
            
            story.append(Paragraph("Risk Analysis", self.styles['Heading1']))
            for idx, risk in enumerate(risk_results, 1):
                story.extend(self._format_risk_section(risk, idx))
            story.append(Spacer(1, 0.2 * inch))
            
            story.append(PageBreak())
            
            story.append(Paragraph("Recommendations", self.styles['Heading1']))
            for idx, rec in enumerate(recommendations, 1):
                story.extend(self._format_recommendation_section(rec, idx))
            
            story.append(Spacer(1, 0.3 * inch))
            story.append(Paragraph("Action Items", self.styles['Heading1']))
            action_items = self._generate_action_items(risk_results, recommendations)
            story.append(Paragraph(action_items, self.styles['Normal']))
            
            doc.build(story)
            
            logger.info(f"Generated report: {filepath}")
            
            return {
                'success': True,
                'filename': filename,
                'filepath': str(filepath),
                'size_bytes': filepath.stat().st_size
            }
            
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_executive_summary(self,
                                   detected_clauses: Dict[str, Any],
                                   risk_results: List[Dict[str, Any]],
                                   overall_risk: str) -> str:
        
        num_clauses = len(detected_clauses.get('clauses', []))
        num_risks = len(risk_results)
        
        high_risks = sum(1 for r in risk_results if r.get('risk_level') in ['high', 'critical'])
        
        summary = f"""
        This automated contract review analyzed {num_clauses} clauses and identified {num_risks} 
        potential risk areas. The overall risk assessment is <b>{overall_risk.upper()}</b>.
        """
        
        if high_risks > 0:
            summary += f"""
            <br/><br/>
            <b>CRITICAL FINDING:</b> {high_risks} high-priority risk(s) require immediate attention 
            before contract execution.
            """
        
        return summary
    
    def _create_clauses_table(self, detected_clauses: Dict[str, Any]) -> Table:
        
        clauses = detected_clauses.get('clauses', [])
        
        if not clauses:
            return None
        
        data = [['Clause Type', 'Summary']]
        
        for clause in clauses[:10]:
            data.append([
                clause.get('type', 'Unknown'),
                clause.get('summary', 'No summary')[:100] + '...'
            ])
        
        table = Table(data, colWidths=[2 * inch, 4 * inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        return table
    
    def _format_risk_section(self, risk: Dict[str, Any], index: int) -> List:
        
        elements = []
        
        risk_level = risk.get('risk_level', 'unknown')
        style_name = f'Risk{risk_level.capitalize()}' if risk_level in ['high', 'medium', 'low'] else 'Normal'
        
        elements.append(Paragraph(
            f"<b>Risk #{index}: {risk_level.upper()}</b>",
            self.styles.get(style_name, self.styles['Normal'])
        ))
        
        elements.append(Paragraph(
            f"<b>Assessment:</b> {risk.get('overall_assessment', 'No assessment available')}",
            self.styles['Normal']
        ))
        
        risk_factors = risk.get('risk_factors', [])
        if risk_factors:
            elements.append(Paragraph("<b>Risk Factors:</b>", self.styles['Normal']))
            for factor in risk_factors[:3]:
                elements.append(Paragraph(
                    f"• {factor.get('factor', 'Unknown')}: {factor.get('explanation', '')}",
                    self.styles['Normal']
                ))
        
        elements.append(Spacer(1, 0.15 * inch))
        
        return elements
    
    def _format_recommendation_section(self, rec: Dict[str, Any], index: int) -> List:
        
        elements = []
        
        elements.append(Paragraph(
            f"<b>Recommendation #{index}</b>",
            self.styles['Heading2']
        ))
        
        elements.append(Paragraph(
            f"<b>Issue:</b> {rec.get('issue', 'Not specified')}",
            self.styles['Normal']
        ))
        
        elements.append(Paragraph(
            f"<b>Suggested Change:</b> {rec.get('suggested_change', 'Not specified')}",
            self.styles['Normal']
        ))
        
        elements.append(Paragraph(
            f"<b>Priority:</b> {rec.get('priority', 'medium').upper()}",
            self.styles['Normal']
        ))
        
        elements.append(Spacer(1, 0.15 * inch))
        
        return elements
    
    def _generate_action_items(self,
                              risk_results: List[Dict[str, Any]],
                              recommendations: List[Dict[str, Any]]) -> str:
        
        high_priority = [r for r in recommendations if r.get('priority') == 'high']
        
        action_text = "<b>Immediate Actions Required:</b><br/>"
        
        if high_priority:
            for idx, item in enumerate(high_priority[:5], 1):
                action_text += f"{idx}. {item.get('issue', 'Review required')}<br/>"
        else:
            action_text += "No immediate actions required. Review recommendations above.<br/>"
        
        return action_text
    
    def generate_json_report(self,
                            contract_name: str,
                            analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"contract_review_{timestamp}.json"
        filepath = self.output_dir / filename
        
        try:
            report_data = {
                'contract_name': contract_name,
                'review_date': datetime.now().isoformat(),
                'analysis': analysis_results
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2)
            
            logger.info(f"Generated JSON report: {filepath}")
            
            return {
                'success': True,
                'filename': filename,
                'filepath': str(filepath)
            }
            
        except Exception as e:
            logger.error(f"Error generating JSON report: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
