"""
Content verification script for Infotainment & Connectivity knowledge base.
Checks schema compliance, content accuracy, and cross-references against ingest.py expectations.
"""
import json
import glob
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

base = "Knowledge_base/Infotainment & Connectivity"
files = sorted(glob.glob(f"{base}/*.json"))

REQUIRED_KEYS = ['metadata', 'ecu_overview', 'hardware', 'software', 'assets', 'data_flows', 'attack_surfaces', 'threat_catalog']
REQUIRED_METADATA_KEYS = ['ecu_id', 'version', 'category', 'standards_referenced', 'purpose']
REQUIRED_THREAT_KEYS = ['id', 'stride_category', 'title', 'description', 'target_asset', 'attack_surface', 'ai_attack_type', 'impact', 'likelihood', 'r155_reference', 'enisa_reference', 'iso21434_clause']
REQUIRED_IMPACT_KEYS = ['safety', 'financial', 'operational', 'privacy']
REQUIRED_ASSET_KEYS = ['id', 'type', 'description', 'confidentiality', 'integrity', 'availability', 'cybersecurity_property', 'enisa_category']
REQUIRED_DF_KEYS = ['id', 'source', 'destination', 'interface', 'protocol', 'data', 'threats', 'r155_reference']
VALID_STRIDE = {'Spoofing', 'Tampering', 'Repudiation', 'Information_Disclosure', 'Denial_of_Service', 'Elevation_of_Privilege'}
VALID_IMPACT_LEVELS = {'Negligible', 'Low', 'Minor', 'Moderate', 'Medium', 'High', 'Severe', 'Critical'}

print("=" * 70)
print("  INFOTAINMENT & CONNECTIVITY - CONTENT VERIFICATION REPORT")
print("=" * 70)
print(f"\nDirectory: {base}")
print(f"Files found: {len(files)}\n")

all_ok = True
grand_summary = []

