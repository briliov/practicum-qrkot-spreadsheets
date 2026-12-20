"""Add check constraints for amounts

Revision ID: 2
Revises: 1
Create Date: 2026-12-10 05:26:20.809797

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '2'
down_revision = '1'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('charityproject', schema=None) as batch_op:
        batch_op.create_check_constraint(
            'ck_charityproject_full_amount_positive',
            'full_amount > 0',
        )
        batch_op.create_check_constraint(
            'ck_charityproject_invested_amount_range',
            'invested_amount >= 0 AND invested_amount <= full_amount',
        )

    with op.batch_alter_table('donation', schema=None) as batch_op:
        batch_op.create_check_constraint(
            'ck_donation_full_amount_positive',
            'full_amount > 0',
        )
        batch_op.create_check_constraint(
            'ck_donation_invested_amount_range',
            'invested_amount >= 0 AND invested_amount <= full_amount',
        )


def downgrade():
    with op.batch_alter_table('donation', schema=None) as batch_op:
        batch_op.drop_constraint(
            'ck_donation_invested_amount_range',
            type_='check',
        )
        batch_op.drop_constraint(
            'ck_donation_full_amount_positive',
            type_='check',
        )

    with op.batch_alter_table('charityproject', schema=None) as batch_op:
        batch_op.drop_constraint(
            'ck_charityproject_invested_amount_range',
            type_='check',
        )
        batch_op.drop_constraint(
            'ck_charityproject_full_amount_positive',
            type_='check',
        )
