"""
PDF Report Generator

Generates comprehensive competitive analysis reports in PDF format with:
- Cover page
- Participant table
- Interest analysis
- Activity statistics
- Activity details appendix
"""

import os
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from .font_config import FONT_NAME_REGULAR, FONT_NAME_BOLD
from .chart_generator import ChartGenerator


class PDFGenerator:
    """Generate PDF reports for competitive analysis"""

    def __init__(self, output_dir: str = "/home/speak/craw/data/reports"):
        """
        Initialize PDF Generator

        Args:
            output_dir: Directory to save PDF reports
        """
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        self.chart_generator = ChartGenerator()

        # Setup styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Setup custom paragraph styles with Chinese fonts"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='ChineseTitle',
            fontName=FONT_NAME_BOLD,
            fontSize=24,
            alignment=TA_CENTER,
            spaceAfter=30,
            textColor=colors.HexColor('#1f77b4'),
        ))

        # Heading 1
        self.styles.add(ParagraphStyle(
            name='ChineseHeading1',
            fontName=FONT_NAME_BOLD,
            fontSize=16,
            alignment=TA_LEFT,
            spaceAfter=12,
            spaceBefore=12,
            textColor=colors.HexColor('#2c3e50'),
        ))

        # Heading 2
        self.styles.add(ParagraphStyle(
            name='ChineseHeading2',
            fontName=FONT_NAME_BOLD,
            fontSize=14,
            alignment=TA_LEFT,
            spaceAfter=10,
            spaceBefore=10,
            textColor=colors.HexColor('#34495e'),
        ))

        # Normal text
        self.styles.add(ParagraphStyle(
            name='ChineseNormal',
            fontName=FONT_NAME_REGULAR,
            fontSize=11,
            alignment=TA_LEFT,
            spaceAfter=6,
        ))

        # Small text
        self.styles.add(ParagraphStyle(
            name='ChineseSmall',
            fontName=FONT_NAME_REGULAR,
            fontSize=9,
            alignment=TA_LEFT,
            textColor=colors.HexColor('#7f8c8d'),
        ))

        # Right aligned
        self.styles.add(ParagraphStyle(
            name='ChineseRight',
            fontName=FONT_NAME_REGULAR,
            fontSize=10,
            alignment=TA_RIGHT,
            textColor=colors.HexColor('#7f8c8d'),
        ))

    def generate_report(self, data: Dict[str, Any], output_path: str) -> str:
        """
        Generate complete PDF report

        Args:
            data: Report data containing:
                - customer_name: str
                - generated_at: datetime
                - start_date: datetime (optional)
                - end_date: datetime (optional)
                - participants: List[Dict]
                - interests: List[Dict]
                - competitor_stats: Dict
                - activities: List[Dict]
            output_path: Output PDF file path

        Returns:
            Path to generated PDF file
        """
        # Create PDF document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm,
        )

        # Build content
        story = []

        # 1. Cover page
        story.extend(self._create_cover_page(data))
        story.append(PageBreak())

        # 2. Executive Summary
        story.extend(self._create_summary_section(data))
        story.append(Spacer(1, 0.5*cm))

        # 3. Participant table
        story.extend(self._create_participant_section(data))
        story.append(Spacer(1, 0.5*cm))

        # 4. Interest analysis
        story.extend(self._create_interest_section(data))
        story.append(PageBreak())

        # 5. Competitor statistics
        story.extend(self._create_competitor_section(data))
        story.append(PageBreak())

        # 6. Activity timeline
        story.extend(self._create_timeline_section(data))
        story.append(PageBreak())

        # 7. Activity details appendix
        story.extend(self._create_activity_appendix(data))

        # Build PDF
        doc.build(story)

        return output_path

    def _create_cover_page(self, data: Dict[str, Any]) -> List:
        """Create cover page"""
        elements = []

        # Add vertical space
        elements.append(Spacer(1, 4*cm))

        # Main title
        title = Paragraph(
            "友商市场活动竞争分析报告",
            self.styles['ChineseTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 2*cm))

        # Customer name
        customer_para = Paragraph(
            f"<b>客户名称:</b> {data.get('customer_name', 'N/A')}",
            self.styles['ChineseHeading2']
        )
        elements.append(customer_para)
        elements.append(Spacer(1, 1*cm))

        # Date range
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        if start_date and end_date:
            date_range = f"分析时间段: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}"
        else:
            date_range = "分析时间段: 全部"

        date_para = Paragraph(date_range, self.styles['ChineseNormal'])
        elements.append(date_para)
        elements.append(Spacer(1, 0.5*cm))

        # Generation time
        gen_time = data.get('generated_at', datetime.now())
        gen_para = Paragraph(
            f"报告生成时间: {gen_time.strftime('%Y-%m-%d %H:%M:%S')}",
            self.styles['ChineseSmall']
        )
        elements.append(gen_para)

        return elements

    def _create_summary_section(self, data: Dict[str, Any]) -> List:
        """Create executive summary section"""
        elements = []

        # Section title
        elements.append(Paragraph("概要", self.styles['ChineseHeading1']))

        # Statistics
        num_participants = len(data.get('participants', []))
        num_interests = len(data.get('interests', []))
        num_activities = len(data.get('activities', []))
        num_competitors = len(data.get('competitor_stats', {}))

        summary_text = f"""
        本报告分析了 <b>{data.get('customer_name', 'N/A')}</b> 在指定时间段内参与的友商市场活动。
        <br/><br/>
        <b>关键发现:</b>
        <br/>• 发现参与人员: {num_participants} 人
        <br/>• 识别兴趣主题: {num_interests} 个
        <br/>• 相关活动数量: {num_activities} 个
        <br/>• 涉及友商数量: {num_competitors} 家
        """

        elements.append(Paragraph(summary_text, self.styles['ChineseNormal']))

        return elements

    def _create_participant_section(self, data: Dict[str, Any]) -> List:
        """Create participant information section"""
        elements = []

        elements.append(Paragraph("参与人员信息", self.styles['ChineseHeading1']))

        participants = data.get('participants', [])

        if not participants:
            elements.append(Paragraph("暂无参与人员数据", self.styles['ChineseNormal']))
            return elements

        # Create table
        table_data = [['姓名', '职位', '参与活动']]

        for p in participants:
            table_data.append([
                p.get('name', 'N/A'),
                p.get('title', 'N/A'),
                p.get('activity', 'N/A'),
            ])

        table = Table(table_data, colWidths=[4*cm, 5*cm, 8*cm])
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), FONT_NAME_BOLD),
            ('FONTNAME', (0, 1), (-1, -1), FONT_NAME_REGULAR),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))

        elements.append(table)

        return elements

    def _create_interest_section(self, data: Dict[str, Any]) -> List:
        """Create interest analysis section with chart"""
        elements = []

        elements.append(Paragraph("兴趣主题分析", self.styles['ChineseHeading1']))

        interests = data.get('interests', [])

        if not interests:
            elements.append(Paragraph("暂无兴趣分析数据", self.styles['ChineseNormal']))
            return elements

        # Generate chart
        chart_path = os.path.join(self.chart_generator.chart_dir, 'interest_chart.png')
        self.chart_generator.generate_interest_chart(interests, chart_path)

        # Add chart image
        if os.path.exists(chart_path):
            img = Image(chart_path, width=15*cm, height=9*cm)
            elements.append(img)
            elements.append(Spacer(1, 0.5*cm))

        # Add interest table
        elements.append(Paragraph("详细数据:", self.styles['ChineseHeading2']))

        table_data = [['排名', '兴趣主题', '权重分数']]
        for i, interest in enumerate(sorted(interests, key=lambda x: x.get('weight', 0), reverse=True)[:10], 1):
            table_data.append([
                str(i),
                interest.get('topic', 'N/A'),
                f"{interest.get('weight', 0):.1f}",
            ])

        table = Table(table_data, colWidths=[2*cm, 10*cm, 3*cm])
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), FONT_NAME_BOLD),
            ('FONTNAME', (0, 1), (-1, -1), FONT_NAME_REGULAR),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))

        elements.append(table)

        return elements

    def _create_competitor_section(self, data: Dict[str, Any]) -> List:
        """Create competitor statistics section with chart"""
        elements = []

        elements.append(Paragraph("友商活动统计", self.styles['ChineseHeading1']))

        competitor_stats = data.get('competitor_stats', {})

        if not competitor_stats:
            elements.append(Paragraph("暂无友商统计数据", self.styles['ChineseNormal']))
            return elements

        # Generate chart
        chart_path = os.path.join(self.chart_generator.chart_dir, 'competitor_chart.png')
        self.chart_generator.generate_competitor_chart(competitor_stats, chart_path)

        # Add chart image
        if os.path.exists(chart_path):
            img = Image(chart_path, width=15*cm, height=9*cm)
            elements.append(img)
            elements.append(Spacer(1, 0.5*cm))

        # Add statistics table
        elements.append(Paragraph("详细统计:", self.styles['ChineseHeading2']))

        table_data = [['友商名称', '活动数量', '主要活动']]

        for competitor, stats in sorted(
            competitor_stats.items(),
            key=lambda x: x[1].get('count', 0),
            reverse=True
        ):
            activities_list = stats.get('activities', [])
            main_activities = ', '.join(activities_list[:3]) if activities_list else '暂无'

            table_data.append([
                competitor,
                str(stats.get('count', 0)),
                main_activities,
            ])

        table = Table(table_data, colWidths=[4*cm, 3*cm, 10*cm])
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), FONT_NAME_BOLD),
            ('FONTNAME', (0, 1), (-1, -1), FONT_NAME_REGULAR),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))

        elements.append(table)

        return elements

    def _create_timeline_section(self, data: Dict[str, Any]) -> List:
        """Create activity timeline section"""
        elements = []

        elements.append(Paragraph("活动时间分布", self.styles['ChineseHeading1']))

        activities = data.get('activities', [])

        if not activities:
            elements.append(Paragraph("暂无活动时间数据", self.styles['ChineseNormal']))
            return elements

        # Generate timeline chart
        chart_path = os.path.join(self.chart_generator.chart_dir, 'timeline_chart.png')
        self.chart_generator.generate_timeline_chart(activities, chart_path)

        # Add chart image
        if os.path.exists(chart_path):
            img = Image(chart_path, width=16*cm, height=9*cm)
            elements.append(img)

        return elements

    def _create_activity_appendix(self, data: Dict[str, Any]) -> List:
        """Create activity details appendix"""
        elements = []

        elements.append(Paragraph("附录: 活动详情", self.styles['ChineseHeading1']))

        activities = data.get('activities', [])

        if not activities:
            elements.append(Paragraph("暂无活动详情数据", self.styles['ChineseNormal']))
            return elements

        # Sort activities by date
        sorted_activities = sorted(
            activities,
            key=lambda x: x.get('date', datetime.min),
            reverse=True
        )

        for i, activity in enumerate(sorted_activities, 1):
            # Activity header
            title = activity.get('title', 'N/A')
            competitor = activity.get('competitor', 'N/A')
            date = activity.get('date')
            date_str = date.strftime('%Y-%m-%d') if isinstance(date, datetime) else 'N/A'

            header_text = f"<b>{i}. {title}</b> ({competitor} - {date_str})"
            elements.append(Paragraph(header_text, self.styles['ChineseHeading2']))

            # Activity details
            url = activity.get('url', 'N/A')
            participants = activity.get('participants', [])
            participants_str = ', '.join(participants) if participants else '暂无'

            details = f"""
            <b>链接:</b> {url}<br/>
            <b>参与人员:</b> {participants_str}
            """

            elements.append(Paragraph(details, self.styles['ChineseSmall']))
            elements.append(Spacer(1, 0.3*cm))

        return elements
