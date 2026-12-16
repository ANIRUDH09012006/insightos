from __future__ import annotations
import json
from pathlib import Path
def write_report(out:Path,manifest:dict,metrics:dict):
    out.mkdir(parents=True,exist_ok=True); (out/'manifest.json').write_text(json.dumps(manifest,indent=2)); (out/'metrics.json').write_text(json.dumps(metrics,indent=2)); (out/'report.md').write_text('# InsightOS fixture report\n\nThis report contains measured fixture results only.\n')
