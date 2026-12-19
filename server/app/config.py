"""Environment configuration; secrets must never be committed."""
import os
from pathlib import Path
from sqlalchemy.engine import URL
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1] / '.env')

class Settings:
    def __init__(self):
        self.app_name = '商学院合作单位交流与合作管理平台'
        self.version = '1.0.0'
        self.environment = os.getenv('APP_ENV', 'development')
        self.database_url = os.getenv('DATABASE_URL') or URL.create(
            'mysql+pymysql', username=os.getenv('DB_USER', 'cooperation'),
            password=os.getenv('DB_PASSWORD', ''), host=os.getenv('DB_HOST', '127.0.0.1'),
            port=int(os.getenv('DB_PORT', '3306')), database=os.getenv('DB_NAME', 'cooperation_platform'),
            query={'charset': 'utf8mb4'})
        self.jwt_secret = os.getenv('JWT_SECRET', '')
        if len(self.jwt_secret) < 32 or any(x in self.jwt_secret.lower() for x in ('change-me','replace-with','dev-secret')):
            raise RuntimeError('JWT_SECRET 必须配置为至少32字符的独立随机密钥')
        self.jwt_algorithm = 'HS256'
        self.jwt_expire_minutes = int(os.getenv('JWT_EXPIRE_MINUTES', '120'))
        self.cors_origins = [x.strip() for x in os.getenv('CORS_ORIGINS', '').split(',') if x.strip()]
        self.smtp_host = os.getenv('SMTP_HOST', '')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_user = os.getenv('SMTP_USER', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.smtp_from = os.getenv('SMTP_FROM', self.smtp_user)
        self.smtp_ssl = os.getenv('SMTP_SSL', 'false').lower() == 'true'
        self.public_url = os.getenv('PUBLIC_URL', 'http://localhost:5173').rstrip('/')
    @property
    def smtp_enabled(self):
        return bool(self.smtp_host and self.smtp_from)
settings = Settings()
