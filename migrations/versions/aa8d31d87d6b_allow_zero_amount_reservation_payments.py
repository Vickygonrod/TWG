"""Allow zero amount reservation payments

Revision ID: aa8d31d87d6b
Revises: 22f0d4f7eba2
Create Date: 2026-12-02 12:12:03.577786

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'aa8d31d87d6b'
down_revision = '22f0d4f7eba2'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint(
        "ck_reservation_payment_amount",
        "reservation_payments",
        type_="check"
    )

    op.create_check_constraint(
        "ck_reservation_payment_amount",
        "reservation_payments",
        "amount >= 0"
    )


def downgrade():
    op.drop_constraint(
        "ck_reservation_payment_amount",
        "reservation_payments",
        type_="check"
    )

    op.create_check_constraint(
        "ck_reservation_payment_amount",
        "reservation_payments",
        "amount > 0"
    )
