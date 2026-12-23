import base64
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from condensed_cases import (
    CONDENSED_CASES, combined_calls, direct_error, repeated_calls, repeated_passes, separate_handoffs,
)
from trace_cases import CASES, multiple_files, nested, simple
from view_cases import VIEW_CASES, loop_view, object_view
from vpn_cases import RETURN_SITE, vpn_blank, vpn_compact, vpn_nonstr


RENDERER = Path(__file__).resolve().parents[1] / "scripts" / "render_trace.py"
TITLE_ICON = RENDERER.parents[1] / "assets" / "python-logo-only.svg"
MARKER = '<script type="application/json" id="trace-data">'


class RendererTests(unittest.TestCase):
    def run_trace(self, trace, *, existing_output=None):
        with tempfile.TemporaryDirectory() as temporary:
            input_path = Path(temporary) / "case.json"
            output_path = Path(temporary) / "case.html"
            input_path.write_text(json.dumps(trace), encoding="utf-8")
            if existing_output is not None:
                output_path.write_text(existing_output, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(RENDERER), str(input_path), str(output_path)],
                text=True, capture_output=True, check=False,
            )
            output = output_path.read_text(encoding="utf-8") if output_path.exists() else None
        return result, output

    def test_renders_standalone_html_with_exact_source_and_data(self):
        trace = basic_trace()
        result, output = self.run_trace(trace)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Execution Diagram", output)
        self.assertIn('id="step-title">Current Step</h2>', output)
        self.assertNotIn("<script src=", output)
        self.assertEqual(embedded_trace(output), trace)

    def test_embeds_the_title_icon_in_the_report(self):
        result, output = self.run_trace(basic_trace())
        self.assertEqual(result.returncode, 0, result.stderr)
        title = re.search(
            r'<h1><img src="data:image/svg\+xml;base64,([^"]+)" alt="">Python Code Trace</h1>', output,
        )
        self.assertIsNotNone(title, "expected an embedded icon before the title")
        self.assertEqual(base64.b64decode(title.group(1), validate=True), TITLE_ICON.read_bytes())
        self.assertEqual(output.count("<img "), 1)

    def test_six_trace_shapes_round_trip_via_cli(self):
        expected = [
            (5, "7", [10]),
            (12, "14", [9]),
            (14, "5", [8]),
            (5, "None", [9]),
            (9, "0", [11]),
            (4, "12", [14]),
        ]
        for fixture, (count, answer, final_lines) in zip(CASES, expected):
            with self.subTest(fixture=fixture.__name__):
                result, output = self.run_trace(fixture())
                self.assertEqual(result.returncode, 0, result.stderr)
                data = embedded_trace(output)
                self.assertEqual(data, fixture())
                self.assertEqual(len(data["steps"]), count)
                self.assertEqual(data["steps"][-1]["locals"]["answer"], answer)
                self.assertEqual([data["steps"][-1]["location"]["line"]], final_lines)

    def test_rejects_bad_reference_and_does_not_create_output(self):
        data = multiple_files()
        data["steps"][1]["location"]["line"] = 14
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("steps[1].location.line: unknown source line", result.stderr)
        self.assertIsNone(output)

    def test_rejects_return_to_a_noncaller(self):
        data = nested()
        data["steps"][4]["transfer"]["to"] = "m"
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("steps[4].transfer.to: expected the waiting caller", result.stderr)
        self.assertIsNone(output)

    def test_identical_receivers_on_one_line_need_distinct_columns(self):
        data = nested()
        first = data["steps"][4]["transfer"]["location"]
        second = data["steps"][8]["transfer"]["location"]
        self.assertEqual(first["expression"], second["expression"])
        self.assertEqual(first["line"], second["line"])
        self.assertEqual((first["column"], second["column"]), (13, 25))
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(embedded_trace(output), data)

        del second["column"]
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("column is required for a repeated receiving expression", result.stderr)
        self.assertIsNone(output)

    def test_rejects_column_that_does_not_point_to_the_expression(self):
        data = nested()
        data["steps"][4]["transfer"]["location"]["column"] = 14
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("column does not point to the expression", result.stderr)
        self.assertIsNone(output)

    def test_rejects_reused_invocation_after_return(self):
        data = nested()
        data["steps"][7]["stack"][-1] = "a1"
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("steps[7].stack: retired invocation ID reused", result.stderr)
        self.assertIsNone(output)

    def test_requires_evidence_for_an_observed_event(self):
        data = simple()
        data["steps"][2]["provenance"] = "observed"
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("steps[2].evidence", result.stderr)
        self.assertIsNone(output)
        data["steps"][2]["evidence"] = "Synthetic fixture log, event 3"
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(embedded_trace(output)["steps"][2], data["steps"][2])

    def test_escapes_embedded_source_and_values(self):
        data = basic_trace()
        payload = '</sCrIpT><script>window.unexpected = true</script> & café'
        data["files"]["maths.py"]["5"] = "# " + payload
        data["steps"][0]["locals"]["result"] = {"unknown": payload}
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(payload, output)
        self.assertEqual(embedded_trace(output), data)

    def test_existing_output_is_preserved(self):
        result, output = self.run_trace(basic_trace(), existing_output="keep this file")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Cannot render trace", result.stderr)
        self.assertEqual(output, "keep this file")

    def test_indexes_complete_functions_without_changing_source(self):
        data = simple()
        data["files"]["main.py"]["1"] = "def unused():"
        data["files"]["main.py"]["2"] = "    pass"
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        context = output.split('id="source-context">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(context), {"main.py": [[1, 2], [5, 7]]})
        self.assertEqual(embedded_trace(output), data)

    def test_rejects_a_missing_receiving_binding(self):
        data = simple()
        data["steps"][-1]["receivedBy"] = {"group": "locals", "name": "missing"}
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("steps[4].receivedBy.name", result.stderr)
        self.assertIsNone(output)

    def test_vpn_summary_preserves_each_field_and_the_caller_return(self):
        trace = vpn_compact()
        result, output = self.run_trace(trace)
        self.assertEqual(result.returncode, 0, result.stderr)
        steps = embedded_trace(output)["steps"]
        summary = next(step for step in steps if "iterations" in step)
        self.assertEqual(
            [(row["iteration"], row["item"], row["value"]) for row in summary["iterations"]],
            [(2, "client", "'Example Client'"), (3, "gateway", "'gateway.example'"),
             (4, "status", "'active'")],
        )
        self.assertEqual(summary["locals"]["field"], "'status'")
        self.assertEqual(summary["locals"]["value"], "'active'")
        returned, resumed = steps[-2:]
        self.assertEqual(returned["transfer"]["location"], RETURN_SITE)
        self.assertEqual(returned["transfer"]["value"], "None")
        self.assertEqual(resumed["kind"], "resume")
        self.assertEqual(resumed["location"]["line"], 22)

    def test_vpn_changed_outcomes_stay_expanded(self):
        for fixture, expected_line, must_strip in [(vpn_blank, 14, True), (vpn_nonstr, 12, False)]:
            with self.subTest(fixture=fixture.__name__):
                result, output = self.run_trace(fixture())
                self.assertEqual(result.returncode, 0, result.stderr)
                steps = embedded_trace(output)["steps"]
                changed = [step for step in steps if step.get("locals", {}).get("field") == "'client'"]
                self.assertTrue(changed)
                self.assertTrue(all("iterations" not in step for step in steps))
                self.assertEqual(any(
                    ".strip()" in step.get("condition", {}).get("evaluated", "") for step in changed
                ), must_strip)
                self.assertEqual(steps[-2]["location"]["line"], expected_line)
                self.assertEqual(steps[-1]["transfer"]["outcome"], "unhandled")

    def test_invalid_optional_metadata_is_rejected(self):
        edits = [
            ("arguments", lambda steps: steps[0]["transfer"].update(arguments=[{"label": "batch"}])),
            ("condition.result", lambda steps: steps[2]["condition"].update(result="false")),
            ("display.detail", lambda steps: steps[1]["parameters"]["batch"]["display"].pop("detail")),
            ("iterations[1]", lambda steps: steps[9]["iterations"][1].update(iteration=10)),
        ]
        for error_path, edit in edits:
            with self.subTest(error_path=error_path):
                data = vpn_compact()
                edit(data["steps"])
                result, output = self.run_trace(data)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(error_path, result.stderr)
                self.assertIsNone(output)

    def test_condensed_shapes_round_trip_via_cli(self):
        for fixture in CONDENSED_CASES:
            with self.subTest(fixture=fixture.__name__):
                result, output = self.run_trace(fixture())
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(embedded_trace(output), fixture())

    def test_view_data_round_trips_via_cli(self):
        for fixture in VIEW_CASES:
            with self.subTest(fixture=fixture.__name__):
                result, output = self.run_trace(fixture())
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(embedded_trace(output), fixture())

    def test_invalid_view_data_is_rejected(self):
        def first_object(data):
            return data["steps"][0]["locals"]["fw1"]

        edits = [
            (object_view, "view", lambda data: data.update(view="table")),
            (object_view, "type and attributes", lambda data: first_object(data).pop("type")),
            (object_view, "object ID for attributes", lambda data: (
                first_object(data).pop("object"), first_object(data).pop("state"),
                first_object(data).update(display={"summary": "Firewall", "detail": "Firewall"}))),
            (object_view, "attributes.connected", lambda data: first_object(data)["attributes"].update(connected=True)),
            (loop_view, "loopColumns.Pass", lambda data: data["loopColumns"].update(Pass=list("abcde"))),
            (loop_view, "duplicate column", lambda data: data["loopColumns"].update(Pass=["n", "n"])),
            (loop_view, "unknown loop column", lambda data: data["steps"][1]["loops"][0]["cells"].update(m="1")),
            (loop_view, "iterations[0].cells.n", lambda data: data["steps"][4]["iterations"][0]["cells"].update(n=3)),
        ]
        for fixture, error, edit in edits:
            with self.subTest(error=error):
                data = fixture()
                edit(data)
                result, output = self.run_trace(data)
                self.assertEqual(result.returncode, 1)
                self.assertIn(error, result.stderr)
                self.assertIsNone(output)

    def test_combined_handoffs_keep_every_binding(self):
        steps = combined_calls()["steps"]
        self.assertEqual([step["kind"] for step in steps],
                         ["call", "call", "step", "resume", "return", "resume"])
        self.assertEqual(steps[1]["parameters"], {"a": "3", "b": "4"})
        self.assertEqual(steps[2]["parameters"], {"a": "3", "b": "4"})
        self.assertEqual(steps[3]["locals"], {"subtotal": "7"})

    def test_condensed_calls_keep_objects_separate(self):
        steps = repeated_calls()["steps"]
        created, changed = steps[4], steps[-1]
        for step in (created, changed):
            self.assertEqual(step["kind"], "step")
            self.assertNotIn("transfer", step)
            self.assertNotEqual(step["locals"]["fw1"]["object"], step["locals"]["fw2"]["object"])
        self.assertEqual(steps[6]["parameters"]["self"]["object"], changed["locals"]["fw1"]["object"])
        self.assertEqual(steps[7]["locals"]["fw2"]["state"], "connected=False")
        self.assertEqual(changed["locals"]["fw2"]["state"], "connected=True")

    def test_condensed_passes_keep_each_outcome(self):
        summary = next(step for step in repeated_passes()["steps"] if "iterations" in step)
        self.assertEqual([row["iteration"] for row in summary["iterations"]], [3, 4, 5])
        self.assertIn("False", summary["iterations"][1]["outcome"])

    def test_summary_cannot_replace_the_first_pass(self):
        data = repeated_passes()
        summary = next(step for step in data["steps"] if "iterations" in step)
        for index, row in enumerate(summary["iterations"], start=1):
            row["iteration"] = index
        summary["loops"][0]["iteration"] = 3
        result, output = self.run_trace(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("summaries follow the first iteration", result.stderr)
        self.assertIsNone(output)

    def test_error_can_leave_several_frames_in_one_step(self):
        steps = direct_error()["steps"]
        raised = next(step for step in steps if step["kind"] == "raise")
        self.assertEqual((raised["stack"], raised["transfer"]["to"]), (["m", "l", "c"], "m"))
        self.assertNotIn("unwind", [step["kind"] for step in steps])

    def test_less_obvious_handoffs_stay_separate(self):
        steps = separate_handoffs()["steps"]
        self.assertEqual([step["kind"] for step in steps],
                         ["step", "call", "entry", "step", "step", "return", "resume"])
        self.assertEqual(steps[2]["parameters"]["retries"], "3")


def embedded_trace(output):
    return json.loads(output.split(MARKER, 1)[1].split("</script>", 1)[0])


def basic_trace():
    return {
        "version": 1,
        "title": "add(3, 4)",
        "files": {"maths.py": {"5": "result = add(3, 4)"}},
        "frames": {"module": {"name": "<module>"}},
        "steps": [{
            "kind": "result",
            "title": "Read the result",
            "explanation": "The sum is 7.",
            "location": {"file": "maths.py", "line": 5},
            "stack": ["module"],
            "locals": {"result": "7"},
            "provenance": "inferred",
        }],
    }


if __name__ == "__main__":
    unittest.main()
