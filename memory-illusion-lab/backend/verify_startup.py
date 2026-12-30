"""Quick startup verification script."""
import sys, os
sys.path.insert(0, '.')
os.environ['DATABASE_URL'] = 'sqlite:///./test_startup.db'

from app.core.config import get_settings
s = get_settings()
print('Config OK:', s.app_name, s.app_version)
print('Artifacts dir exists:', __import__('pathlib').Path(s.ml_artifacts_dir).exists())

from app.database.connection import create_all_tables, check_connection
create_all_tables()
ok = check_connection()
print('Database OK:', ok)

from app.services.model_service import preload_all_models
status = preload_all_models()
for k, v in status.items():
    label = 'OK  ' if v else 'FAIL'
    print(f'  [{label}] {k}')

loaded = sum(1 for v in status.values() if v)
print(f'\n{loaded}/{len(status)} components loaded successfully.')
