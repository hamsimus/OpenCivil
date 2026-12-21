# SPDX-License-Identifier: GPL-3.0-only
"""Browser acceptance smoke test using an isolated, fabricated workspace."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.request import urlopen

from playwright.sync_api import sync_playwright, expect


class StudioBrowser(unittest.TestCase):
    def test_project_price_and_estimate_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                port = listener.getsockname()[1]
            url = f"http://127.0.0.1:{port}"
            env = dict(os.environ, OPENCIVIL_DB=str(Path(tmp) / "demo.sqlite"))
            server = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "api:app", "--host", "127.0.0.1", "--port", str(port)],
                env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                for _ in range(100):
                    try:
                        with urlopen(url + "/api/health", timeout=1):
                            break
                    except OSError:
                        if server.poll() is not None:
                            self.fail("Local server exited")
                        time.sleep(0.1)
                else:
                    self.fail("Local server did not start")
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=True, executable_path=os.getenv("CHROMIUM_PATH"))
                    page = browser.new_page()
                    page.goto(url)
                    expect(page.locator("#status")).to_contain_text("Başlamak")
                    page.locator("#project-form [name=name]").fill("Synthetic road")
                    page.locator("#project-form button").click()
                    expect(page.locator("#status")).to_contain_text("Yeni proje kaydedildi")
                    page.locator("#item-form [name=code]").fill("DEMO-01")
                    page.locator("#item-form [name=description]").fill("Sample excavation")
                    page.locator("#item-form [name=unit]").fill("m3")
                    page.locator("#item-form button").click()
                    expect(page.locator("#status")).to_contain_text("Poz eklendi")
                    page.locator("#price-form [name=amount]").fill("12,345678")
                    page.locator("#price-form [name=source]").fill("Synthetic source")
                    page.locator("#price-form button").click()
                    expect(page.locator("#status")).to_contain_text("Yeni fiyat versiyonu kaydedildi")
                    page.locator("nav [data-page=estimate]").click()
                    page.locator("#estimate-form [name=name]").fill("Baseline")
                    page.locator("#estimate-form button").click()
                    expect(page.locator("#status")).to_contain_text("Keşif oluşturuldu")
                    page.locator("#estimate-rows select").select_option(index=1)
                    page.locator("#estimate-rows input").fill("10")
                    page.locator("#estimate-rows button").click()
                    expect(page.locator("#estimate-total")).to_have_text("123,46 TRY")
                    page.locator("#estimate-form [name=name]").fill("Alternative")
                    page.locator("#estimate-form button").click()
                    expect(page.locator("#status")).to_contain_text("Keşif oluşturuldu")
                    page.locator("#estimate-rows select").select_option(index=1)
                    page.locator("#estimate-rows input").fill("20")
                    page.locator("#estimate-rows button").click()
                    expect(page.locator("#estimate-total")).to_have_text("246,91 TRY")
                    page.locator("nav [data-page=comparison]").click()
                    page.locator("#compare-a").select_option(label="Baseline")
                    page.locator("#compare-b").select_option(label="Alternative")
                    page.locator("#compare-form button").click()
                    expect(page.locator("#comparison-total")).to_have_text("−123,45 TRY")
                    expect(page.locator("#scenario-totals")).to_contain_text("246,91")
                    page.set_viewport_size({"width":390, "height":844})
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    page.set_viewport_size({"width":1280, "height":850})
                    with page.expect_download() as download:
                        page.locator("#report").click()
                    report = download.value.path().read_text(encoding="utf-8-sig")
                    self.assertIn("DEMO-01", report)
                    self.assertTrue(report.strip().endswith("-123.45"))
                    page.locator("#compare-b").select_option(label="Baseline")
                    expect(page.locator("#scenario-totals")).to_be_hidden()
                    expect(page.locator("#report")).to_be_disabled()
                    page.locator("nav [data-page=pricing]").click()
                    for name, value in {"code":"R1", "unit":"kg", "rate":"2,50", "source":"Demo"}.items():
                        page.locator(f"#rate-form [name={name}]").fill(value)
                    page.locator("#rate-form button").click()
                    page.locator("#rates button").click()
                    page.locator("#analysis-lines input").fill("2")
                    page.locator("#analysis-lines button").first.click()
                    page.locator("#analysis-lines input").first.press("Enter")
                    expect(page.locator("#analysis-lines input").last).to_be_focused()
                    page.locator("#last-row").fill("2")
                    page.locator("#batch-open").click()
                    for invalid in ["1\n-1", "1\t2", "1\n2\n3", "=1", "1000000000000000.1"]:
                        page.locator("#batch-input").fill(invalid)
                        expect(page.locator("#batch-apply")).to_be_disabled()
                    page.locator("#batch-input").fill("2,0\n3")
                    page.locator("#batch-apply").click()
                    coefficients = page.locator("#analysis-lines input")
                    expect(coefficients.last).to_have_value("3")
                    page.locator("#batch-undo").click()
                    expect(coefficients.last).to_have_value("2")
                    page.locator("#batch-redo").click()
                    expect(coefficients.last).to_have_value("3")
                    page.locator("#analysis-lines button").last.click()
                    page.locator("#markup").fill("10")
                    page.locator("#save-analysis").click()
                    expect(page.locator("#analysis-result")).to_contain_text("5.50 TRY/m3")
                    page.once("dialog", lambda d: d.dismiss())
                    page.locator("#propose").click()
                    expect(page.locator("#propose")).to_be_enabled()
                    page.once("dialog", lambda d: d.accept())
                    page.locator("#propose").click()
                    expect(page.locator("#analysis-result")).to_contain_text("Fiyat #")
                    page.reload()
                    expect(page.locator("#status")).to_contain_text("Proje hazır")
                    page.locator("nav [data-page=estimate]").click()
                    page.locator("#estimate-select").select_option(label="Baseline")
                    expect(page.locator("#estimate-total")).to_have_text("123,46 TRY")
                    page.locator("nav [data-page=registers]").click()
                    page.locator("#register-group").select_option(label="Zemin ve toprak işleri")
                    page.locator("#register-key").select_option(label="Enkesit kübajları")
                    expect(page.locator("#register-title")).to_have_text("Enkesit kübajları")
                    page.locator("#register-body input").first.fill("Demo")
                    page.locator("#register-body input").last.fill("10,25")
                    page.locator("#register-body button").first.click()
                    expect(page.locator("#register-summary")).to_contain_text("10.25")
                    page.locator("#register-search").fill("absent")
                    expect(page.locator("#register-body tr")).to_have_count(0)
                    page.locator("#register-search").fill("demo")
                    expect(page.locator("#register-body input").last).to_have_value("10.25")
                    browser.close()
            finally:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()


if __name__ == "__main__":
    unittest.main()
