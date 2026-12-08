"""Add unique booking reference

Revision ID: 385170675972
Revises: 8f101d3f49d1
Create Date: 2026-12-08 13:37:03.771338

"""

from alembic import op
import sqlalchemy as sa
import secrets


# revision identifiers, used by Alembic.
revision = '385170675972'
down_revision = '8f101d3f49d1'
branch_labels = None
depends_on = None


def upgrade():

    # 1. Crear la columna permitiendo valores nulos temporalmente
    with op.batch_alter_table('reservation', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'booking_reference',
                sa.String(length=16),
                nullable=True
            )
        )

    # 2. Generar referencias para las reservas existentes
    connection = op.get_bind()

    reservations = connection.execute(
        sa.text("SELECT id FROM reservation")
    ).fetchall()

    used_references = set()

    for reservation in reservations:

        reference = f"TWG-{secrets.token_hex(6).upper()}"

        while reference in used_references:
            reference = f"TWG-{secrets.token_hex(6).upper()}"

        used_references.add(reference)

        connection.execute(
            sa.text("""
                UPDATE reservation
                SET booking_reference = :reference
                WHERE id = :reservation_id
            """),
            {
                "reference": reference,
                "reservation_id": reservation.id
            }
        )

    # 3. Hacer la columna obligatoria y única
    with op.batch_alter_table('reservation', schema=None) as batch_op:

        batch_op.alter_column(
            'booking_reference',
            existing_type=sa.String(length=16),
            nullable=False
        )

        batch_op.create_unique_constraint(
            'uq_reservation_booking_reference',
            ['booking_reference']
        )


def downgrade():

    with op.batch_alter_table('reservation', schema=None) as batch_op:

        batch_op.drop_constraint(
            'uq_reservation_booking_reference',
            type_='unique'
        )

        batch_op.drop_column('booking_reference')