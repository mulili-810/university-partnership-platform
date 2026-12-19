"""Run once per minute using Windows Task Scheduler; never sends on import."""
from app.database import SessionLocal
from app.models import *
from app.services.notification_service import scan_overdue, deliver_due

def main():
    with SessionLocal() as db:
        # Serialize the scan heartbeat while row locks/unique constraints guard notifications.
        from sqlalchemy import text
        if db.bind.dialect.name=='mysql':
            with db.bind.connect() as lock:
                if lock.execute(text("SELECT GET_LOCK('cooperation_audit_worker',0)")).scalar()!=1: return
                try:
                    scan_overdue(db); deliver_due(db)
                finally:
                    lock.execute(text("SELECT RELEASE_LOCK('cooperation_audit_worker')"))
        else:
            scan_overdue(db); deliver_due(db)
if __name__=='__main__': main()
