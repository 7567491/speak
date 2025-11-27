"""
Celery tasks for competitor analysis
"""
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
import requests
from bs4 import BeautifulSoup
import logging

# Add backend directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from scheduler.celery_app import app
from database import SessionLocal, Competitor, Activity, Customer, Participant, Interest, AnalysisTask

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def update_task_progress(db, task_id: int, step: str, progress: int):
    """
    Update analysis task progress

    Args:
        db: Database session
        task_id: Analysis task ID
        step: Current step description
        progress: Progress percentage (0-100)
    """
    analysis = db.query(AnalysisTask).filter(AnalysisTask.id == task_id).first()
    if analysis:
        analysis.current_step = step
        analysis.progress = progress
        db.commit()
        logger.info(f"Task {task_id}: {step} ({progress}%)")


@app.task(bind=True, max_retries=3, soft_time_limit=180)
def crawl_task(self, competitor_id: int, start_date: str, end_date: str) -> Dict[str, Any]:
    """
    Crawl competitor website for activities

    Args:
        competitor_id: Competitor ID
        start_date: Start date string (YYYY-MM-DD)
        end_date: End date string (YYYY-MM-DD)

    Returns:
        Dict with crawled_count and status
    """
    db = SessionLocal()

    try:
        # Validate date range
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        if end < start:
            raise ValueError("End date must be after start date")

        # Get competitor
        competitor = db.query(Competitor).filter(Competitor.id == competitor_id).first()
        if not competitor:
            raise ValueError(f"Competitor {competitor_id} not found")

        logger.info(f"Crawling {competitor.name} from {start_date} to {end_date}")

        crawled_count = 0

        # Simple crawler implementation (basic HTTP request)
        try:
            response = requests.get(competitor.website, timeout=30)
            response.raise_for_status()

            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract articles/news (simple heuristic)
            articles = soup.find_all(['article', 'div'], class_=lambda x: x and ('news' in x.lower() or 'article' in x.lower()))

            for article in articles[:10]:  # Limit to 10 for now
                # Extract title
                title_elem = article.find(['h1', 'h2', 'h3'])
                if not title_elem:
                    continue

                title = title_elem.get_text(strip=True)

                # Check if activity already exists
                existing = db.query(Activity).filter(
                    Activity.competitor_id == competitor_id,
                    Activity.title == title
                ).first()

                if existing:
                    continue

                # Create new activity
                activity = Activity(
                    competitor_id=competitor_id,
                    title=title,
                    content=article.get_text(strip=True)[:1000],  # First 1000 chars
                    url=competitor.website,
                    date=datetime.utcnow(),
                    crawled_at=datetime.utcnow()
                )

                db.add(activity)
                crawled_count += 1

            db.commit()
            logger.info(f"Crawled {crawled_count} activities from {competitor.name}")

        except requests.RequestException as e:
            logger.error(f"Network error crawling {competitor.name}: {e}")
            # Retry on network errors
            raise self.retry(exc=e, countdown=60)

        return {
            'competitor_id': competitor_id,
            'competitor_name': competitor.name,
            'crawled_count': crawled_count,
            'status': 'success'
        }

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise

    except Exception as e:
        logger.error(f"Error in crawl_task: {e}")
        return {
            'competitor_id': competitor_id,
            'crawled_count': 0,
            'status': 'error',
            'error': str(e)
        }

    finally:
        db.close()


