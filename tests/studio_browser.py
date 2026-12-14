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
                    browser = p.chromium.launch(headless=True)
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
                    expect(page.locator("#estimate-total")).to_have_text("123.46 TRY")
                    page.locator("#estimate-form [name=name]").fill("Alternative")
                    page.locator("#estimate-form button").click()
                    expect(page.locator("#status")).to_contain_text("Keşif oluşturuldu")
                    page.locator("#estimate-rows select").select_option(index=1)
                    page.locator("#estimate-rows input").fill("20")
                    page.locator("#estimate-rows button").click()
                    expect(page.locator("#estimate-total")).to_have_text("246.91 TRY")
                    page.locator("nav [data-page=comparison]").click()
                    page.locator("#compare-a").select_option(label="Baseline")
                    page.locator("#compare-b").select_option(label="Alternative")
                    page.locator("#compare-form button").click()
                    expect(page.locator("#comparison-total")).to_have_text("−123.45 TRY")
                    page.reload()
                    expect(page.locator("#status")).to_contain_text("Proje hazır")
                    page.locator("nav [data-page=estimate]").click()
                    page.locator("#estimate-select").select_option(label="Baseline")
                    expect(page.locator("#estimate-total")).to_have_text("123.46 TRY")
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
