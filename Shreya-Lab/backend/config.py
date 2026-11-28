import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / 'database' / 'labguard.db'
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
class Config:
    SECRET_KEY = os.environ.get('LABGUARD_SECRET_KEY', 'labguard-development-secret')
    AGENT_TOKEN = os.environ.get(
    'LABGUARD_AGENT_TOKEN',
    'change-this-labguard-agent-token'
)
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + DATABASE_PATH.as_posix()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
