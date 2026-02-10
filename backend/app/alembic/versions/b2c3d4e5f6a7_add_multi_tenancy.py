"""Add multi-tenancy support

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-02-10

This migration:
1. Creates the tenant table
2. Inserts the default tenant record
3. Adds tenant_id column to user table (nullable first, backfill, then NOT NULL)
4. Adds tenant_id column to item table (same pattern)
5. Adds foreign key constraints and indexes
6. Adds FK constraint from audit_log.tenant_id to tenant.id

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b2c3d4e5f6a7'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None

# Default tenant UUID
DEFAULT_TENANT_ID = '00000000-0000-0000-0000-000000000001'


def upgrade() -> None:
    # 1. Create tenant table
    op.create_table(
        'tenant',
        sa.Column('id', sa.Uuid(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_tenant_slug', 'tenant', ['slug'], unique=True)
    op.create_index('ix_tenant_name', 'tenant', ['name'])

    # 2. Insert default tenant record
    op.execute(
        f"""
        INSERT INTO tenant (id, name, slug, is_active, created_at, updated_at)
        VALUES ('{DEFAULT_TENANT_ID}', 'Default', 'default', true, now(), now())
        """
    )

    # 3. Add tenant_id to user table (nullable first)
    op.add_column('user', sa.Column('tenant_id', sa.Uuid(), nullable=True))

    # 4. Backfill existing users with default tenant_id
    op.execute(
        f"""
        UPDATE "user" SET tenant_id = '{DEFAULT_TENANT_ID}' WHERE tenant_id IS NULL
        """
    )

    # 5. Alter column to NOT NULL
    op.alter_column('user', 'tenant_id', nullable=False)

    # 6. Add FK constraint and index for user.tenant_id
    op.create_foreign_key(
        'fk_user_tenant_id',
        'user',
        'tenant',
        ['tenant_id'],
        ['id'],
        ondelete='RESTRICT'
    )
    op.create_index('ix_user_tenant_id', 'user', ['tenant_id'])

    # 6b. Replace global email unique index with composite unique constraint (email + tenant_id)
    op.drop_index('ix_user_email', table_name='user')
    op.create_unique_constraint('uq_user_email_tenant', 'user', ['email', 'tenant_id'])

    # 7. Add tenant_id to item table (nullable first)
    op.add_column('item', sa.Column('tenant_id', sa.Uuid(), nullable=True))

    # 8. Backfill existing items with default tenant_id
    op.execute(
        f"""
        UPDATE item SET tenant_id = '{DEFAULT_TENANT_ID}' WHERE tenant_id IS NULL
        """
    )

    # 9. Alter column to NOT NULL
    op.alter_column('item', 'tenant_id', nullable=False)

    # 10. Add FK constraint and index for item.tenant_id
    op.create_foreign_key(
        'fk_item_tenant_id',
        'item',
        'tenant',
        ['tenant_id'],
        ['id'],
        ondelete='RESTRICT'
    )
    op.create_index('ix_item_tenant_id', 'item', ['tenant_id'])

    # 11. Add FK constraint from audit_log.tenant_id to tenant.id (SET NULL on delete)
    op.create_foreign_key(
        'fk_audit_log_tenant_id',
        'audit_log',
        'tenant',
        ['tenant_id'],
        ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:
    # Remove audit_log FK
    op.drop_constraint('fk_audit_log_tenant_id', 'audit_log', type_='foreignkey')

    # Remove item tenant_id
    op.drop_index('ix_item_tenant_id', table_name='item')
    op.drop_constraint('fk_item_tenant_id', 'item', type_='foreignkey')
    op.drop_column('item', 'tenant_id')

    # Restore global email unique constraint
    op.drop_constraint('uq_user_email_tenant', 'user', type_='unique')
    op.create_index('ix_user_email', 'user', ['email'], unique=True)

    # Remove user tenant_id
    op.drop_index('ix_user_tenant_id', table_name='user')
    op.drop_constraint('fk_user_tenant_id', 'user', type_='foreignkey')
    op.drop_column('user', 'tenant_id')

    # Drop tenant table (and default tenant record)
    op.drop_index('ix_tenant_name', table_name='tenant')
    op.drop_index('ix_tenant_slug', table_name='tenant')
    op.drop_table('tenant')
