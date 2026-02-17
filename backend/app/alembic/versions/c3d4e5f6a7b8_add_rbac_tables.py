"""Add RBAC tables and seed default roles

Revision ID: c3d4e5f6a7b8
Revises: b2c3d4e5f6a7
Create Date: 2026-02-17

This migration:
1. Creates the role table (tenant-scoped)
2. Creates the role_permission table (association table)
3. Adds role_id column to user table (nullable)
4. Seeds default roles for the default tenant (Admin, Factory Supervisor, QC Inspector, Color Lab Technician, Production Planner)
5. Seeds default permissions for each role
6. Assigns existing superuser to the Admin role

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c3d4e5f6a7b8'
down_revision = 'b2c3d4e5f6a7'
branch_labels = None
depends_on = None

# Default tenant UUID (from Story 1.2)
DEFAULT_TENANT_ID = '00000000-0000-0000-0000-000000000001'

# Module names for permissions
MODULES = ['color_lab', 'quality_control', 'delay_predictor', 'dashboard', 'alerts']

# Default roles with their permission matrices
DEFAULT_ROLES = {
    'Admin': {
        'description': 'Full system access - can manage users, configure roles, and access all modules',
        'permissions': ['color_lab', 'quality_control', 'delay_predictor', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'Factory Supervisor': {
        'description': 'Supervisory access to all operational modules',
        'permissions': ['color_lab', 'quality_control', 'delay_predictor', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'QC Inspector': {
        'description': 'Quality Control specialist - QC module and dashboard access',
        'permissions': ['quality_control', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'Color Lab Technician': {
        'description': 'Color Lab specialist - Color Lab module and dashboard access',
        'permissions': ['color_lab', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'Production Planner': {
        'description': 'Production planning specialist - Delay Predictor and dashboard access',
        'permissions': ['delay_predictor', 'dashboard', 'alerts'],
        'is_default': True,
    },
}


def upgrade() -> None:
    # 1. Create role table
    op.create_table(
        'role',
        sa.Column('id', sa.Uuid(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', sa.Uuid(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('is_default', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('tenant_id', 'name', name='uq_role_tenant_name'),
    )
    op.create_index('ix_role_tenant_id', 'role', ['tenant_id'])
    op.create_index('ix_role_name', 'role', ['name'])

    # 2. Create role_permission table
    op.create_table(
        'role_permission',
        sa.Column('id', sa.Uuid(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('role_id', sa.Uuid(), nullable=False),
        sa.Column('module_name', sa.String(length=50), nullable=False),
        sa.Column('has_access', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['role_id'], ['role.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('role_id', 'module_name', name='uq_roleperm_role_module'),
    )
    op.create_index('ix_role_permission_role_id', 'role_permission', ['role_id'])

    # 3. Add role_id column to user table (nullable for backward compatibility)
    op.add_column('user', sa.Column('role_id', sa.Uuid(), nullable=True))
    op.create_foreign_key(
        'fk_user_role_id',
        'user',
        'role',
        ['role_id'],
        ['id'],
        ondelete='SET NULL'
    )
    op.create_index('ix_user_role_id', 'user', ['role_id'])

    # 4. Seed default roles for the default tenant
    connection = op.get_bind()

    for role_name, role_data in DEFAULT_ROLES.items():
        # Insert role
        result = connection.execute(
            sa.text("""
                INSERT INTO role (tenant_id, name, description, is_default, created_at, updated_at)
                VALUES (:tenant_id, :name, :description, :is_default, now(), now())
                RETURNING id
            """),
            {
                'tenant_id': DEFAULT_TENANT_ID,
                'name': role_name,
                'description': role_data['description'],
                'is_default': role_data['is_default'],
            }
        )
        role_id = result.fetchone()[0]

        # Insert permissions for this role
        for module in MODULES:
            has_access = module in role_data['permissions']
            connection.execute(
                sa.text("""
                    INSERT INTO role_permission (role_id, module_name, has_access)
                    VALUES (:role_id, :module_name, :has_access)
                """),
                {
                    'role_id': role_id,
                    'module_name': module,
                    'has_access': has_access,
                }
            )

    # 5. Assign existing superuser to the Admin role
    # Find the Admin role ID
    admin_role_result = connection.execute(
        sa.text("""
            SELECT id FROM role
            WHERE tenant_id = :tenant_id AND name = 'Admin'
        """),
        {'tenant_id': DEFAULT_TENANT_ID}
    )
    admin_role_id = admin_role_result.fetchone()[0]

    # Assign superuser to Admin role
    connection.execute(
        sa.text("""
            UPDATE "user"
            SET role_id = :role_id
            WHERE is_superuser = true AND tenant_id = :tenant_id
        """),
        {
            'role_id': admin_role_id,
            'tenant_id': DEFAULT_TENANT_ID,
        }
    )


def downgrade() -> None:
    # Remove user.role_id
    op.drop_index('ix_user_role_id', table_name='user')
    op.drop_constraint('fk_user_role_id', 'user', type_='foreignkey')
    op.drop_column('user', 'role_id')

    # Drop role_permission table
    op.drop_index('ix_role_permission_role_id', table_name='role_permission')
    op.drop_table('role_permission')

    # Drop role table
    op.drop_index('ix_role_name', table_name='role')
    op.drop_index('ix_role_tenant_id', table_name='role')
    op.drop_table('role')
