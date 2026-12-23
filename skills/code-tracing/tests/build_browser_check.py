"""Build an offline browser check for the trace cases and the viewer regressions."""

import argparse
import json
from pathlib import Path
import re
import sys

from trace_cases import CASES, double_sum
from baseline_case import canonical
from condensed_cases import CONDENSED_CASES
from view_cases import VIEW_CASES
from vpn_cases import vpn_blank, vpn_compact, vpn_nonstr


TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS.parent / "scripts"))
from render_trace import render_trace  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new HTML browser check")
    parser.add_argument("--legacy-vpn", type=Path, help="original viewer HTML to replay with the new template")
    parser.add_argument("--find-endpoints", type=Path, help="find_endpoints trace HTML")
    args = parser.parse_args()
    fixtures = {}
    for fixture in [*CASES, double_sum, vpn_compact, vpn_blank, vpn_nonstr, canonical,
                    *CONDENSED_CASES, *VIEW_CASES]:
        data = fixture()
        if fixture.__name__ == "multiple_files":
            data["steps"][2].update(provenance="observed", evidence="synthetic record")
        fixtures[fixture.__name__] = render_trace(data)
    for name, path in [("vpn_legacy", args.legacy_vpn), ("find_endpoints", args.find_endpoints)]:
        if not path:
            continue
        original = path.read_text(encoding="utf-8")
        match = re.search(r'<script type="application/json" id="trace-data">(.*?)</script>',
                          original, flags=re.DOTALL)
        if not match:
            parser.error("original HTML has no embedded trace data")
        fixtures[name] = render_trace(json.loads(match.group(1)))

    script = (TESTS / "browser_checks.js").read_text(encoding="utf-8")
    encoded = json.dumps(fixtures).replace("<", r"\u003c")
    with args.output.open("x", encoding="utf-8") as output:
        output.write("""<!doctype html><meta charset="utf-8">
<title>Trace viewer checks</title>
<style>
  body { margin: 0; background: #11161c; color: #eff3f7; font: 14px monospace; }
  #results { display: flex; flex-wrap: wrap; gap: 8px; padding: 5px 10px; }
  p { margin: 0; }
  iframe { border: 0; width: 100%; height: 1400px; }
</style>
<div id="results"></div>
<script>
""")
        output.write(f"const fixtures = {encoded};\n{script}\n</script>\n")


if __name__ == "__main__":
    main()
