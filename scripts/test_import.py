import importlib,traceback

try:
    importlib.import_module('backend.main')
    print('IMPORTED')
except Exception:
    traceback.print_exc()
