# SPDX-License-Identifier: GPL-3.0-only
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from api import create_app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app = create_app(Path(self.tmp.name) / "test.sqlite", allowed_hosts=("testserver",))
        self.client = TestClient(app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.tmp.cleanup()

    def post_id(self, url, data):
        r = self.client.post(url, json=data)
        self.assertEqual(r.status_code, 201, r.text)
        return r.json()["id"]

    def test_no_external_documentation_assets(self):
        for path in ("/docs", "/redoc"):
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_openapi_version(self):
        self.assertEqual(self.client.get("/openapi.json").json()["info"]["version"], "0.2.1-alpha")

    def test_register_api(self):
        project = self.post_id("/api/projects", {"name": "Demo"})
        url = f"/api/projects/{project}/registers/profile"
        data = {"values": ["Demo", "Value", "", "", ""]}
        key = self.post_id(url, data)
        data.update(entry=key, revision=1)
        self.assertEqual(self.post_id(url, data), key)
        self.assertEqual(self.client.post(url, json=data).status_code, 422)
        self.assertEqual(self.client.get(url).json()["rows"][0]["revision"], 2)

    def test_saved_analysis(self):
        root = "/api/projects/" + str(self.post_id("/api/projects", {"name": "Demo"}))
        item = self.post_id(root+"/items", {"code": "P", "description": "", "unit": "m"})
        rate = self.post_id(root+"/rates", {"code": "A", "category": "labor", "unit": "h",
                                            "source": "Demo", "rate": "10"})
        url = f"{root}/items/{item}/analyses"
        data = {"rows": [{"rate_id": rate, "coefficient": "2"}], "markup_pct": "5"}
        key = self.post_id(url, data)
        data["rows"][0]["rate"] = "99"
        self.assertEqual(self.client.post(url, json=data).status_code, 422)
        proposal = f"{root}/analyses/{key}/proposal"
        price = self.post_id(proposal, {})
        self.assertEqual(self.client.post(proposal).status_code, 409)
        saved = self.client.get(url).json()[0]
        self.assertEqual(saved["price_id"], price)
        self.assertEqual(saved["snapshot"]["proposed_unit_price"], "21.00")

    def test_unit_price_analysis(self):
        row = {"category":"material","code":"DEMO","unit":"kg","source":"Synthetic","coefficient":"2","rate":"12.50"}
        url = "/api/calculations/unit-price-analysis"
        response = self.client.post(url,json={"rows":[row],"markup_pct":"20"})
        self.assertEqual(response.status_code,200,response.text)
        self.assertEqual(response.json()["proposed_unit_price"],"30.00")
        self.assertEqual(self.client.post(url,json={"rows":[{**row,"rate":12.50}],"markup_pct":"20"}).status_code,422)

    def test_rule_registry_and_reference_snapshot(self):
        rules = self.client.get("/api/rules").json()
        self.assertEqual(len(rules), 3)
        inputs = {"quantity":"2","unit_price":"3.005"}
        url = "/api/rules/OC-COST-001/1.0.0/evaluate"
        self.assertEqual(self.client.post(url,json={"inputs":inputs}).json()["result"],"6.01")
        self.assertEqual(self.client.post(url,json={"inputs":{"quantity":2,"unit_price":"3"}}).status_code,422)
        p = self.post_id("/api/projects",{"name":"Synthetic"})
        root = f"/api/projects/{p}"
        ref = self.post_id(root+"/references",{"title":"Demo source","edition":"Example","locator":"Section X"})
        response = self.client.post(root+"/calculations",json={"code":"OC-COST-001","version":"1.0.0","inputs":inputs,"reference_id":ref})
        self.assertEqual(response.status_code,201,response.text)
        self.assertEqual(response.json()["snapshot"]["reference_status"],"user_selected_unverified")
        self.assertEqual(self.client.get(root+"/calculations").json()[0]["snapshot"]["result"],"6.01")

    def test_studio_assets(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("OpenCivil", home.text)
        self.assertIn("frame-ancestors 'none'", home.headers["content-security-policy"])
        self.assertEqual(home.headers["cache-control"], "no-store")
        for path, expected in [("/studio/style.css", "text/css"), ("/studio/app.js", "text/javascript")]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertIn(expected, response.headers["content-type"])
        self.assertEqual(self.client.get("/studio/unknown").status_code, 404)

    def test_estimate_lifecycle(self):
        p = self.post_id("/api/projects", {"name":"Synthetic road"})
        url = f"/api/projects/{p}"
        i = self.post_id(url+"/items", {"code":"DEMO-01","description":"Sample","unit":"m3"})
        price = self.post_id(url+f"/items/{i}/prices", {"kind":"contract","amount":"12.345678","source":"Synthetic"})
        a = self.post_id(url+"/estimates", {"name":"Baseline"})
        b = self.post_id(url+"/estimates", {"name":"Alternative"})
        self.assertEqual(self.client.put(url+f"/estimates/{a}/lines/{i}",json={"price_id":price,"quantity":"10"}).status_code,200)
        self.assertEqual(self.client.put(url+f"/estimates/{b}/lines/{i}",json={"price_id":price,"quantity":"20"}).status_code,200)
        self.assertEqual(self.client.get(url+f"/estimates/{a}/lines").json()[0]["total"],"123.46")
        self.assertEqual(self.client.get(url+f"/comparison?a={a}&b={b}").json()[0]["difference_a_minus_b"],"-123.45")
        self.assertEqual(self.client.patch(url+f"/items/{i}",json={"description":"Updated"}).status_code,200)
        self.assertEqual(self.client.get(url+"/items").json()[0]["description"],"Updated")

    def test_invalid_decimal_and_cross_origin(self):
        url="/api/calculations/rebar-balance"
        data={"opening":"0","received":"100","installed":"90","closing":"5"}
        self.assertEqual(self.client.post(url,json=data).json()["residual_kg"],"5")
        self.assertEqual(self.client.post(url,json={**data,"received":"NaN"}).status_code,422)
        self.assertEqual(self.client.post(url,json={**data,"received":100}).status_code,422)
        self.assertEqual(self.client.post(url,json=data,headers={"Origin":"https://foreign.example"}).status_code,403)

    def test_unknown_and_duplicate(self):
        p=self.post_id("/api/projects",{"name":"Synthetic"})
        url=f"/api/projects/{p}/items"
        data={"code":"A","description":"Example","unit":"m"}
        self.post_id(url,data)
        self.assertEqual(self.client.post(url,json=data).status_code,409)
        self.assertEqual(self.client.get("/api/projects/999/items").status_code,422)

    def test_cross_project_line_rejected(self):
        a=self.post_id("/api/projects",{"name":"A"})
        b=self.post_id("/api/projects",{"name":"B"})
        i=self.post_id(f"/api/projects/{a}/items",{"code":"A","description":"Example","unit":"m"})
        price=self.post_id(f"/api/projects/{a}/items/{i}/prices",{"kind":"contract","amount":"1","source":"Synthetic"})
        self.assertEqual(self.client.get(f"/api/projects/{b}/price-options").json(), [])
        self.assertEqual(self.client.get(f"/api/projects/{a}/price-options").json()[0]["id"], price)
        est=self.post_id(f"/api/projects/{b}/estimates",{"name":"Baseline"})
        r=self.client.put(f"/api/projects/{a}/estimates/{est}/lines/{i}",json={"price_id":price,"quantity":"1"})
        self.assertEqual(r.status_code,409)


if __name__ == "__main__":
    unittest.main()
