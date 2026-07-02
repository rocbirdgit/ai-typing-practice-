"""add practice_type column to articles

Revision ID: 0002_add_practice_type
Revises: 0001_initial
Create Date: 2026-06-25 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0002_add_practice_type'
down_revision = '0001_initial'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """添加 practice_type 字段到 articles 表"""
    op.add_column(
        'articles',
        sa.Column(
            'practice_type',
            sa.Enum('general', 'pinyin', 'punctuation', 'long_sentence', 'english_tech', name='articlepracticetype'),
            nullable=False,
            server_default='general'
        )
    )


def downgrade() -> None:
    """移除 practice_type 字段"""
    op.drop_column('articles', 'practice_type')
    op.execute("DROP TYPE IF EXISTS articlepracticetype")
