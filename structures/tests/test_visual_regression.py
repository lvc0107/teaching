import json
import os
import re
import socket
import subprocess
import sys
import time
import unittest
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BASELINES = ROOT / "tests" / "visual_baselines"
ACTUALS = ROOT / "tests" / "visual_failures"
UPDATE_BASELINES = os.environ.get("UPDATE_VISUAL_BASELINES") == "1"
MAX_DIFFERING_PIXEL_RATIO = 0.0015
CHANNEL_DIFFERENCE_THRESHOLD = 24


class VisualRegressionTests(unittest.TestCase):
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
        with socket.socket() as server_socket:
            server_socket.bind(("127.0.0.1", 0))
            cls.port = server_socket.getsockname()[1]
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
        for _ in range(50):
            try:
                subprocess.run(
                    [
                        sys.executable,
                        "-c",
                        "from urllib.request import urlopen; urlopen("
                        f"'http://127.0.0.1:{cls.port}/lessons.json', timeout=1).close()",
                    ],
                    check=True,
                    capture_output=True,
                    timeout=2,
                )
                break
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                time.sleep(0.1)
        else:
            cls.server.terminate()
            raise RuntimeError("The generated site did not start")

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait(timeout=10)

    @unittest.skipUnless(
        os.environ.get("RUN_VISUAL_TESTS") == "1",
        "run screenshot baselines in the pinned Linux Playwright container",
    )
    def test_visual_baselines(self):
        BASELINES.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            try:
                page = self.new_page(browser)
                page.goto(f"http://127.0.0.1:{self.port}/", wait_until="networkidle")
                page.wait_for_function("document.querySelectorAll('#topics option').length > 0")

                for index, lesson in enumerate(self.lessons):
                    with self.subTest(state=f"topic-{index}"):
                        page.locator("#topics").select_option(str(index))
                        prefix = f"topic-{index:02d}-{self.slug(lesson['name'])}"
                        self.capture(page, prefix)
                        page.get_by_role("button", name="Next step").click()
                        self.capture(page, f"{prefix}-execution")
                        page.get_by_role("button", name="Next step").click()
                        self.capture(page, f"{prefix}-result")

                page.locator("#topics").select_option(label="slices [start:stop:step]")
                page.get_by_role("button", name="a[2:]", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "slice-execution")

                page.get_by_role("button", name=re.compile(r"a\[:\] makes a copy")).click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "slice-copy-execution")
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "slice-copy-result")

                page.get_by_role("button", name="matrix first column", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "matrix-first-column-execution")

                page.get_by_role("button", name="deque[1:3] raises", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "deque-slice-error-execution")

                page.locator("#topics").select_option(label="tuple")
                page.get_by_role("button", name=re.compile(r"x, y = \[10, 20\]")).click()
                page.get_by_role("button", name="Next step").click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "tuple-unpack-result")

                page.locator("#topics").select_option(label="dict")
                page.get_by_role("button", name="get", exact=True).click()
                page.get_by_role("button", name="missing key").click()
                self.capture(page, "dict-missing-key")

                page.locator("#topics").select_option(label="list")
                page.get_by_role("button", name="copy", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-copy-execution")

                page.get_by_role("button", name="pop", exact=True).click()
                page.get_by_role("button", name="last item").click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-pop-execution")
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-pop-result")

                page.get_by_role("button", name="invalid index").click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-pop-index-error-execution")
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-pop-index-error-result")

                page.get_by_role("button", name="remove", exact=True).click()
                page.get_by_role("button", name="first match", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-remove-first-match-execution")
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-remove-first-match-result")

                page.get_by_role("button", name="missing value (ValueError)", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-remove-value-error-execution")
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-remove-value-error-result")

                page.get_by_role("button", name="sort reverse", exact=True).click()
                page.get_by_role("button", name="reverse=True", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-sort-reverse-true-result")
                page.get_by_role("button", name="reverse=False", exact=True).click()
                page.get_by_role("button", name="Next step").click()
                page.get_by_role("button", name="Next step").click()
                self.capture(page, "list-sort-reverse-false-result")

                mobile = self.new_page(browser, viewport={"width": 390, "height": 844})
                mobile.goto(f"http://127.0.0.1:{self.port}/", wait_until="networkidle")
                mobile.wait_for_function("document.querySelectorAll('#topics option').length > 0")
                self.capture(mobile, "mobile-list")

                complexity = self.new_page(browser)
                complexity.goto(
                    f"http://127.0.0.1:{self.port}/append-complexity.html",
                    wait_until="networkidle",
                )
                self.capture(complexity, "append-complexity")
            finally:
                browser.close()

    def new_page(self, browser, viewport=None):
        page = browser.new_page(
            viewport=viewport or {"width": 1440, "height": 1000},
            device_scale_factor=1,
            color_scheme="light",
            reduced_motion="reduce",
        )
        return page

    def capture(self, page, name):
        page.evaluate("document.activeElement?.blur()")
        page.evaluate("document.fonts.ready")
        actual = page.screenshot(full_page=True, animations="disabled")
        baseline_path = BASELINES / f"{name}.png"
        if UPDATE_BASELINES:
            baseline_path.write_bytes(actual)
            return
        self.assertTrue(
            baseline_path.exists(),
            f"Missing visual baseline {baseline_path}; review and update baselines intentionally.",
        )
        with Image.open(baseline_path) as expected_image, Image.open(BytesIO(actual)) as actual_image:
            expected = expected_image.convert("RGBA")
            current = actual_image.convert("RGBA")
            actual_path = ACTUALS / f"{name}.png"
            if current.size != expected.size:
                self.save_actual(actual_path, actual)
                self.fail(
                    f"{name} screenshot dimensions changed: expected {expected.size}, "
                    f"got {current.size}; actual saved to {actual_path}"
                )
            difference = ImageChops.difference(expected, current).convert("RGB")
            red, green, blue = difference.split()
            changed = ImageChops.lighter(ImageChops.lighter(red, green), blue)
            changed = changed.point(
                lambda value: 255 if value > CHANNEL_DIFFERENCE_THRESHOLD else 0
            )
            histogram = changed.histogram()
            ratio = (changed.width * changed.height - histogram[0]) / (
                changed.width * changed.height
            )
        if ratio > MAX_DIFFERING_PIXEL_RATIO:
            self.save_actual(actual_path, actual)
            self.fail(
                f"{name} differs in {ratio:.2%} of pixels "
                f"(limit {MAX_DIFFERING_PIXEL_RATIO:.2%}); actual saved to {actual_path}"
            )

    @staticmethod
    def save_actual(path, screenshot):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(screenshot)

    @staticmethod
    def slug(value):
        return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


if __name__ == "__main__":
    unittest.main()
