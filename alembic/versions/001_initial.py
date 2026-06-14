"""initial migration

Revision ID: 001_initial
Revises:
Create Date: 2026-06-15

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("full_name", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column(
            "role",
            sa.Enum("ADMIN", "VOLUNTEER", name="userrole"),
            nullable=False,
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("location", sa.String(), nullable=False),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("event_date", sa.DateTime(), nullable=False),
        sa.Column("max_volunteers", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "UPCOMING",
                "ACTIVE",
                "COMPLETED",
                "CANCELLED",
                name="eventstatus",
            ),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "volunteers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("phone_number", sa.String(), nullable=False),
        sa.Column("gender", sa.String(), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("occupation", sa.String(), nullable=False),
        sa.Column("college", sa.String(), nullable=False),
        sa.Column("city", sa.String(), nullable=False),
        sa.Column("state", sa.String(), nullable=False),
        sa.Column("skills", sa.String(), nullable=False),
        sa.Column("joining_date", sa.Date(), nullable=False),
        sa.Column("emergency_contact", sa.String(), nullable=False),
        sa.Column("blood_group", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(
        op.f("ix_volunteers_user_id"), "volunteers", ["user_id"], unique=True
    )

    op.create_table(
        "event_registrations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("volunteer_id", sa.Uuid(), nullable=False),
        sa.Column("event_id", sa.Uuid(), nullable=False),
        sa.Column("registration_date", sa.DateTime(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "REGISTERED",
                "ATTENDED",
                "ABSENT",
                name="registrationstatus",
            ),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"]),
        sa.ForeignKeyConstraint(["volunteer_id"], ["volunteers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "volunteer_id", "event_id", name="uq_volunteer_event"
        ),
    )
    op.create_index(
        op.f("ix_event_registrations_event_id"),
        "event_registrations",
        ["event_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_event_registrations_volunteer_id"),
        "event_registrations",
        ["volunteer_id"],
        unique=False,
    )

    op.create_table(
        "attendances",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("volunteer_id", sa.Uuid(), nullable=False),
        sa.Column("event_id", sa.Uuid(), nullable=False),
        sa.Column("attendance_date", sa.DateTime(), nullable=False),
        sa.Column("remarks", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"]),
        sa.ForeignKeyConstraint(["volunteer_id"], ["volunteers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_attendances_event_id"), "attendances", ["event_id"], unique=False
    )
    op.create_index(
        op.f("ix_attendances_volunteer_id"),
        "attendances",
        ["volunteer_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_attendances_volunteer_id"), table_name="attendances")
    op.drop_index(op.f("ix_attendances_event_id"), table_name="attendances")
    op.drop_table("attendances")
    op.drop_index(
        op.f("ix_event_registrations_volunteer_id"),
        table_name="event_registrations",
    )
    op.drop_index(
        op.f("ix_event_registrations_event_id"),
        table_name="event_registrations",
    )
    op.drop_table("event_registrations")
    op.drop_index(op.f("ix_volunteers_user_id"), table_name="volunteers")
    op.drop_table("volunteers")
    op.drop_table("events")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS registrationstatus")
    op.execute("DROP TYPE IF EXISTS eventstatus")
    op.execute("DROP TYPE IF EXISTS userrole")
