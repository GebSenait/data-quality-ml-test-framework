"""Database configuration and connection management."""
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from dotenv import load_dotenv

load_dotenv()


class DatabaseConfig:
    """Database configuration and connection handler."""
    
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = os.getenv("DB_PORT", "5432")
        self.database = os.getenv("DB_NAME", "telegram_data")
        self.user = os.getenv("DB_USER", "postgres")
        self.password = os.getenv("DB_PASSWORD", "")
        
        self.connection_string = (
            f"postgresql://{self.user}:{self.password}@"
            f"{self.host}:{self.port}/{self.database}"
        )
    
    def get_engine(self):
        """Create and return SQLAlchemy engine."""
        return create_engine(
            self.connection_string,
            poolclass=NullPool,
            echo=False
        )
    
    def get_session(self):
        """Create and return database session."""
        engine = self.get_engine()
        Session = sessionmaker(bind=engine)
        return Session()
    
    def test_connection(self):
        """Test database connection."""
        try:
            engine = self.get_engine()
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            print(f"Database connection failed: {e}")
            return False


# Global instance
db_config = DatabaseConfig()

