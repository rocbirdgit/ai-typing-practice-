"""Add daily_challenges table

Revision ID: 0003
Revises: 0002
Create Date: 2026-06-25
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        'daily_challenges',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('article_id', sa.Integer(), sa.ForeignKey('articles.id'), nullable=False),
        sa.Column('challenge_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint('user_id', 'challenge_date', name='uq_user_date')
    )

def downgrade() -> None:
    op.drop_table('daily_challenges')
