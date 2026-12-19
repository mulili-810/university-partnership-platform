"""Initialize an administrator with a caller-provided password; never embed passwords."""
import os
from app.database import SessionLocal
from app.models import SysUser
from app.core.security import hash_password
from app.core.codegen import gen_user_code
from app.schemas.password import PasswordChangeIn
def main():
    password=os.environ.get('INITIAL_ADMIN_PASSWORD','')
    PasswordChangeIn(old_password='',new_password=password)
    with SessionLocal() as db:
        if db.query(SysUser).filter_by(role='ADMIN').first():
            raise SystemExit('管理员已存在，未修改')
        db.add(SysUser(user_code=gen_user_code(),username='admin',real_name='系统管理员',
            password_hash=hash_password(password),role='ADMIN',status='NORMAL',audit_status='APPROVED',
            must_change_password=True,email=os.getenv('INITIAL_ADMIN_EMAIL') or None))
        db.commit()
if __name__=='__main__': main()
