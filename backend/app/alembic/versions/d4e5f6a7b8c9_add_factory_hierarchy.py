"""Add factory hierarchy and user-factory association

Revision ID: d4e5f6a7b8c9
Revises: c3d4e5f6a7b8
Create Date: 2026-02-17

This migration:
1. Creates the factory table (tenant-scoped)
2. Creates the user_factory association table (many-to-many)
3. Seeds a default "Main Factory" for the default tenant
4. Assigns existing superuser to the default factory

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd4e5f6a7b8c9'
down_revision = 'c3d4e5f6a7b8'
branch_labels = None
depends_on = None

# Default tenant UUID (from Story 1.2)
DEFAULT_TENANT_ID = '00000000-0000-0000-0000-000000000001'
DEFAULT_FACTORY_NAME = 'Main Factory'


def upgrade() -> None:
    # 1. Create factory table
    op.create_table(
        'factory',
        sa.Column('id', sa.Uuid(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', sa.Uuid(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False, server_default=sa.text("'ACTIVE'")),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('tenant_id', 'name', name='uq_factory_tenant_name'),
        sa.CheckConstraint("status IN ('ACTIVE', 'MAINTENANCE', 'INACTIVE')", name='ck_factory_status'),
    )
    op.create_index('ix_factory_tenant_id', 'factory', ['tenant_id'])

    # 2. Create user_factory association table
    op.create_table(
        'user_factory',
        sa.Column('id', sa.Uuid(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', sa.Uuid(), nullable=False),
        sa.Column('factory_id', sa.Uuid(), nullable=False),
        sa.Column('assigned_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['factory_id'], ['factory.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('user_id', 'factory_id', name='uq_user_factory'),
    )
    op.create_index('ix_user_factory_user_id', 'user_factory', ['user_id'])
    op.create_index('ix_user_factory_factory_id', 'user_factory', ['factory_id'])

    # 3. Seed default factory for the default tenant (idempotent)
    connection = op.get_bind()

    # Insert default factory
    result = connection.execute(
        sa.text("""
            INSERT INTO factory (tenant_id, name, status, created_at, updated_at)
            VALUES (:tenant_id, :name, 'ACTIVE', now(), now())
            ON CONFLICT (tenant_id, name) DO NOTHING
            RETURNING id
        """),
        {
            'tenant_id': DEFAULT_TENANT_ID,
            'name': DEFAULT_FACTORY_NAME,
        }
    )
    row = result.fetchone()

    # 4. Assign existing superuser to the default factory
    if row:
        factory_id = row[0]
        connection.execute(
            sa.text("""
                INSERT INTO user_factory (user_id, factory_id)
                SELECT u.id, :factory_id
                FROM "user" u
                WHERE u.is_superuser = true AND u.tenant_id = :tenant_id
                ON CONFLICT (user_id, factory_id) DO NOTHING
            """),
            {
                'factory_id': factory_id,
                'tenant_id': DEFAULT_TENANT_ID,
            }
        )


def downgrade() -> None:
    # Drop user_factory association table
    op.drop_index('ix_user_factory_factory_id', table_name='user_factory')
    op.drop_index('ix_user_factory_user_id', table_name='user_factory')
    op.drop_table('user_factory')

    # Drop factory table
    op.drop_index('ix_factory_tenant_id', table_name='factory')
    op.drop_table('factory')
