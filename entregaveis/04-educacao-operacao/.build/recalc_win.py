import os, subprocess, sys, time, json
from pathlib import Path
from openpyxl import load_workbook

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
appdata = os.environ["APPDATA"]
prof = Path(appdata) / "LibreOffice" / "4"
basic_dir = prof / "user" / "basic" / "Standard"

MACRO = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE script:module PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "module.dtd">
<script:module xmlns:script="http://openoffice.org/2000/script" script:name="Module1" script:language="StarBasic">
    Sub RecalculateAndSave()
      ThisComponent.calculateAll()
      ThisComponent.store()
      ThisComponent.close(True)
    End Sub
</script:module>"""

SCRIPT_XLB = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE library:library PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "library.dtd">
<library:library xmlns:library="http://openoffice.org/2000/library" library:name="Standard" library:readonly="false" library:passwordprotected="false">
 <library:element library:name="Module1"/>
</library:library>"""

# 1) garante perfil do LibreOffice
if not prof.exists():
    subprocess.run([SOFFICE, "--headless", "--terminate_after_init"], capture_output=True, timeout=90)
    time.sleep(3)
basic_dir.mkdir(parents=True, exist_ok=True)
(basic_dir / "Module1.xba").write_text(MACRO, encoding="utf-8")
(basic_dir / "script.xlb").write_text(SCRIPT_XLB, encoding="utf-8")

# 2) roda a macro de recálculo no arquivo
f = str(Path(sys.argv[1]).absolute())
subprocess.run([SOFFICE, "--headless", "--norestore",
    "vnd.sun.star.script:Standard.Module1.RecalculateAndSave?language=Basic&location=application", f],
    capture_output=True, timeout=120)
time.sleep(2)

# 3) relê valores calculados e varre erros
errs = ["#VALUE!", "#DIV/0!", "#REF!", "#NAME?", "#NULL!", "#NUM!", "#N/A"]
wb = load_workbook(f, data_only=True)
found = {}
cached = 0
for sn in wb.sheetnames:
    for row in wb[sn].iter_rows():
        for c in row:
            if isinstance(c.value, str):
                for e in errs:
                    if e in c.value:
                        found.setdefault(e, []).append(f"{sn}!{c.coordinate}")
            if c.value is not None:
                cached += 1
print(json.dumps({
    "status": "errors_found" if found else "success",
    "total_errors": sum(len(v) for v in found.values()),
    "error_summary": found,
    "non_empty_cells_with_cached_values": cached,
}, indent=2, ensure_ascii=False))

# 4) amostra de valores do Dashboard p/ conferência
db = wb["Dashboard"]
print("Amostra Dashboard:",
      "Total=", db["B5"].value, "| EmRisco=", db["B6"].value,
      "| %risco=", db["B8"].value, "| G0=", db["B11"].value)
