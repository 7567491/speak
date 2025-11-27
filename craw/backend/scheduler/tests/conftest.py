"""
Pytest configuration and fixtures
"""
import pytest
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

from database import SessionLocal, Base, engine
from scheduler.celery_app import app as celery_app


@pytest.fixture(scope='session')
def celery_config():
    """Celery configuration for testing"""
    return {
        'broker_url': 'redis://localhost:6379/1',  # Use different DB for testing
        'result_backend': 'redis://localhost:6379/1',
        'task_always_eager': True,  # Execute tasks synchronously for testing
        'task_eager_propagates': True,  # Propagate exceptions in eager mode
    }


@pytest.fixture(scope='session')
def celery_app_fixture(celery_config):
    """Celery app fixture"""
    celery_app.conf.update(celery_config)
    return celery_app


@pytest.fixture(scope='function', autouse=True)
def setup_celery_eager_mode():
    """Configure Celery to run tasks synchronously for testing"""
    from scheduler.celery_app import app
    app.conf.update(
        task_always_eager=True,
        task_eager_propagates=True,
    )
    yield
    # Reset after test
    app.conf.update(
        task_always_eager=False,
        task_eager_propagates=False,
    )


@pytest.fixture(scope='function')
def db_session():
    """Create a new database session for each test"""
    # Create tables
    Base.metadata.create_all(bind=engine)

    # Create session
    session = SessionLocal()

    yield session

    # Cleanup
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope='function')
def mock_competitor(db_session):
    """Create a mock competitor for testing"""
    from database import Competitor

    competitor = Competitor(
        name="Test AWS",
        website="https://aws.amazon.com/cn/",
        enabled=True
    )
    db_session.add(competitor)
    db_session.commit()
    db_session.refresh(competitor)

    return competitor


@pytest.fixture(scope='function')
def mock_customer(db_session):
    """Create a mock customer for testing"""
    from database import Customer

    customer = Customer(
        name="Test Customer",
        industry="Technology"
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)

    return customer
