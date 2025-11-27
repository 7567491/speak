"""
TDD Tests for Database Models
Following Test-Driven Development: Write tests first, then implement
"""
import pytest
from datetime import datetime
from database import (
    Competitor, Customer, Activity, Participant, Interest, AnalysisTask
)


class TestCompetitorModel:
    """Test Competitor model"""

    def test_create_competitor(self, test_db):
        """Test creating a competitor"""
        competitor = Competitor(
            name="AWS",
            website="https://aws.amazon.com/cn/",
            enabled=True
        )
        test_db.add(competitor)
        test_db.commit()
        test_db.refresh(competitor)

        assert competitor.id is not None
        assert competitor.name == "AWS"
        assert competitor.website == "https://aws.amazon.com/cn/"
        assert competitor.enabled is True
        assert competitor.created_at is not None

    def test_competitor_unique_name(self, test_db):
        """Test that competitor names must be unique"""
        competitor1 = Competitor(name="AWS", website="https://aws.amazon.com/")
        test_db.add(competitor1)
        test_db.commit()

        # Attempting to add duplicate should fail
        competitor2 = Competitor(name="AWS", website="https://aws.amazon.com/cn/")
        test_db.add(competitor2)
        with pytest.raises(Exception):
            test_db.commit()


class TestCustomerModel:
    """Test Customer model"""

    def test_create_customer(self, test_db):
        """Test creating a customer"""
        customer = Customer(
            name="华为",
            industry="Technology"
        )
        test_db.add(customer)
        test_db.commit()
        test_db.refresh(customer)

        assert customer.id is not None
        assert customer.name == "华为"
        assert customer.industry == "Technology"
        assert customer.created_at is not None

    def test_customer_unique_name(self, test_db):
        """Test that customer names must be unique"""
        customer1 = Customer(name="华为", industry="Technology")
        test_db.add(customer1)
        test_db.commit()

        customer2 = Customer(name="华为", industry="Telecom")
        test_db.add(customer2)
        with pytest.raises(Exception):
            test_db.commit()


class TestActivityModel:
    """Test Activity model"""

    def test_create_activity(self, test_db):
        """Test creating an activity"""
        # Create prerequisite competitor and customer
        competitor = Competitor(name="AWS", website="https://aws.amazon.com/")
        customer = Customer(name="华为", industry="Technology")
        test_db.add(competitor)
        test_db.add(customer)
        test_db.commit()

        activity = Activity(
            competitor_id=competitor.id,
            customer_id=customer.id,
            title="AWS Summit 2024",
            content="AWS hosted a summit...",
            date=datetime(2024, 1, 15),
            url="https://aws.amazon.com/summit/2024"
        )
        test_db.add(activity)
        test_db.commit()
        test_db.refresh(activity)

        assert activity.id is not None
        assert activity.competitor_id == competitor.id
        assert activity.customer_id == customer.id
        assert activity.title == "AWS Summit 2024"
        assert activity.crawled_at is not None

    def test_activity_relationships(self, test_db):
        """Test activity relationships with competitor and customer"""
        competitor = Competitor(name="Azure", website="https://azure.microsoft.com/")
        customer = Customer(name="中国银行", industry="Finance")
        test_db.add(competitor)
        test_db.add(customer)
        test_db.commit()

        activity = Activity(
            competitor_id=competitor.id,
            customer_id=customer.id,
            title="Azure Event",
            url="https://azure.microsoft.com/event/1"
        )
        test_db.add(activity)
        test_db.commit()
        test_db.refresh(activity)

        assert activity.competitor.name == "Azure"
        assert activity.customer.name == "中国银行"


class TestParticipantModel:
    """Test Participant model"""

    def test_create_participant(self, test_db):
        """Test creating a participant"""
        competitor = Competitor(name="GCP", website="https://cloud.google.com/")
        customer = Customer(name="招商银行", industry="Finance")
        test_db.add(competitor)
        test_db.add(customer)
        test_db.commit()

        activity = Activity(
            competitor_id=competitor.id,
            customer_id=customer.id,
            title="GCP Workshop",
            url="https://cloud.google.com/workshop/1"
        )
        test_db.add(activity)
        test_db.commit()

        participant = Participant(
            activity_id=activity.id,
            name="张三",
            title="CTO"
        )
        test_db.add(participant)
        test_db.commit()
        test_db.refresh(participant)

        assert participant.id is not None
        assert participant.name == "张三"
        assert participant.title == "CTO"
        assert participant.activity_id == activity.id


class TestInterestModel:
    """Test Interest model"""

    def test_create_interest(self, test_db):
        """Test creating an interest"""
        customer = Customer(name="腾讯", industry="Technology")
        test_db.add(customer)
        test_db.commit()

        interest = Interest(
            customer_id=customer.id,
            topic="AI",
            weight=0.8
        )
        test_db.add(interest)
        test_db.commit()
        test_db.refresh(interest)

        assert interest.id is not None
        assert interest.topic == "AI"
        assert interest.weight == 0.8
        assert interest.updated_at is not None


class TestAnalysisTaskModel:
    """Test AnalysisTask model"""

    def test_create_analysis_task(self, test_db):
        """Test creating an analysis task"""
        task = AnalysisTask(
            customer_name="华为",
            competitor_names='["AWS", "Azure"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status="pending"
        )
        test_db.add(task)
        test_db.commit()
        test_db.refresh(task)

        assert task.id is not None
        assert task.customer_name == "华为"
        assert task.status == "pending"
        assert task.created_at is not None
        assert task.completed_at is None

    def test_task_status_transitions(self, test_db):
        """Test task status can be updated"""
        task = AnalysisTask(
            customer_name="阿里巴巴",
            competitor_names='["AWS"]',
            status="pending"
        )
        test_db.add(task)
        test_db.commit()

        # Update status
        task.status = "processing"
        test_db.commit()
        test_db.refresh(task)
        assert task.status == "processing"

        # Complete task
        task.status = "completed"
        task.completed_at = datetime.utcnow()
        task.report_path = "/data/reports/report_1.pdf"
        test_db.commit()
        test_db.refresh(task)

        assert task.status == "completed"
        assert task.completed_at is not None
        assert task.report_path == "/data/reports/report_1.pdf"
