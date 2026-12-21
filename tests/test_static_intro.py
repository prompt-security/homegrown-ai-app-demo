"""Static checks for the Intro modal, Integration Guide examples and removed Gateway UI."""

import re
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"
INDEX = (STATIC / "index.html").read_text(encoding="utf-8")
ADMIN = (STATIC / "admin.html").read_text(encoding="utf-8")


def _integ_examples_source() -> str:
    start = INDEX.index("const INTEG_EXAMPLES = [")
    end = INDEX.index("function integRenderExample", start)
    return INDEX[start:end]


def test_ai_gw_architecture_tab_removed():
    for needle in ('data-intro="arch"', 'id="introArch"', "svgSaas", "svgHybrid", "svgOnprem", "AI GW Architecture", "archViewMap"):
        assert needle not in INDEX, needle


def test_api_flow_is_default_tab_in_arch_style():
    assert re.search(r'class="intro-tab active" data-intro="apiflow"', INDEX)
    assert 'id="introApiFlow" class="intro-content active"' in INDEX
    assert re.search(r'<svg id="svgApiFlow" class="arch-svg-pro"', INDEX)
    assert "['svgApiFlow'].forEach" in INDEX
    assert "api-flow-diagram" not in INDEX


def test_integration_guide_has_no_gateway_examples():
    for needle in ("gw-openai", "gw-azure", "gw-ollama", "integCodeGw", "forward-domain", "ps-app-id", "AI GW:", "AI Gateway Guardrail"):
        assert needle not in INDEX, needle


def test_integration_guide_tabs_and_panes_match():
    tabs = re.findall(r'class="integ-tab[^"]*" data-integ="([a-z]+)"', INDEX)
    assert tabs == ["prompt", "response", "flow", "policies", "files", "format", "nocode", "plugins"]
    for tab in tabs[:-1]:
        assert f'data-integ-pane="{tab}"' in INDEX
        assert f"pane: '{tab}'" in _integ_examples_source()


def test_integration_examples_use_placeholders_only():
    src = _integ_examples_source()
    assert "/api/protect" in src and "/api/sanitizeFile" in src
    assert "APP-ID" in src and "[APP_ID]" in src and "[REGION]" in src
    hosts = set(re.findall(r"https://([A-Za-z0-9\[\]_.-]+)\.prompt\.security", src))
    assert hosts == {"[REGION]"}, hosts
    assert not re.search(r"\b[0-9a-f]{32}\b", src)
    assert "${" not in src


def test_no_duplicate_element_ids():
    for html in (INDEX, ADMIN):
        ids = re.findall(r'\sid="([^"$]+)"', html)
        dupes = {i for i in ids if ids.count(i) > 1}
        assert not dupes, dupes


def test_gateway_mode_ui_removed():
    for needle in ("codeViewModal", "cvShow", "Prompt Security [GW]", "'GW'"):
        assert needle not in INDEX, needle
    for needle in ("psGwCard", "tmGw", "adminSwitchMode", "Gateway URL", "Gateway Mode", "testConnection('gw')"):
        assert needle not in ADMIN, needle


def test_file_sanitization_example_shows_full_async_flow():
    src = _integ_examples_source()
    start = src.index("pane: 'files'")
    end = src.index("pane: 'format'")
    files = src[start:end]
    for lang in ("curl:", "python:", "node:", "json:"):
        assert lang in files, lang
    for needle in ("jobId", "processing", '"done"', "no such jobId", "metadata", "content", "5 minutes",
                   "policy_name", "[POLICY_NAME]", "[FILE_PATH]", "error handling file (maximum size: 100 mb)",
                   "Internal Server Error", '"Secrets"', '"Sensitive Data"', '"Token Limitation"', "sanitized.txt"):
        assert needle in files, needle
    assert files.count("/api/sanitizeFile") >= 6
    pane = INDEX[INDEX.index('data-integ-pane="files"'):]
    pane = pane[:pane.index("</div></div>")]
    for needle in ("Test files", "file_sanitization_example.pdf", "TEXT_EXTRACTION_TMOUT_SEC", "3 minutes", "15 minutes", "100 MB"):
        assert needle in pane, needle


def test_brand_assets_present_and_referenced():
    for name in ("prompt-security-logo.png", "prompt-security-logo-light.png", "prompt-icon.svg", "favicon.ico"):
        assert (STATIC / name).is_file(), name
    assert not (STATIC / "favicon.png").exists()
    login = (STATIC / "login.html").read_text(encoding="utf-8")
    for html in (INDEX, ADMIN, login):
        assert '<link rel="icon" type="image/x-icon" href="/static/favicon.ico">' in html
        assert "/static/favicon.png" not in html
    for html in (INDEX, ADMIN, login):
        assert '<img src="/static/prompt-security-logo.png" alt="SentinelOne Prompt Security">' in html
    logo = (STATIC / "prompt-security-logo.png").read_bytes()
    assert logo[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = int.from_bytes(logo[16:20], "big"), int.from_bytes(logo[20:24], "big")
    assert 3.0 < width / height < 4.0, (width, height)
    assert "/static/prompt-icon.svg" in INDEX and "/static/prompt-icon.svg" in ADMIN
    assert (STATIC / "prompt-icon.svg").read_text(encoding="utf-8").lstrip().startswith("<svg")
