"""Initial MySQL schema. A pre-existing database must use the validated import tool."""
from alembic import op
from app.database import Base
from app import models
revision='001_mysql'
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    Base.metadata.create_all(op.get_bind(),checkfirst=False)
def downgrade():
    raise RuntimeError('禁止自动删除业务数据；请恢复经过验证的备份')
