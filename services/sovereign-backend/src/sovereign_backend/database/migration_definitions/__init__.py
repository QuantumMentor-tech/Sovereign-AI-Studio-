"""Migration definitions registry — Step 29 (updated)."""
from sovereign_backend.database.migration_definitions.v0001_initial import MIGRATION_V0001
from sovereign_backend.database.migration_definitions.v0002_user_profile_preferences import MIGRATION_V0002
from sovereign_backend.database.migration_definitions.v0003_projects_workspaces import MIGRATION_V0003
from sovereign_backend.database.migration_definitions.v0004_asset_registry import MIGRATION_V0004
from sovereign_backend.database.migration_definitions.v0005_migration_governance import MIGRATION_V0005

ALL_MIGRATIONS = [MIGRATION_V0001, MIGRATION_V0002, MIGRATION_V0003, MIGRATION_V0004, MIGRATION_V0005]
