import importlib, sys
print("python", sys.version.split()[0])
for m in ["pandas", "numpy", "scipy", "statsmodels", "matplotlib", "docx", "openpyxl", "pypdf"]:
    try: print(m, getattr(importlib.import_module(m), "__version__", "ok"))
    except Exception as e: print(m, "missing", e)
