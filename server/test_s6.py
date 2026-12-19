"""Compatibility entrypoint; TEST_DATABASE_URL must name an isolated *_test database."""
import subprocess,sys
from pathlib import Path
if __name__=='__main__':
    raise SystemExit(subprocess.call([sys.executable,'-m','pytest','tests','-q','-k','password_change or admin_reset'],cwd=Path(__file__).parent))
