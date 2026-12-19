from alembic import context
from app.database import engine, Base
from app import models
def run():
    with engine.connect() as conn:
        context.configure(connection=conn,target_metadata=Base.metadata,compare_type=True)
        with context.begin_transaction(): context.run_migrations()
run()