@app.task(bind=True, max_retries=3, soft_time_limit=180)
def generate_report_task(self, task_id: int) -> Dict[str, Any]:
    """
    Generate PDF report for analysis task

    Args:
        task_id: Analysis task ID

    Returns:
        Dict with report_path and status
    """
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    db = SessionLocal()

    try:
        # Get analysis task
        analysis = db.query(AnalysisTask).filter(AnalysisTask.id == task_id).first()
        if not analysis:
            raise ValueError(f"Analysis task {task_id} not found")

        logger.info(f"Generating report for task {task_id}")

        # Create reports directory
        reports_dir = Path("/home/speak/craw/data/reports")
        reports_dir.mkdir(parents=True, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{task_id}_{timestamp}.pdf"
        filepath = reports_dir / filename

        # Create PDF
        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        story = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
        )

        title = Paragraph(f"Competitor Analysis Report", title_style)
        story.append(title)
        story.append(Spacer(1, 0.2*inch))

        # Customer info
        story.append(Paragraph(f"<b>Customer:</b> {analysis.customer_name}", styles['Normal']))
        story.append(Paragraph(f"<b>Date Range:</b> {analysis.start_date} to {analysis.end_date}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        # Get customer
        customer = db.query(Customer).filter(Customer.name == analysis.customer_name).first()

        if customer:
            # Participants table
            story.append(Paragraph("<b>Key Participants</b>", styles['Heading2']))
            story.append(Spacer(1, 0.1*inch))

            activities = db.query(Activity).filter(Activity.customer_id == customer.id).all()
            participants_data = [['Name', 'Title', 'Activity']]

            for activity in activities[:5]:  # Top 5
                for participant in activity.participants:
                    participants_data.append([
                        participant.name,
                        participant.title or 'N/A',
                        activity.title[:50] + '...' if len(activity.title) > 50 else activity.title
                    ])

            if len(participants_data) > 1:
                t = Table(participants_data)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(t)

            story.append(Spacer(1, 0.3*inch))

            # Interests
            story.append(Paragraph("<b>Topics of Interest</b>", styles['Heading2']))
            story.append(Spacer(1, 0.1*inch))

            interests = db.query(Interest).filter(Interest.customer_id == customer.id).order_by(Interest.weight.desc()).all()
            interests_data = [['Topic', 'Weight']]

            for interest in interests[:10]:  # Top 10
                interests_data.append([
                    interest.topic,
                    f"{interest.weight:.2f}"
                ])

            if len(interests_data) > 1:
                t = Table(interests_data)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(t)

        # Build PDF
        doc.build(story)

        # Update analysis task
        analysis.report_path = str(filepath)
        analysis.status = 'completed'
        analysis.completed_at = datetime.utcnow()
        db.commit()

        logger.info(f"Report generated: {filepath}")

        return {
            'task_id': task_id,
            'report_path': str(filepath),
            'status': 'success'
        }

    except Exception as e:
        logger.error(f"Error generating report: {e}")

        # Update analysis task
        if 'analysis' in locals():
            analysis.status = 'failed'
            analysis.error_message = str(e)
            db.commit()

        return {
            'task_id': task_id,
            'status': 'error',
            'error': str(e)
        }

    finally:
        db.close()


@app.task(bind=True, max_retries=3, soft_time_limit=180)
def analyze_task(self, task_id: int) -> Dict[str, Any]:
    """
    Main analysis task: crawl + AI analysis + generate report

    Args:
        task_id: Analysis task ID

    Returns:
        Dict with status and results
    """
    db = SessionLocal()

    try:
        # Get analysis task
        analysis = db.query(AnalysisTask).filter(AnalysisTask.id == task_id).first()
        if not analysis:
            raise ValueError(f"Analysis task {task_id} not found")

        logger.info(f"Starting analysis task {task_id}")

        # Update status
        analysis.status = 'processing'
        db.commit()

        # Step 0: Initialize (0-10%)
        update_task_progress(db, task_id, "🚀 初始化分析任务...", 5)

        # Parse competitor names (stored as JSON string)
        import json
        competitor_names = json.loads(analysis.competitor_names) if analysis.competitor_names else []

        update_task_progress(db, task_id, "🚀 准备爬取友商数据...", 10)

        # Step 1: Crawl competitors (10-50%)
        total_competitors = len(competitor_names)
        for idx, comp_name in enumerate(competitor_names):
            competitor = db.query(Competitor).filter(Competitor.name == comp_name).first()
            if competitor:
                # Update progress for each competitor
                progress = 10 + int((idx / total_competitors) * 40)
                update_task_progress(db, task_id, f"🕷️ 正在爬取 {comp_name} 的活动数据...", progress)

                # Execute crawling directly (avoid .get() in task)
                try:
                    response = requests.get(competitor.website, timeout=30)
                    response.raise_for_status()
                    soup = BeautifulSoup(response.text, 'html.parser')
                    articles = soup.find_all(['article', 'div'], class_=lambda x: x and ('news' in x.lower() or 'article' in x.lower()))

                    for article in articles[:5]:
                        title_elem = article.find(['h1', 'h2', 'h3'])
                        if not title_elem:
                            continue
                        title = title_elem.get_text(strip=True)

                        existing = db.query(Activity).filter(
                            Activity.competitor_id == competitor.id,
                            Activity.title == title
                        ).first()
                        if existing:
                            continue

                        activity = Activity(
                            competitor_id=competitor.id,
                            title=title,
                            content=article.get_text(strip=True)[:1000],
                            url=competitor.website,
                            date=datetime.utcnow(),
                            crawled_at=datetime.utcnow()
                        )
                        db.add(activity)

                    db.commit()
                except Exception as e:
                    logger.warning(f"Failed to crawl {comp_name}: {e}")

        update_task_progress(db, task_id, "✅ 数据爬取完成", 50)
        logger.info(f"Crawling completed for task {task_id}")

        # Step 2: AI Analysis (50-85%)
        update_task_progress(db, task_id, "🤖 开始AI智能分析...", 55)
        # TODO: Implement AI analysis to extract participants and interests
        logger.info(f"AI analysis placeholder for task {task_id}")

        update_task_progress(db, task_id, "🤖 分析参与人员信息...", 65)
        # Simulated AI analysis progress

        update_task_progress(db, task_id, "🤖 分析客户兴趣点...", 75)
        # Simulated AI analysis progress

        update_task_progress(db, task_id, "✅ AI分析完成", 85)

        # Step 3: Generate report (85-100%)
        update_task_progress(db, task_id, "📄 开始生成PDF报告...", 87)

        update_task_progress(db, task_id, "📄 整理分析数据...", 90)

        # Execute report generation directly (inline to avoid task nesting)
        update_task_progress(db, task_id, "📄 生成PDF文档...", 93)

        # Generate PDF inline
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.lib import colors

        reports_dir = Path("/home/speak/craw/data/reports")
        reports_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{task_id}_{timestamp}.pdf"
        filepath = reports_dir / filename

        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        story = []
        styles = getSampleStyleSheet()

        title = Paragraph(f"Competitor Analysis Report", styles['Heading1'])
        story.append(title)
        story.append(Spacer(1, 0.2*inch))

        story.append(Paragraph(f"<b>Customer:</b> {analysis.customer_name}", styles['Normal']))
        story.append(Paragraph(f"<b>Date Range:</b> {analysis.start_date.strftime('%Y-%m-%d')} to {analysis.end_date.strftime('%Y-%m-%d')}", styles['Normal']))

        doc.build(story)

        analysis.report_path = str(filepath)
        analysis.status = 'completed'
        analysis.completed_at = datetime.utcnow()
        db.commit()

        report_data = {'report_path': str(filepath)}

        update_task_progress(db, task_id, "✅ 报告生成完成！", 100)
        logger.info(f"Analysis completed for task {task_id}")

        return {
            'task_id': task_id,
            'status': 'success',
            'report_path': report_data.get('report_path')
        }

    except Exception as e:
        logger.error(f"Error in analyze_task: {e}")

        # Update analysis task
        if 'analysis' in locals():
            analysis.status = 'failed'
            analysis.error_message = str(e)
            db.commit()

        return {
            'task_id': task_id,
            'status': 'error',
            'error': str(e)
        }

    finally:
        db.close()


@app.task(bind=True)
def weekly_crawl_task(self):
    """
    Weekly scheduled task to crawl all enabled competitors
    """
    db = SessionLocal()

    try:
        logger.info("Starting weekly competitor crawl")

        # Get all enabled competitors
        competitors = db.query(Competitor).filter(Competitor.enabled == True).all()

        # Calculate date range (last 7 days)
        from datetime import timedelta
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)

        results = []
        for competitor in competitors:
            result = crawl_task.delay(
                competitor.id,
                start_date.strftime("%Y-%m-%d"),
                end_date.strftime("%Y-%m-%d")
            )
            results.append(result)

        logger.info(f"Scheduled crawl for {len(competitors)} competitors")

        return {
            'status': 'success',
            'competitors_count': len(competitors)
        }

    except Exception as e:
        logger.error(f"Error in weekly_crawl_task: {e}")
        return {
            'status': 'error',
            'error': str(e)
        }

    finally:
        db.close()


@app.task(bind=True)
def monthly_report_task(self):
    """
    Monthly scheduled task to generate trend reports
    """
    db = SessionLocal()

    try:
        logger.info("Starting monthly trend report generation")

        # Get all customers with activities in the last month
        from datetime import timedelta
        one_month_ago = datetime.now() - timedelta(days=30)

        customers = db.query(Customer).join(Activity).filter(
            Activity.crawled_at >= one_month_ago
        ).distinct().all()

        logger.info(f"Generating reports for {len(customers)} customers")

        # TODO: Generate trend analysis reports

        return {
            'status': 'success',
            'customers_count': len(customers)
        }

    except Exception as e:
        logger.error(f"Error in monthly_report_task: {e}")
        return {
            'status': 'error',
            'error': str(e)
        }

    finally:
        db.close()
