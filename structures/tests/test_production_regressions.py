import ast
import json
import re
import socket
import subprocess
import sys
import time
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from playwright.sync_api import sync_playwright

import structures


ROOT = Path(__file__).resolve().parents[1]


class ProductionRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(
            [sys.executable, "build_lessons.py"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        cls.lessons = json.loads((ROOT / "public" / "lessons.json").read_text())
        cls.server_socket = socket.socket()
        cls.server_socket.bind(("127.0.0.1", 0))
        cls.port = cls.server_socket.getsockname()[1]
        cls.server_socket.close()
        cls.server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "http.server",
                str(cls.port),
                "--bind",
                "127.0.0.1",
                "--directory",
                str(ROOT / "public"),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        with sync_playwright() as playwright:
            for _ in range(50):
                try:
                    request = playwright.request.new_context()
                    request.get(f"http://127.0.0.1:{cls.port}/lessons.json", timeout=1000)
                    request.dispose()
                    break
                except Exception:
                    time.sleep(0.1)
            else:
                cls.server.terminate()
                raise RuntimeError("The generated site did not start")

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait(timeout=10)

    def test_build_generates_all_lessons_and_matching_examples(self):
        self.assertEqual(len(self.lessons), 29)
        self.assertEqual(sum(len(lesson["steps"]) for lesson in self.lessons), 547)

        for lesson in self.lessons:
            with self.subTest(lesson=lesson["name"]):
                example_count = len(lesson["steps"])
                for field in ("cards", "sources", "web_sources", "memory"):
                    self.assertEqual(len(lesson[field]), example_count, field)

    def test_web_examples_are_valid_python_without_cli_helpers(self):
        for lesson in self.lessons:
            for index, lines in enumerate(lesson["web_sources"]):
                with self.subTest(lesson=lesson["name"], example=index):
                    self.assertTrue(lines)
                    module = ast.parse("\n".join(lines))
                    cli_calls = [
                        node for node in ast.walk(module)
                        if isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Name)
                        and node.func.id == "p"
                    ]
                    self.assertEqual(cli_calls, [])

    def test_all_project_python_files_compile(self):
        python_files = [
            path for path in ROOT.rglob("*.py")
            if ".build-tools" not in path.parts and "__pycache__" not in path.parts
        ]
        self.assertTrue(python_files)
        for path in python_files:
            with self.subTest(path=path.relative_to(ROOT)):
                compile(path.read_text(), str(path), "exec")

    def test_each_demo_runs_independently(self):
        demos = [
            (name, demo) for name, demo in vars(structures).items()
            if name.startswith("demo_") and callable(demo)
        ]
        self.assertTrue(demos)
        for name, demo in demos:
            with self.subTest(demo=name):
                output = StringIO()
                with redirect_stdout(output):
                    demo()
                self.assertTrue(output.getvalue().strip())

    def test_dictionary_views_stay_as_direct_python_calls(self):
        dictionary = next(lesson for lesson in self.lessons if lesson["name"] == "dict")
        for index, method in ((2, "keys"), (3, "values"), (4, "items")):
            with self.subTest(method=method):
                self.assertEqual(
                    dictionary["web_sources"][index],
                    [f"result = d.{method}()", "print(result)"],
                )

    def test_multiple_cli_outputs_map_to_their_own_web_example(self):
        dictionary = next(lesson for lesson in self.lessons if lesson["name"] == "dict")
        self.assertEqual(
            dictionary["web_sources"][8],
            ["d2 = dict(d)", "result = d2.pop('a')", "print(result)"],
        )
        self.assertEqual(
            dictionary["web_sources"][9],
            ["d2 = dict(d)", "result = d2.pop('a')", "result = d2.pop('z', None)", "print(result)"],
        )

    def test_generated_assets_match_production_sources(self):
        for source_name in ("index.html", "append-complexity.html"):
            with self.subTest(asset=source_name):
                self.assertEqual(
                    (ROOT / source_name).read_bytes(),
                    (ROOT / "public" / source_name).read_bytes(),
                )

        page = (ROOT / "index.html").read_text()
        self.assertIn("lesson.web_sources?.[item.key]", page)

    def test_inline_browser_module_parses(self):
        page = (ROOT / "index.html").read_text()
        scripts = re.findall(r'<script type="module">\s*(.*?)\s*</script>', page, re.S)
        self.assertEqual(len(scripts), 1)
        subprocess.run(
            ["node", "--input-type=module", "--check"],
            input=scripts[0],
            check=True,
            text=True,
            capture_output=True,
        )

    def test_cli_examples_still_run(self):
        result = subprocess.run(
            [sys.executable, "structures.py"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertIn("=== set ===", result.stdout)

    def test_dictionary_cli_examples_keep_native_view_output(self):
        result = subprocess.run(
            [sys.executable, "-c", "import structures; structures.demo_dict()"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertIn("dict_keys(['a', 'b'])", result.stdout)

    def test_browser_renders_and_steps_through_every_topic(self):
        page, errors = self.open_browser_page()
        page.wait_for_function("document.querySelectorAll('#topics option').length > 0")
        topic_count = page.locator("#topics option").count()
        self.assertEqual(topic_count, len(self.lessons))

        for index, lesson in enumerate(self.lessons):
            with self.subTest(topic=lesson["name"]):
                page.locator("#topics").select_option(str(index))
                examples = page.locator("nav button")
                self.assertTrue(examples.count())
                represented = 0
                for example_index in range(examples.count()):
                    examples.nth(example_index).click()
                    variants = page.locator("#variants button")
                    variant_count = variants.count() if page.locator("#variants").is_visible() else 0
                    represented += variant_count or 1
                    for variant_index in range(max(variant_count, 1)):
                        if variant_count:
                            variants.nth(variant_index).click()
                        source = page.locator("#source").inner_text()
                        self.assertTrue(source, f"{lesson['name']} example {example_index}")
                        self.assertIsNone(re.search(r"\bp\s*\(", source))
                        page.get_by_role("button", name="Next step").click()
                        page.get_by_role("button", name="Next step").click()
                        self.assertEqual(page.locator("#count").inner_text(), "3 / 3")
                        self.assertTrue(page.get_by_role("button", name="Next step").is_disabled())
                intentionally_hidden = sum(
                    label.strip() == "list afterward" for label, _ in lesson["steps"]
                )
                self.assertEqual(represented, len(lesson["steps"]) - intentionally_hidden)

        self.assertEqual(errors, [])

    def test_dictionary_variants_display_normal_python(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="dict")
        page.get_by_role("button", name="get", exact=True).click()
        page.get_by_role("button", name="missing key").click()
        source = page.locator("#source").inner_text()
        self.assertIn("d.get('z', 0)", source)
        self.assertNotIn("p(", source)
        self.assertEqual(errors, [])

    def test_list_pop_memory_changes_after_execution(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="list")
        page.get_by_role("button", name="pop", exact=True).click()
        for variant, selected, after, returned in (
            ("last item", "30", ["10", "20"], "30"),
            ("index 0", "10", ["20", "30"], "10"),
            ("index 1", "20", ["10", "30"], "20"),
        ):
            with self.subTest(variant=variant):
                page.get_by_role("button", name=variant).click()
                page.get_by_role("button", name="Next step").click()
                self.assertEqual(page.locator("#cells .cell").all_text_contents(), ["10", "20", "30"])
                self.assertEqual(page.locator("#cells .fresh").all_text_contents(), [selected])
                self.assertTrue(page.locator("#secondary-memory").is_hidden())
                self.assertTrue(page.locator("#result").is_hidden())

                page.get_by_role("button", name="Next step").click()
                self.assertEqual(page.locator("#cells .cell").all_text_contents(), after)
                self.assertEqual(page.locator("#secondary-cells").inner_text(), returned)
                self.assertEqual(page.locator("#result").inner_text(), f"pop returned {returned}")

        page.get_by_role("button", name="invalid index").click()
        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), ["10", "20", "30"])
        self.assertEqual(page.locator("#cells .fresh").count(), 0)
        self.assertTrue(page.locator("#secondary-memory").is_hidden())
        self.assertTrue(page.locator("#result").is_hidden())
        self.assertEqual(
            page.locator("#source > *").all_text_contents(),
            ["a = [10, 20, 30]", "try:", "    a.pop(4)", "except IndexError as error:", "    print(type(error).__name__)"],
        )
        self.assertIn("a.pop(4)", page.locator("#source mark").inner_text())

        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), ["10", "20", "30"])
        self.assertEqual(page.locator("#result").inner_text(), "IndexError")
        self.assertIn("print(type(error).__name__)", page.locator("#source mark").inner_text())
        self.assertEqual(page.locator("#source mark").count(), 1)
        self.assertEqual(errors, [])

    def test_list_remove_highlights_first_match_before_removing_it(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="list")
        page.get_by_role("button", name="remove", exact=True).click()
        page.get_by_role("button", name="first match", exact=True).click()
        page.get_by_role("button", name="Next step").click()

        self.assertEqual(page.locator("#cells .cell").all_text_contents(), ["10", "20", "30", "20"])
        self.assertEqual(page.locator("#cells .fresh").all_text_contents(), ["20"])
        self.assertEqual(page.locator("#cells .fresh").get_attribute("data-index"), "1")
        self.assertTrue(page.locator("#result").is_hidden())

        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), ["10", "30", "20"])
        self.assertEqual(page.locator("#cells .fresh").count(), 0)
        self.assertEqual(errors, [])

    def test_list_remove_value_error_only_appears_after_except_executes(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="list")
        page.get_by_role("button", name="remove", exact=True).click()
        page.get_by_role("button", name="missing value (ValueError)", exact=True).click()

        original = ["10", "20", "30", "20"]
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), original)
        self.assertTrue(page.locator("#result").is_hidden())

        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), original)
        self.assertTrue(page.locator("#cells .fresh").is_hidden())
        self.assertTrue(page.locator("#result").is_hidden())
        self.assertIn("a.remove(40)", page.locator("#source mark").inner_text())

        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), original)
        self.assertEqual(page.locator("#result").inner_text(), "ValueError")
        self.assertIn("print(type(error).__name__)", page.locator("#source mark").inner_text())
        self.assertEqual(errors, [])

    def test_list_sort_reverse_variants_use_compact_stable_values(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="list")
        page.get_by_role("button", name="sort reverse", exact=True).click()

        for variant, expected in (
            ("reverse=True", ["'bb'", "'cc'", "'a'"]),
            ("reverse=False", ["'a'", "'bb'", "'cc'"]),
        ):
            with self.subTest(variant=variant):
                page.get_by_role("button", name=variant, exact=True).click()
                page.get_by_role("button", name="Next step").click()
                page.get_by_role("button", name="Next step").click()
                self.assertEqual(page.locator("#cells .cell").all_text_contents(), expected)
                self.assertIn('"cc"', page.locator("#source").inner_text())

        self.assertEqual(errors, [])

    def test_slice_copy_keeps_original_and_copy_in_memory_through_result(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="slices [start:stop:step]")
        page.get_by_role("button", name=re.compile(r"a\[:\] makes a copy")).click()

        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), ["10", "20", "30", "40", "50"])
        self.assertEqual(page.locator("#secondary-memory-name").inner_text(), "b")
        self.assertEqual(page.locator("#secondary-cells .cell").all_text_contents(), ["99", "20", "30", "40", "50"])

        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#primary-memory-name").inner_text(), "a, result")
        self.assertEqual(page.locator("#cells .cell").all_text_contents(), ["10", "20", "30", "40", "50"])
        self.assertEqual(page.locator("#secondary-memory-name").inner_text(), "b")
        self.assertEqual(page.locator("#secondary-cells .cell").all_text_contents(), ["99", "20", "30", "40", "50"])
        self.assertEqual(errors, [])

    def test_matrix_first_column_is_centered_in_memory_cell(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="slices [start:stop:step]")
        page.get_by_role("button", name="matrix first column", exact=True).click()
        page.get_by_role("button", name="Next step").click()

        matrix_row = page.locator("#cells .matrix-row").first
        self.assertEqual(matrix_row.evaluate("(element) => getComputedStyle(element).display"), "grid")
        self.assertEqual(matrix_row.evaluate("(element) => getComputedStyle(element).justifyItems"), "center")
        self.assertEqual(
            matrix_row.evaluate("(element) => getComputedStyle(element).gridTemplateColumns.split(' ').length"),
            3,
        )
        self.assertEqual(errors, [])

    def test_deque_slice_error_example_preserves_python_indentation(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="slices [start:stop:step]")
        page.get_by_role("button", name="deque[1:3] raises", exact=True).click()
        page.get_by_role("button", name="Next step").click()

        self.assertEqual(
            page.locator("#source > *").all_text_contents(),
            [
                "from collections import deque",
                "d = deque([10, 20, 30, 40, 50])",
                "try:",
                "    result = d[1:3]",
                "except TypeError as error:",
                "    result = type(error).__name__",
                "print(result)",
            ],
        )
        self.assertIn("result = d[1:3]", page.locator("#source mark").inner_text())
        self.assertEqual(errors, [])

    def test_tuple_unpacking_shows_separate_x_and_y_memory_blocks(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(label="tuple")
        page.get_by_role("button", name=re.compile(r"x, y = \[10, 20\]")).click()

        page.get_by_role("button", name="Next step").click()
        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#primary-memory-name").inner_text(), "x")
        self.assertEqual(page.locator("#cells .tile").all_text_contents(), ["10"])
        self.assertEqual(page.locator("#secondary-memory-name").inner_text(), "y")
        self.assertEqual(page.locator("#secondary-cells .tile").all_text_contents(), ["20"])
        self.assertEqual(page.locator("#secondary-cells .tile.active").count(), 1)
        self.assertNotIn("unpack", page.locator("#stage").inner_text().lower())
        self.assertNotIn("unpack", page.locator("#heading").inner_text().lower())
        self.assertNotIn("unpack", page.locator("nav").inner_text().lower())
        self.assertEqual(errors, [])

    def test_next_section_loads_slice_and_highlights_selection(self):
        page, errors = self.open_browser_page()
        page.get_by_role("button", name="Next section →").click()
        self.assertEqual(page.locator("#topics").input_value(), "1")
        page.get_by_role("button", name="a[2:]", exact=True).click()
        self.assertIn("result = a[2:]", page.locator("#source").inner_text())
        page.get_by_role("button", name="Next step").click()
        self.assertGreater(page.locator("#cells .fresh").count(), 0)
        self.assertEqual(errors, [])

    def test_next_section_is_disabled_on_last_topic(self):
        page, errors = self.open_browser_page()
        page.locator("#topics").select_option(str(len(self.lessons) - 1))
        self.assertTrue(page.get_by_role("button", name="Next section →").is_disabled())
        self.assertEqual(errors, [])

    def test_mobile_layout_keeps_navigation_available(self):
        page, errors = self.open_browser_page(viewport={"width": 390, "height": 844})
        for selector in ("#topics", "#controls", "#next-section"):
            self.assertTrue(page.locator(selector).is_visible(), selector)
        page.get_by_role("button", name="Next step").click()
        self.assertEqual(page.locator("#count").inner_text(), "2 / 3")
        self.assertEqual(errors, [])

    def open_browser_page(self, viewport=None):
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport=viewport)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on(
            "console",
            lambda message: errors.append(message.text) if message.type == "error" else None,
        )
        page.goto(f"http://127.0.0.1:{self.port}/", wait_until="networkidle")
        self.addCleanup(playwright.stop)
        self.addCleanup(browser.close)
        return page, errors


if __name__ == "__main__":
    unittest.main()
