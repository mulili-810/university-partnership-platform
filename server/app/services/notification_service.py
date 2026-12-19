"""Persistent audit reminders. All timestamps are UTC."""
import smtplib
import ssl
from email.message import EmailMessage
from datetime import timedelta
from sqlalchemy.exc import IntegrityError
from ..config import settings
from ..core.time import utcnow
from ..models import SysUser
from ..models.notification import AdminNotification, WorkerState

def scan_overdue(db, now=None):
    now = now or utcnow()
    pending = db.query(SysUser).filter(SysUser.audit_status=='PENDING',
        SysUser.role!='ADMIN', SysUser.status=='NORMAL',
        SysUser.audit_submitted_at <= now-timedelta(hours=2)).all()
    admins = db.query(SysUser).filter(SysUser.role=='ADMIN', SysUser.status=='NORMAL',
        SysUser.audit_status=='APPROVED').all()
    for user in pending:
        for admin in admins:
            try:
                with db.begin_nested():
                    exists=db.query(AdminNotification.id).filter_by(subject_id=user.id,
                        audit_round=user.audit_round,admin_id=admin.id).first()
                    if not exists:
                        db.add(AdminNotification(subject_id=user.id,audit_round=user.audit_round,
                            admin_id=admin.id,title=f'用户 {user.username} 注册审核已等待超过2小时',
                            created_at=now,next_attempt_at=now))
                        db.flush()
            except IntegrityError:
                pass # another worker generated the same logical notification
    state=db.get(WorkerState,1)
    if state is None: db.add(WorkerState(id=1,checked_at=now))
    else: state.checked_at=now
    db.commit()

def smtp_send(recipient, title, notification_id):
    msg=EmailMessage()
    msg['From']=settings.smtp_from
    msg['To']=recipient
    msg['Subject']=title
    msg['Message-ID']=f'<audit-{notification_id}@cooperation.local>'
    msg.set_content(f'{title}。请登录管理后台处理：{settings.public_url}/admin/users')
    client=smtplib.SMTP_SSL if settings.smtp_ssl else smtplib.SMTP
    with client(settings.smtp_host,settings.smtp_port,timeout=15) as smtp:
        if not settings.smtp_ssl: smtp.starttls(context=ssl.create_default_context())
        if settings.smtp_user: smtp.login(settings.smtp_user,settings.smtp_password)
        smtp.send_message(msg)

def deliver_due(db, now=None, sender=None):
    now=now or utcnow()
    sender=sender or smtp_send
    # Each delivery holds its row lock until SMTP outcome is recorded. Other workers skip it.
    for _ in range(100):
        n=db.query(AdminNotification).filter(AdminNotification.resolved==False,
            AdminNotification.email_status.in_(['PENDING','RETRY']),
            AdminNotification.next_attempt_at<=now).order_by(AdminNotification.id).with_for_update(skip_locked=True).first()
        if n is None:
            db.rollback(); break
        subject=db.query(SysUser).filter(SysUser.id==n.subject_id).populate_existing().first()
        admin=db.get(SysUser,n.admin_id)
        if subject is None or subject.audit_status!='PENDING' or subject.audit_round!=n.audit_round:
            n.resolved=True; n.email_status='CANCELLED'
        elif admin is None or admin.status!='NORMAL' or admin.role!='ADMIN' or admin.audit_status!='APPROVED':
            n.email_status='CANCELLED'
        elif not settings.smtp_enabled or not admin.email:
            n.last_error='SMTP_NOT_CONFIGURED' if not settings.smtp_enabled else 'ADMIN_EMAIL_MISSING'
            n.next_attempt_at=now+timedelta(minutes=1)
        else:
            n.attempts+=1
            try:
                sender(admin.email,n.title,n.id)
                n.email_status='SENT'; n.last_error=None
            except Exception as exc:
                # Store type only: SMTP exceptions may contain addresses or server credentials.
                n.last_error=type(exc).__name__[:100]
                n.email_status='FAILED' if n.attempts>=5 else 'RETRY'
                n.next_attempt_at=now+timedelta(minutes=[1,5,15,60][min(n.attempts-1,3)])
        db.commit()
