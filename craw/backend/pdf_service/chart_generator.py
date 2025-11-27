"""
Chart Generator for PDF Reports

Generates visualization charts using matplotlib:
- Interest weight bar chart
- Competitor activity comparison chart
- Activity timeline chart
"""

import os
from datetime import datetime
from typing import List, Dict, Any
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.font_manager as fm
from pathlib import Path


class ChartGenerator:
    """Generate charts for PDF reports"""

    def __init__(self, chart_dir: str = "/home/speak/craw/data/charts"):
        """
        Initialize Chart Generator

        Args:
            chart_dir: Directory to save chart images
        """
        self.chart_dir = chart_dir
        Path(chart_dir).mkdir(parents=True, exist_ok=True)

        # Configure matplotlib for Chinese fonts
        font_path = "/home/speak/craw/backend/pdf_service/fonts/SimHei.ttf"
        if os.path.exists(font_path):
            # Add custom font to matplotlib
            font_prop = fm.FontProperties(fname=font_path)
            fm.fontManager.addfont(font_path)
            plt.rcParams['font.sans-serif'] = [font_prop.get_name(), 'DejaVu Sans']
        else:
            # Fallback to system fonts
            plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']

        plt.rcParams['axes.unicode_minus'] = False

    def generate_interest_chart(
        self, interests: List[Dict[str, Any]], output_path: str
    ) -> str:
        """
        Generate interest weight bar chart

        Args:
            interests: List of interest topics with weights
                Format: [{"topic": "云原生", "weight": 8.5}, ...]
            output_path: Output file path

        Returns:
            Path to generated chart image
        """
        if not interests:
            # Create empty chart with message
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(
                0.5, 0.5, '暂无兴趣数据',
                ha='center', va='center',
                fontsize=16, color='gray'
            )
            ax.axis('off')
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            return output_path

        # Sort by weight descending
        interests = sorted(interests, key=lambda x: x.get('weight', 0), reverse=True)

        # Extract data
        topics = [item['topic'] for item in interests[:10]]  # Top 10
        weights = [item['weight'] for item in interests[:10]]

        # Create bar chart
        fig, ax = plt.subplots(figsize=(10, 6))

        bars = ax.barh(topics, weights, color='#1f77b4', alpha=0.8)

        # Add value labels on bars
        for i, (bar, weight) in enumerate(zip(bars, weights)):
            ax.text(
                weight, i, f' {weight:.1f}',
                va='center', ha='left', fontsize=10
            )

        ax.set_xlabel('权重分数', fontsize=12)
        ax.set_title('客户兴趣主题分析', fontsize=14, fontweight='bold', pad=15)
        ax.set_xlim(0, max(weights) * 1.15)
        ax.grid(axis='x', alpha=0.3, linestyle='--')

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

        return output_path

    def generate_competitor_chart(
        self, competitor_stats: Dict[str, Dict], output_path: str
    ) -> str:
        """
        Generate competitor activity comparison chart

        Args:
            competitor_stats: Competitor statistics
                Format: {"AWS": {"count": 12}, "Azure": {"count": 8}, ...}
            output_path: Output file path

        Returns:
            Path to generated chart image
        """
        if not competitor_stats:
            # Create empty chart
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(
                0.5, 0.5, '暂无友商数据',
                ha='center', va='center',
                fontsize=16, color='gray'
            )
            ax.axis('off')
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            return output_path

        # Extract data
        competitors = list(competitor_stats.keys())
        counts = [competitor_stats[c].get('count', 0) for c in competitors]

        # Sort by count descending
        sorted_data = sorted(zip(competitors, counts), key=lambda x: x[1], reverse=True)
        competitors, counts = zip(*sorted_data) if sorted_data else ([], [])

        # Create bar chart
        fig, ax = plt.subplots(figsize=(10, 6))

        colors = ['#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
        bars = ax.bar(
            competitors, counts,
            color=colors[:len(competitors)],
            alpha=0.8
        )

        # Add value labels on bars
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2., height,
                f'{int(count)}',
                ha='center', va='bottom', fontsize=11
            )

        ax.set_ylabel('活动数量', fontsize=12)
        ax.set_title('友商活动统计对比', fontsize=14, fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3, linestyle='--')

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

        return output_path

    def generate_timeline_chart(
        self, activities: List[Dict[str, Any]], output_path: str
    ) -> str:
        """
        Generate activity timeline chart

        Args:
            activities: List of activities with dates
                Format: [{"title": "...", "date": datetime, "competitor": "AWS"}, ...]
            output_path: Output file path

        Returns:
            Path to generated chart image
        """
        if not activities:
            # Create empty chart
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.text(
                0.5, 0.5, '暂无活动数据',
                ha='center', va='center',
                fontsize=16, color='gray'
            )
            ax.axis('off')
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            return output_path

        # Group activities by month
        from collections import defaultdict
        monthly_counts = defaultdict(int)

        for activity in activities:
            date = activity.get('date')
            if isinstance(date, datetime):
                month_key = date.replace(day=1)
                monthly_counts[month_key] += 1

        if not monthly_counts:
            # No valid dates
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.text(
                0.5, 0.5, '活动日期数据不完整',
                ha='center', va='center',
                fontsize=16, color='gray'
            )
            ax.axis('off')
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            return output_path

        # Sort by date
        dates = sorted(monthly_counts.keys())
        counts = [monthly_counts[d] for d in dates]

        # Create line chart
        fig, ax = plt.subplots(figsize=(12, 6))

        ax.plot(dates, counts, marker='o', linewidth=2, markersize=8, color='#1f77b4')
        ax.fill_between(dates, counts, alpha=0.3, color='#1f77b4')

        # Format x-axis
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
        plt.xticks(rotation=45, ha='right')

        # Add value labels
        for date, count in zip(dates, counts):
            ax.text(date, count, f' {count}', va='center', fontsize=9)

        ax.set_xlabel('时间', fontsize=12)
        ax.set_ylabel('活动数量', fontsize=12)
        ax.set_title('活动时间分布趋势', fontsize=14, fontweight='bold', pad=15)
        ax.grid(True, alpha=0.3, linestyle='--')

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

        return output_path

    def cleanup_charts(self):
        """Remove all generated chart images"""
        for file in Path(self.chart_dir).glob("*.png"):
            try:
                file.unlink()
            except Exception as e:
                print(f"Warning: Failed to delete {file}: {e}")
