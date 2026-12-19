from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from ..core.security import require_role
from ..core.response import success
from ..database import get_db
from ..config import settings
from ..models.notification import AdminNotification, WorkerState
router=APIRouter(tags=['notifications'])

@router.get('/api/admin/notifications')
def notifications(page:int=Query(1,ge=1),size:int=Query(20,ge=1,le=100),
                  admin=Depends(require_role('ADMIN')),db:Session=Depends(get_db)):
    q=db.query(AdminNotification).filter_by(admin_id=admin.id)
    state=db.get(WorkerState,1)
    return success({'total':q.count(),'unread':q.filter_by(is_read=False,resolved=False).count(),
        'smtp_enabled':settings.smtp_enabled,'admin_email_configured':bool(admin.email),
        'worker_checked_at':state.checked_at if state else None,
        'items':[{'id':n.id,'subject_id':n.subject_id,'title':n.title,'is_read':n.is_read,
                  'resolved':n.resolved,'created_at':n.created_at,'email_status':n.email_status,
                  'attempts':n.attempts,'last_error':n.last_error} for n in
                  q.order_by(AdminNotification.id.desc()).offset((page-1)*size).limit(size).all()]})

@router.post('/api/admin/notifications/{notification_id}/read')
def mark_read(notification_id:int,admin=Depends(require_role('ADMIN')),db:Session=Depends(get_db)):
    n=db.query(AdminNotification).filter_by(id=notification_id,admin_id=admin.id).first()
    if n is None: raise HTTPException(404,'通知不存在')
    n.is_read=True; db.commit()
    return success(None)
