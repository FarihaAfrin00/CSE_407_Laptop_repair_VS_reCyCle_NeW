import html
from datetime import datetime

def build_html_report(result, explanation=None):
    p = result["profile"]
    ml = result["ml"]
    d = result["decision"]
    e = result["economic"]
    l = result["lifecycle"]
    env = result["environmental"]
    evidence = result["evidence"]

    def esc(x):
        return html.escape(str(x))

    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>Laptop Decision Report</title>
<style>
body{{font-family:Arial,sans-serif;max-width:900px;margin:40px auto;line-height:1.5}}
h1,h2{{color:#222}} .box{{border:1px solid #ddd;border-radius:12px;padding:18px;margin:16px 0}}
.metric{{display:inline-block;margin-right:35px}} .muted{{color:#666}}
</style></head><body>
<h1>Smart Laptop Repair vs Replacement Decision Report</h1>
<p class="muted">Generated {esc(datetime.now().isoformat(timespec="seconds"))}</p>
<div class="box"><h2>Final Recommendation</h2>
<h1>{esc(d["final_decision"].replace("_"," "))}</h1>
<p><b>Decision source:</b> {esc(d["decision_source"])}</p>
<p>{esc(d["reason"])}</p></div>
<div class="box"><h2>Laptop Information</h2>
<p>Brand: {esc(p["brand"])}</p><p>Model/name: {esc(p["laptop_name"])}</p>
<p>Problem/component: {esc(p["component_display"])}</p>
<p>Age/years used: {esc(p["laptop_age_years"])} years</p>
<p>Daily usage: {esc(p["daily_usage_hours"])} hours/day</p>
</div>
<div class="box"><h2>ML Result</h2>
<p class="metric">P(REPAIR): <b>{ml["p_repair"]:.2%}</b></p>
<p class="metric">P(REPLACE): <b>{ml["p_replace"]:.2%}</b></p>
<p>Threshold: <b>0.53</b></p><p>ML decision: <b>{esc(ml["decision"])}</b></p>
<p>Confidence: <b>{ml["confidence"]:.2%}</b></p></div>
<div class="box"><h2>Economic Evidence</h2>
<p>{esc(e["explanation"])}</p><p>Preference: <b>{esc(e["signal"])}</b></p></div>
<div class="box"><h2>Lifecycle Evidence</h2>
<p>Additional lifetime: {esc(l["additional_lifetime"] if l["additional_lifetime"] is not None else "Not verified")}</p>
<p>Signal: {esc(l["signal"])}</p></div>
<div class="box"><h2>Environmental Evidence</h2>
<p>{esc(env["explanation"])}</p><p>Status: {esc(env["status"])}</p></div>
<div class="box"><h2>Research Evidence</h2>
<p>Available: {esc(evidence["available"])}</p>
<p>Vendor: {esc(evidence["vendor"])}</p>
<p>Component: {esc(evidence["component"])}</p>
</div>
<div class="box"><h2>Explanation</h2><p>{esc(explanation or "Not generated.")}</p></div>
<div class="box"><h2>Limitations</h2>
<p>The final ML model uses only brand_normalized, component and vendor. Age and daily usage are contextual inputs, not ML features.</p>
<p>No unsupported carbon, energy, battery-capacity, transport, or lifecycle-carbon values are generated.</p>
</div>
</body></html>"""