for fpath in files:
    fname = os.path.basename(fpath)
    file_ok = True
    issues = []
    warnings = []

    with open(fpath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    lines = len(open(fpath, encoding='utf-8').readlines())

    print(f"{'─' * 70}")
    print(f"FILE: {fname}  ({lines} lines)")
    print(f"{'─' * 70}")

    # --- 1. LINE COUNT CHECK ---
    if lines < 800:
        issues.append(f"Line count {lines} is below 800 minimum")
        file_ok = False
    elif lines > 1000:
        warnings.append(f"Line count {lines} exceeds 1000 target — consider trimming")
    else:
        print(f"  [✓] Line count: {lines} (within 800-1000 range)")

    # --- 2. METADATA CHECK ---
    meta = data.get('metadata', {})
    for mk in REQUIRED_METADATA_KEYS:
        if mk not in meta:
            issues.append(f"metadata missing key: {mk}")
            file_ok = False

    if meta.get('category') != 'Infotainment & Connectivity':
        issues.append(f"Wrong category: '{meta.get('category')}' (expected 'Infotainment & Connectivity')")
        file_ok = False
    else:
        print(f"  [✓] Category: 'Infotainment & Connectivity'")

    # --- 3. TOP-LEVEL STRUCTURE ---
    missing_top = [k for k in REQUIRED_KEYS if k not in data]
    if missing_top:
        for mk in missing_top:
            issues.append(f"Missing top-level section: '{mk}'")
        file_ok = False
    else:
        print(f"  [✓] All required top-level sections present")

    # --- 4. INGEST.PY COMPATIBILITY CHECK ---
    # ingest_domain_kb reads: ecu_overview, hardware.ara_functional_clusters/application_layer,
    # assets, data_flows, attack_surfaces, threat_catalog
    # IHU and TCU use non-ara keys (framework_services, navigation_services, connectivity_services)
    sw = data.get('software', {})
    has_ara = 'ara_functional_clusters' in sw
    has_fw  = 'framework_services' in sw
    has_nav = 'navigation_services' in sw
    has_conn = 'connectivity_services' in sw
    has_ota = 'ota_update' in sw

    if has_ara:
        print(f"  [✓] Software uses ara_functional_clusters (AUTOSAR AP) — ingest compatible")
    elif has_fw:
        warnings.append("Software uses 'framework_services' instead of 'ara_functional_clusters' — ingest_domain_kb won't index these as autosar_service chunks")
    elif has_nav:
        warnings.append("Software uses 'navigation_services' instead of 'ara_functional_clusters' — ingest_domain_kb won't index these as autosar_service chunks")
    elif has_conn:
        warnings.append("Software uses 'connectivity_services' instead of 'ara_functional_clusters' — ingest_domain_kb won't index these as autosar_service chunks")

    if has_ota:
        print(f"  [✓] OTA update configuration present")
    else:
        warnings.append("OTA update section missing from software")

    # --- 5. ASSETS VERIFICATION ---
    assets = data.get('assets', [])
    asset_ids = set()
    asset_issues = []
    for a in assets:
        for ak in REQUIRED_ASSET_KEYS:
            if ak not in a:
                asset_issues.append(f"Asset '{a.get('id','?')}' missing key: {ak}")
        asset_ids.add(a.get('id', ''))
    if asset_issues:
        issues.extend(asset_issues)
        file_ok = False
    else:
        print(f"  [✓] Assets: {len(assets)} items, all keys valid")

    # --- 6. DATA FLOWS VERIFICATION ---
    flows = data.get('data_flows', [])
    flow_issues = []
    for df in flows:
        for dfk in REQUIRED_DF_KEYS:
            if dfk not in df:
                flow_issues.append(f"DF '{df.get('id','?')}' missing key: {dfk}")
    if flow_issues:
        issues.extend(flow_issues)
        file_ok = False
    else:
        print(f"  [✓] Data Flows: {len(flows)} items, all keys valid")

    # --- 7. ATTACK SURFACES VERIFICATION ---
    surfaces = data.get('attack_surfaces', [])
    surface_issues = []
    for s in surfaces:
        if not s.get('entry'): surface_issues.append("Attack surface missing 'entry'")
        if not s.get('type'): surface_issues.append(f"Surface '{s.get('entry','?')}' missing 'type'")
        if not s.get('attack_examples'): surface_issues.append(f"Surface '{s.get('entry','?')}' missing 'attack_examples'")
        if not s.get('r155_reference'): surface_issues.append(f"Surface '{s.get('entry','?')}' missing 'r155_reference'")
    if surface_issues:
        issues.extend(surface_issues)
        file_ok = False
    else:
        print(f"  [✓] Attack Surfaces: {len(surfaces)} items, all keys valid")

    # --- 8. THREAT CATALOG VERIFICATION ---
    threats = data.get('threat_catalog', [])
    threat_issues = []
    stride_seen = set()
    for t in threats:
        tid = t.get('id', '?')
        for tk in REQUIRED_THREAT_KEYS:
            if tk not in t:
                threat_issues.append(f"Threat '{tid}' missing key: {tk}")

        sc = t.get('stride_category', '')
        if sc not in VALID_STRIDE:
            threat_issues.append(f"Threat '{tid}' has invalid STRIDE: '{sc}'")
        stride_seen.add(sc)

        # Cross-reference asset
        ta = t.get('target_asset', '')
        if ta and ta not in asset_ids:
            threat_issues.append(f"Threat '{tid}' references unknown asset: '{ta}'")

        # Cross-reference attack surface
        atk = t.get('attack_surface', '')
        surface_entries = {s.get('entry', '') for s in surfaces}
        if atk and atk not in surface_entries:
            threat_issues.append(f"Threat '{tid}' references undefined attack surface: '{atk}'")

        # Impact levels
        impact = t.get('impact', {})
        for ik in REQUIRED_IMPACT_KEYS:
            if ik not in impact:
                threat_issues.append(f"Threat '{tid}' impact missing: {ik}")
            elif impact[ik] not in VALID_IMPACT_LEVELS:
                threat_issues.append(f"Threat '{tid}' impact.{ik}='{impact[ik]}' not in valid set")

    if threat_issues:
        for ti in threat_issues:
            issues.append(ti)
        file_ok = False
    else:
        print(f"  [✓] Threat Catalog: {len(threats)} threats, all structure valid")

    # STRIDE coverage report
    missing_stride = VALID_STRIDE - stride_seen
    print(f"  [i] STRIDE coverage: {sorted(stride_seen)}")
    if missing_stride:
        warnings.append(f"STRIDE categories not covered: {sorted(missing_stride)}")

    # --- 9. DIAGNOSTIC TROUBLE CODES ---
    dtcs = data.get('diagnostic_trouble_codes', [])
    if dtcs:
        dtc_issues = []
        for d in dtcs:
            for dk in ['dtc_code', 'name', 'description', 'failure_trigger', 'safety_status', 'recovery_action']:
                if dk not in d:
                    dtc_issues.append(f"DTC '{d.get('dtc_code','?')}' missing: {dk}")
        if dtc_issues:
            issues.extend(dtc_issues)
            file_ok = False
        else:
            print(f"  [✓] Diagnostic Trouble Codes: {len(dtcs)} items, all keys valid")
    else:
        warnings.append("No diagnostic_trouble_codes section (optional but recommended)")

    # --- SUMMARY FOR THIS FILE ---
    if issues:
        all_ok = False
        print(f"\n  [✗] ISSUES FOUND ({len(issues)}):")
        for iss in issues:
            print(f"      ● {iss}")
    if warnings:
        print(f"\n  [!] WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"      ○ {w}")

    status = "PASS" if file_ok else "FAIL"
    grand_summary.append((fname, lines, len(assets), len(flows), len(surfaces), len(threats), len(dtcs), status))
    print()

# --- GRAND SUMMARY TABLE ---
print("=" * 70)
print("  SUMMARY TABLE")
print("=" * 70)
print(f"{'File':<40} {'Lines':>6} {'Assets':>7} {'Flows':>6} {'Surfs':>6} {'Threats':>8} {'DTCs':>5} {'Status':>6}")
print(f"{'─'*40} {'─'*6} {'─'*7} {'─'*6} {'─'*6} {'─'*8} {'─'*5} {'─'*6}")
for row in grand_summary:
    fname, lines, na, nf, ns, nt, nd, status = row
    print(f"{fname:<40} {lines:>6} {na:>7} {nf:>6} {ns:>6} {nt:>8} {nd:>5} {status:>6}")

print(f"\nOverall result: {'✓ ALL FILES PASSED' if all_ok else '✗ SOME FILES HAVE ISSUES'}")
print()
print("KEY CHECK — INGEST PIPELINE COMPATIBILITY:")
print("  ingest_domain_kb reads: ecu_overview, hardware, software.ara_functional_clusters,")
print("  assets, data_flows, attack_surfaces, threat_catalog")
print("  NOTE: 'Infotainment & Connectivity' folder is NOT in DOMAIN_KB_PATH (config.py line 23)")
print("  config.py DOMAIN_KB_PATH = Knowledge_base / 'ADAS & Autonomous driving' ONLY")
print("  => ACTION REQUIRED: Update config.py or add Infotainment folder to pipeline")
