"""Migration definitions registry — Step 26 (updated from Step 25)."""
from sovereign_backend.database.migration_definitions.v0001_initial import MIGRATION_V0001
from sovereign_backend.database.migration_definitions.v0002_user_profile_preferences import MIGRATION_V0002

ALL_MIGRATIONS = [MIGRATION_V0001, MIGRATION_V0002]
