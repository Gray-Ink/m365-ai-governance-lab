import json

from lab import ROOT, load, simulate
from report import render, summarize


def test_portable_example():
    data = load()
    results = simulate(data)
    html = render(data, results)
    assert html.encode() == (ROOT / "examples/report.html").read_bytes()
    payload = json.loads(html.split('id="data">')[1].split("</script>")[0])
    assert payload["results"] == results
    assert summarize(results["Before"]) == "10 answers | 2 disclosing answers | 0 lost legitimate facts"
    assert summarize(results["After"]) == "10 answers | 0 disclosing answers | 0 lost legitimate facts"
    assert "https://" not in html and "http://" not in html


def test_fixture_text_cannot_close_data_script():
    data = load()
    data["documents"]["D06"][1] = "</script><b>example</b>"
    html = render(data, simulate(data))
    assert "</script><b>" not in html
