"""
TDD Tests for API Endpoints
Following Test-Driven Development: Write tests first, then implement
"""
import pytest
from fastapi.testclient import TestClient
from datetime import datetime
import json


# These tests will fail initially - that's expected in TDD!
# We'll implement the API endpoints to make them pass


class TestHealthEndpoint:
    """Test health check endpoint"""

    def test_health_check(self, client):
        """Test GET /api/health returns 200 and correct structure"""
        response = client.get("/api/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert data["message"] is not None


class TestCompetitorEndpoints:
    """Test competitor management endpoints"""

    def test_get_competitors_empty(self, client):
        """Test GET /api/competitors returns empty list initially"""
        response = client.get("/api/competitors")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_competitors_with_data(self, client):
        """Test GET /api/competitors returns list of competitors after creating one"""
        # Create a competitor first
        new_competitor = {
            "name": "Test AWS",
            "website": "https://aws.amazon.com/",
            "enabled": True
        }
        client.post("/api/competitors", json=new_competitor)

        # Now get the list
        response = client.get("/api/competitors")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(c["name"] == "Test AWS" for c in data)

    def test_create_competitor(self, client):
        """Test POST /api/competitors creates new competitor"""
        new_competitor = {
            "name": "Oracle Cloud",
            "website": "https://www.oracle.com/cloud/",
            "enabled": True
        }

        response = client.post("/api/competitors", json=new_competitor)
        assert response.status_code == 201

        data = response.json()
        assert data["name"] == "Oracle Cloud"
        assert data["website"] == "https://www.oracle.com/cloud/"
        assert data["enabled"] is True
        assert "id" in data

    def test_create_competitor_duplicate(self, client):
        """Test POST /api/competitors with duplicate name returns 400"""
        competitor = {
            "name": "AWS",
            "website": "https://aws.amazon.com/"
        }

        # First creation should succeed
        response1 = client.post("/api/competitors", json=competitor)
        assert response1.status_code == 201

        # Duplicate should fail
        response2 = client.post("/api/competitors", json=competitor)
        assert response2.status_code == 400

    def test_create_competitor_invalid_data(self, client):
        """Test POST /api/competitors with invalid data returns 422"""
        invalid_competitor = {
            "name": "",  # Empty name
            "website": "invalid"
        }

        response = client.post("/api/competitors", json=invalid_competitor)
        assert response.status_code == 422


class TestAnalyzeEndpoint:
    """Test analysis task endpoints"""

    def test_submit_analysis_task(self, client):
        """Test POST /api/analyze creates new analysis task"""
        task_data = {
            "customer_name": "华为",
            "competitor_names": ["AWS", "Azure"],
            "start_date": "2024-01-01T00:00:00",
            "end_date": "2024-12-31T23:59:59"
        }

        response = client.post("/api/analyze", json=task_data)
        assert response.status_code == 201

        data = response.json()
        assert data["customer_name"] == "华为"
        assert "id" in data
        assert data["status"] in ["pending", "processing"]

    def test_submit_analysis_task_missing_fields(self, client):
        """Test POST /api/analyze with missing required fields"""
        invalid_task = {
            "customer_name": "华为"
            # Missing competitor_names
        }

        response = client.post("/api/analyze", json=invalid_task)
        assert response.status_code == 422

    def test_submit_analysis_task_empty_competitors(self, client):
        """Test POST /api/analyze with empty competitor list"""
        invalid_task = {
            "customer_name": "华为",
            "competitor_names": []  # Empty list
        }

        response = client.post("/api/analyze", json=invalid_task)
        assert response.status_code == 422


class TestTaskEndpoint:
    """Test task status endpoints"""

    def test_get_task_status(self, client):
        """Test GET /api/tasks/{id} returns task status"""
        # Create a task first
        task_data = {
            "customer_name": "测试客户",
            "competitor_names": ["AWS"],
        }
        create_response = client.post("/api/analyze", json=task_data)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        # Get task status
        response = client.get(f"/api/tasks/{task_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == task_id
        assert data["customer_name"] == "测试客户"
        assert data["status"] in ["pending", "processing"]

    def test_get_task_not_found(self, client):
        """Test GET /api/tasks/{id} with invalid ID returns 404"""
        response = client.get("/api/tasks/99999")
        assert response.status_code == 404


class TestReportEndpoints:
    """Test report endpoints"""

    def test_get_reports_list(self, client):
        """Test GET /api/reports returns list of reports"""
        response = client.get("/api/reports")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)

    def test_get_reports_with_tasks(self, client):
        """Test GET /api/reports returns all tasks including completed ones"""
        # Create a task
        task_data = {
            "customer_name": "报告测试",
            "competitor_names": ["AWS"],
        }
        client.post("/api/analyze", json=task_data)

        response = client.get("/api/reports")
        assert response.status_code == 200

        data = response.json()
        assert len(data) >= 1
        assert any(t["customer_name"] == "报告测试" for t in data)

    def test_download_report(self, client):
        """Test GET /api/reports/{id} for a pending task returns 400"""
        # Create a task
        task_data = {
            "customer_name": "下载测试",
            "competitor_names": ["AWS"],
        }
        create_response = client.post("/api/analyze", json=task_data)
        task_id = create_response.json()["id"]

        # Try to download report of pending task - should fail
        response = client.get(f"/api/reports/{task_id}")
        assert response.status_code == 400

    def test_download_report_not_found(self, client):
        """Test GET /api/reports/{id} with invalid ID returns 404"""
        response = client.get("/api/reports/99999")
        assert response.status_code == 404

    def test_download_report_not_completed(self, client):
        """Test GET /api/reports/{id} for pending task returns 400"""
        # Create a pending task
        task_data = {
            "customer_name": "未完成测试",
            "competitor_names": ["Azure"],
        }
        create_response = client.post("/api/analyze", json=task_data)
        task_id = create_response.json()["id"]

        response = client.get(f"/api/reports/{task_id}")
        assert response.status_code == 400
