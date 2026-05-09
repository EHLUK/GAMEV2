
import streamlit as st
import pandas as pd
import random
import json
from datetime import datetime
import plotly.express as px

st.set_page_config(page_title="Goole: The Long Game V4", layout="wide")

GAME_TITLE = "Goole: The Long Game"
SAVE_FILE = "goole_long_game_save.json"

ERAS = [
    {"id": 1, "name": "Canal & Steam Foundations", "start": 1850, "end": 1879, "desc": "Early rail, enclosed docks, horse traffic and canal freight."},
    {"id": 2, "name": "Victorian Expansion", "start": 1880, "end": 1913, "desc": "Victoria Dock, railway growth, terraces and public health pressure."},
    {"id": 3, "name": "War, Housing & Public Health", "start": 1914, "end": 1944, "desc": "Slum clearance, council housing, larger lock and stronger public services."},
    {"id": 4, "name": "Post-War Rebuild", "start": 1945, "end": 1964, "desc": "Estates, ring roads, schools, health centres and peak rail freight."},
    {"id": 5, "name": "Motorway & Containerisation", "start": 1965, "end": 1984, "desc": "M62 Junction 36, containers, HGV growth, Beeching risk and Right to Buy."},
    {"id": 6, "name": "Regeneration & Logistics", "start": 1985, "end": 2004, "desc": "Brownfield land, retail parks, logistics, enterprise zones and broadband."},
    {"id": 7, "name": "Freeport, Climate & Green Growth", "start": 2005, "end": 2050, "desc": "Humber Freeport, offshore wind, flood adaptation, EVs and data centres."},
]

ZONES = {
    "TZ-01": {"name": "Town Core", "type": "Urban / civic", "area": 85, "elevation": "2.5–4.0m AOD", "flood": "3a", "status": "Active", "pop": 4200, "jobs": 900, "dev": 35, "traffic": 25, "satisfaction": 55, "flood_risk": 65, "pollution": 20, "notes": "Victorian planned grid, market place, Aire Street and civic services."},
    "TZ-02": {"name": "Dock Complex", "type": "Port", "area": 55, "elevation": "1.0–2.5m AOD", "flood": "3a/3b", "status": "Active", "pop": 120, "jobs": 1200, "dev": 45, "traffic": 35, "satisfaction": 52, "flood_risk": 78, "pollution": 45, "notes": "Economic engine: Junction Dock, Barge Dock, Ocean Lock and transit sheds."},
    "TZ-03": {"name": "River Ouse Corridor", "type": "Tidal waterway", "area": 120, "elevation": "-0.8–3.2m AOD", "flood": "3b", "status": "No permanent development", "pop": 0, "jobs": 70, "dev": 5, "traffic": 0, "satisfaction": 50, "flood_risk": 95, "pollution": 10, "notes": "Tidal corridor and primary surge flood risk; no permanent development."},
    "TZ-04": {"name": "Dutch River Corridor", "type": "Drainage / barge route", "area": 90, "elevation": "0.5–2.0m AOD", "flood": "3b", "status": "No permanent development", "pop": 0, "jobs": 90, "dev": 8, "traffic": 5, "satisfaction": 50, "flood_risk": 92, "pollution": 18, "notes": "Principal drainage outfall and barge route; sluice is a single point of failure."},
    "TZ-05": {"name": "Victorian Residential Grid", "type": "Residential", "area": 110, "elevation": "2.5–4.5m AOD", "flood": "3a part", "status": "Active", "pop": 1800, "jobs": 160, "dev": 28, "traffic": 18, "satisfaction": 48, "flood_risk": 62, "pollution": 25, "notes": "Terraced streets, back-to-backs, slum clearance pressure from Era 3."},
    "TZ-06": {"name": "Interwar / Post-War Estates", "type": "Residential expansion", "area": 180, "elevation": "3.5–5.5m AOD", "flood": "2", "status": "Locked", "pop": 0, "jobs": 0, "dev": 0, "traffic": 0, "satisfaction": 55, "flood_risk": 35, "pollution": 5, "notes": "Vermuyden and Boothferry estate growth once population exceeds 10,000."},
    "TZ-07": {"name": "Northern Industrial Zone", "type": "Industry / logistics", "area": 145, "elevation": "1.5–3.0m AOD", "flood": "3a", "status": "Partially active", "pop": 80, "jobs": 600, "dev": 30, "traffic": 28, "satisfaction": 45, "flood_risk": 70, "pollution": 55, "notes": "Barge-served industry evolving into road-served logistics cluster."},
    "TZ-08": {"name": "Southern Industrial Zone", "type": "Heavy industry / regeneration", "area": 130, "elevation": "0.5–2.0m AOD", "flood": "3a", "status": "Partially active", "pop": 50, "jobs": 450, "dev": 22, "traffic": 22, "satisfaction": 42, "flood_risk": 88, "pollution": 65, "notes": "Hardest regeneration challenge: contaminated land and future marina vs wind choice."},
    "TZ-09": {"name": "Agricultural Fringe", "type": "Farmland / future growth", "area": 3800, "elevation": "0.5–8.0m AOD", "flood": "1–3a", "status": "Active", "pop": 180, "jobs": 180, "dev": 6, "traffic": 5, "satisfaction": 60, "flood_risk": 50, "pollution": 5, "notes": "Flat drained farmland, expansion pressure, drainage channels and M62 opportunity."},
}

BOTTLENECKS = {
    "BN-01": {"name": "Ocean Lock", "type": "Port capacity", "condition": 62, "severity": 55, "cost": 2800000, "effect": "If unresolved, port traffic diverts to Hull and Immingham."},
    "BN-02": {"name": "A614 Rawcliffe Road", "type": "Road capacity", "condition": 58, "severity": 45, "cost": 8000000, "effect": "Congestion limits logistics and damages air quality."},
    "BN-03": {"name": "Goole Station Junction", "type": "Rail capacity", "condition": 60, "severity": 42, "cost": 1800000, "effect": "Freight and passenger paths compete."},
    "BN-04": {"name": "Dutch River Sluice", "type": "Flood control", "condition": 66, "severity": 60, "cost": 12000000, "effect": "Southern zones flood in severe events if neglected."},
    "BN-05": {"name": "Swing Bridges", "type": "Road / rail delay", "condition": 64, "severity": 35, "cost": 4500000, "effect": "Bridge openings cause daily delay."},
    "BN-06": {"name": "Goole–Doncaster Single Track", "type": "Rail capacity", "condition": 60, "severity": 40, "cost": 2400000, "effect": "Limited rail paths constrain port freight."},
    "BN-07": {"name": "Main Outfall Pump Station", "type": "Drainage", "condition": 68, "severity": 62, "cost": 8500000, "effect": "Flooding occurs quickly if pump maintenance falls."},
    "BN-08": {"name": "School Catchment Boundary", "type": "Social planning", "condition": 70, "severity": 28, "cost": 4200000, "effect": "Poor school access drives family out-migration."},
}

ACTIONS = {
    "Maintain critical assets": {"cost": 90000, "political": 0, "effects": {"infrastructure": 6, "flood": 3}, "desc": "Routine inspections and repairs across pumps, roads, bridges, locks and drains."},
    "Upgrade Ocean Lock": {"cost": 420000, "political": -2, "effects": {"port": 8, "jobs": 250, "traffic": 3, "BN-01": -8}, "desc": "Long-term port capacity improvement; essential for larger vessels and future cargo."},
    "Expand dock cargo handling": {"cost": 180000, "political": -1, "effects": {"port": 5, "jobs": 160, "traffic": 4, "pollution": 2}, "desc": "Cranes, sheds, hardstanding and wharf upgrades."},
    "Improve A614 and HGV routing": {"cost": 250000, "political": -1, "effects": {"traffic": -8, "jobs": 80, "BN-02": -7}, "desc": "Highway improvements and designated HGV corridors to protect residential streets."},
    "Rail freight capacity scheme": {"cost": 220000, "political": 0, "effects": {"port": 4, "jobs": 100, "traffic": -3, "BN-03": -5, "BN-06": -5}, "desc": "Loops, sidings, signalling and freight priority works."},
    "Build council housing": {"cost": 170000, "political": 2, "effects": {"population": 450, "satisfaction": 2, "traffic": 2, "housing": 5}, "desc": "New housing capacity, especially around the post-war estates."},
    "Slum clearance and public health": {"cost": 130000, "political": 1, "effects": {"satisfaction": 4, "population": -80, "health": 5, "TZ-05": 4}, "desc": "Clear poor back-to-backs and improve sanitation."},
    "Flood defence programme": {"cost": 260000, "political": 1, "effects": {"flood": 9, "BN-04": -5, "BN-07": -5, "satisfaction": 2}, "desc": "Embankments, sluice works, pump station resilience and telemetry."},
    "Town centre regeneration": {"cost": 150000, "political": 2, "effects": {"satisfaction": 5, "jobs": 60, "traffic": -1, "economy": 3}, "desc": "Aire Street public realm, market hall, shopfronts and brownfield conversion."},
    "Industrial estate development": {"cost": 240000, "political": -2, "effects": {"jobs": 400, "income": 90000, "traffic": 5, "pollution": 4, "industry": 6}, "desc": "Develop employment land but manage noise, HGVs and pollution."},
    "Schools and healthcare": {"cost": 140000, "political": 3, "effects": {"satisfaction": 5, "health": 4, "BN-08": -6}, "desc": "Build schools, clinics and welfare facilities to support growth."},
    "Public transport improvement": {"cost": 120000, "political": 2, "effects": {"traffic": -5, "satisfaction": 3, "economy": 1}, "desc": "Buses, tram options in early eras, routes to estates, station and docks."},
    "Brownfield remediation": {"cost": 300000, "political": 1, "effects": {"pollution": -8, "jobs": 100, "economy": 3, "TZ-08": 6}, "desc": "Clean contaminated land to unlock Southern Industrial Zone regeneration."},
    "Regional investment bid": {"cost": 70000, "political": -1, "effects": {"regional": 5, "income": 40000}, "desc": "Lobby central government, rail operators and port investors."},
}

EVENTS = [
    {"name": "River Ouse tidal surge", "era_min": 1, "weight": 5, "effect": {"satisfaction": -5, "budget": -120000, "flood_damage": 8}, "text": "A tidal surge tests the Ouse embankments and dock walls."},
    {"name": "Government infrastructure grant", "era_min": 1, "weight": 4, "effect": {"budget": 180000, "political": 2}, "text": "Central government awards Goole a targeted infrastructure grant."},
    {"name": "Port contract secured", "era_min": 1, "weight": 5, "effect": {"jobs": 250, "port": 5, "budget": 60000}, "text": "The docks secure a new cargo contract."},
    {"name": "Public protest over HGVs", "era_min": 5, "weight": 5, "effect": {"satisfaction": -6, "political": -3}, "text": "Residents protest against HGV traffic through residential streets."},
    {"name": "Rail disruption", "era_min": 2, "weight": 4, "effect": {"port": -3, "budget": -40000}, "text": "Rail congestion and maintenance delays reduce freight reliability."},
    {"name": "Industrial boom", "era_min": 2, "weight": 4, "effect": {"jobs": 450, "industry": 5, "traffic": 3}, "text": "Regional manufacturing growth increases demand for Goole employment land."},
    {"name": "Economic recession", "era_min": 4, "weight": 4, "effect": {"jobs": -500, "budget": -90000, "satisfaction": -3}, "text": "A national downturn reduces employment and local tax income."},
    {"name": "Housing shortage", "era_min": 3, "weight": 5, "effect": {"satisfaction": -4, "population": -120}, "text": "Insufficient housing supply starts pushing families out of town."},
    {"name": "Pump station failure", "era_min": 1, "weight": 3, "effect": {"budget": -160000, "flood_damage": 10, "satisfaction": -5}, "text": "The main outfall pump station fails during heavy rainfall."},
    {"name": "Freeport investor enquiry", "era_min": 7, "weight": 4, "effect": {"jobs": 700, "budget": 150000, "port": 6}, "text": "A Freeport investor asks whether Goole has shovel-ready serviced land."},
]

UNLOCKS = [
    {"id": "EXP-02", "name": "Hook Road corridor", "condition": lambda s: s["population"] > 12000, "desc": "Interwar and post-war residential expansion."},
    {"id": "EXP-03", "name": "Rawcliffe Road / M62 approach", "condition": lambda s: s["year"] >= 1965, "desc": "Roadside commercial and logistics warehousing."},
    {"id": "EXP-05", "name": "Eastern waterfront", "condition": lambda s: s["year"] >= 1985 and s["remediation"] >= 30, "desc": "Marina/residential or offshore wind future choice."},
    {"id": "EXP-06", "name": "Goole Fields logistics land", "condition": lambda s: s["year"] >= 1965 and s["regional_score"] >= 45, "desc": "Large distribution warehouses and logistics expansion."},
    {"id": "EXP-12", "name": "Humber Freeport extension", "condition": lambda s: s["year"] >= 2005 and s["regional_score"] >= 70, "desc": "Freeport boundary bid and major inward investment."},
    {"id": "EXP-13", "name": "Offshore wind marshalling port", "condition": lambda s: s["year"] >= 2005 and s["port_activity"] >= 80 and s["flood_protection"] >= 70, "desc": "Largest late-game economic development."},
]

def get_era(year):
    for era in ERAS:
        if era["start"] <= year <= era["end"]:
            return era
    return ERAS[-1]

def fresh_state():
    return {
        "year": 1850,
        "budget": 500000,
        "population": 7000,
        "employment": 3000,
        "satisfaction": 55,
        "traffic": 20,
        "flood_protection": 10,
        "flood_damage": 0,
        "port_activity": 30,
        "industry": 25,
        "housing": 25,
        "infrastructure": 50,
        "pollution": 28,
        "health": 45,
        "political_capital": 50,
        "regional_score": 30,
        "remediation": 0,
        "unlocked": [],
        "history": [],
        "events": [],
        "zones": ZONES.copy(),
        "bottlenecks": BOTTLENECKS.copy(),
        "game_over": False,
        "message": "Welcome to Goole. Your council has inherited a port town with huge potential and serious flood exposure."
    }

def init():
    if "state" not in st.session_state:
        st.session_state.state = fresh_state()

def clamp(v, low=0, high=100):
    return max(low, min(high, v))

def apply_effects(state, effects):
    for k, v in effects.items():
        if k == "budget":
            state["budget"] += v
        elif k == "income":
            state["budget"] += v
        elif k == "population":
            state["population"] = max(0, state["population"] + v)
        elif k == "jobs":
            state["employment"] = max(0, state["employment"] + v)
        elif k in ["satisfaction", "traffic", "flood", "port", "industry", "housing", "infrastructure", "pollution", "health", "regional", "political", "remediation", "flood_damage"]:
            target = {
                "flood": "flood_protection",
                "port": "port_activity",
                "regional": "regional_score",
                "political": "political_capital"
            }.get(k, k)
            state[target] = clamp(state.get(target, 0) + v)
        elif k.startswith("BN-"):
            state["bottlenecks"][k]["severity"] = clamp(state["bottlenecks"][k]["severity"] + v)
            state["bottlenecks"][k]["condition"] = clamp(state["bottlenecks"][k]["condition"] - v)
        elif k.startswith("TZ-"):
            state["zones"][k]["dev"] = clamp(state["zones"][k]["dev"] + v)

def annual_update(action_names):
    state = st.session_state.state
    if state["game_over"]:
        return

    era = get_era(state["year"])
    total_cost = 0
    report = []

    for action_name in action_names:
        action = ACTIONS[action_name]
        total_cost += action["cost"]
        state["budget"] -= action["cost"]
        state["political_capital"] = clamp(state["political_capital"] + action.get("political", 0))
        apply_effects(state, action["effects"])
        report.append(f"Action: {action_name} — {action['desc']}")

    # Tax and cost model
    tax_income = int((state["population"] * 18) + (state["employment"] * 42) + (state["port_activity"] * 3500) + (state["industry"] * 2600))
    maintenance = int(55000 + state["population"] * 3.5 + state["infrastructure"] * 900 + state["flood_damage"] * 3000)
    debt_penalty = int(abs(min(state["budget"], 0)) * 0.035)
    state["budget"] += tax_income - maintenance - debt_penalty

    # Organic growth / decay
    job_gap = state["employment"] - (state["population"] * 0.42)
    growth = int(120 + max(-300, min(600, job_gap * 0.05)) + (state["satisfaction"] - 50) * 5)
    if state["housing"] < 35:
        growth -= 180
    state["population"] = max(0, state["population"] + growth)

    state["traffic"] = clamp(state["traffic"] + int(state["population"]/18000) + int(state["port_activity"]/40) + int(state["industry"]/45) - int(state["infrastructure"]/35))
    state["satisfaction"] = clamp(state["satisfaction"] + int((state["health"] - 50)/20) - int(state["traffic"]/35) - int(state["pollution"]/40) - int(state["flood_damage"]/25))
    state["infrastructure"] = clamp(state["infrastructure"] - 2)
    state["flood_protection"] = clamp(state["flood_protection"] - (1 if era["id"] < 6 else 2))
    state["pollution"] = clamp(state["pollution"] + int(state["industry"]/60) - int(state["remediation"]/50))

    # Bottleneck deterioration and compound risks
    for b in state["bottlenecks"].values():
        b["condition"] = clamp(b["condition"] - random.choice([0,1,1,2]))
        if b["condition"] < 45:
            b["severity"] = clamp(b["severity"] + 2)

    compound_warning = None
    if state["bottlenecks"]["BN-01"]["severity"] > 75 and state["bottlenecks"]["BN-03"]["severity"] > 70:
        state["port_activity"] = clamp(state["port_activity"] - 8)
        state["employment"] = max(0, state["employment"] - 350)
        compound_warning = "Compound risk: port economic decline from Ocean Lock and rail capacity constraints."
    if state["bottlenecks"]["BN-04"]["severity"] > 78 and state["bottlenecks"]["BN-07"]["severity"] > 78:
        state["flood_damage"] = clamp(state["flood_damage"] + 12)
        state["budget"] -= 250000
        compound_warning = "Compound risk: southern flood failure caused major damage."

    # Random event
    possible = [e for e in EVENTS if e["era_min"] <= era["id"]]
    weighted = []
    for e in possible:
        weighted.extend([e] * e["weight"])
    event = random.choice(weighted)
    apply_effects(state, event["effect"])
    state["events"].insert(0, f"{state['year']}: {event['name']} — {event['text']}")

    # Unlocks
    for u in UNLOCKS:
        if u["id"] not in state["unlocked"] and u["condition"](state):
            state["unlocked"].append(u["id"])
            state["events"].insert(0, f"{state['year']}: Area unlocked — {u['name']}. {u['desc']}")
            report.append(f"Unlock: {u['name']} — {u['desc']}")
    if state["population"] > 10000:
        state["zones"]["TZ-06"]["status"] = "Unlocked"

    # Win/lose checks
    lose_reasons = []
    if state["budget"] < -250000:
        lose_reasons.append("Council debt has exceeded the emergency intervention threshold.")
    if state["satisfaction"] < 20:
        lose_reasons.append("Public satisfaction has collapsed.")
    if state["flood_damage"] > 85:
        lose_reasons.append("Flood damage has become catastrophic.")
    if state["employment"] < 1000:
        lose_reasons.append("Employment has collapsed.")

    win = state["year"] >= 2050 and state["population"] >= 40000 and state["satisfaction"] >= 70 and state["employment"] >= 20000 and state["flood_protection"] >= 75 and state["port_activity"] >= 80
    if win:
        state["game_over"] = True
        state["message"] = "You have won: Goole is now a resilient, prosperous regional port and logistics town."
    elif lose_reasons:
        state["game_over"] = True
        state["message"] = "Game over: " + " ".join(lose_reasons)
    else:
        state["message"] = compound_warning or f"{state['year']} annual report complete. Tax income £{tax_income:,}; maintenance £{maintenance:,}."

    state["history"].append({
        "year": state["year"], "era": era["name"], "budget": state["budget"], "population": state["population"],
        "employment": state["employment"], "satisfaction": state["satisfaction"], "traffic": state["traffic"],
        "flood_protection": state["flood_protection"], "port_activity": state["port_activity"],
        "industry": state["industry"], "pollution": state["pollution"], "political_capital": state["political_capital"]
    })
    state["events"].insert(0, f"{state['year']}: {event['name']} — {event['text']}")
    state["year"] += 1

def state_to_jsonable(state):
    return state

def save_game():
    with open(SAVE_FILE, "w") as f:
        json.dump(st.session_state.state, f, indent=2)

def load_game():
    with open(SAVE_FILE, "r") as f:
        st.session_state.state = json.load(f)

def zone_dataframe():
    rows = []
    for zid, z in st.session_state.state["zones"].items():
        rows.append({
            "ID": zid, "Zone": z["name"], "Type": z["type"], "Status": z["status"],
            "Pop": z["pop"], "Jobs": z["jobs"], "Dev": z["dev"], "Traffic": z["traffic"],
            "Flood Risk": z["flood_risk"], "Satisfaction": z["satisfaction"], "Pollution": z["pollution"]
        })
    return pd.DataFrame(rows)

def bottleneck_dataframe():
    rows = []
    for bid, b in st.session_state.state["bottlenecks"].items():
        rows.append({"ID": bid, "Name": b["name"], "Type": b["type"], "Condition": b["condition"], "Severity": b["severity"], "Resolution Cost": b["cost"], "Effect": b["effect"]})
    return pd.DataFrame(rows)

init()
s = st.session_state.state
era = get_era(s["year"])

st.title("🏗️ Goole: The Long Game — V4 Prototype")
st.caption("A serious council-led transport, flood, port and city-building simulation set in Goole, East Yorkshire.")

with st.sidebar:
    st.header("Council Controls")
    st.write(f"**Year:** {s['year']}")
    st.write(f"**Era:** {era['name']}")
    st.caption(era["desc"])

    actions = st.multiselect(
        "Select this year's council programme",
        list(ACTIONS.keys()),
        default=["Maintain critical assets"],
        help="Each turn is one year. Pick a realistic package — overspending can trigger intervention."
    )

    if st.button("Advance One Year", use_container_width=True):
        annual_update(actions)
        st.rerun()

    st.divider()
    if st.button("Save game", use_container_width=True):
        save_game()
        st.success("Saved to local JSON file.")
    if st.button("Load game", use_container_width=True):
        try:
            load_game()
            st.success("Loaded save.")
            st.rerun()
        except FileNotFoundError:
            st.warning("No save file found yet.")
    if st.button("New game", use_container_width=True):
        st.session_state.state = fresh_state()
        st.rerun()

st.info(s["message"])

m1, m2, m3, m4, m5, m6 = st.columns(6)
m1.metric("Budget", f"£{s['budget']:,.0f}")
m2.metric("Population", f"{s['population']:,}")
m3.metric("Employment", f"{s['employment']:,}")
m4.metric("Satisfaction", f"{s['satisfaction']}%")
m5.metric("Traffic", f"{s['traffic']}%")
m6.metric("Political Capital", f"{s['political_capital']}")

m7, m8, m9, m10, m11 = st.columns(5)
m7.metric("Flood Protection", f"{s['flood_protection']}%")
m8.metric("Flood Damage", f"{s['flood_damage']}%")
m9.metric("Port Activity", f"{s['port_activity']}%")
m10.metric("Industry", f"{s['industry']}%")
m11.metric("Regional Score", f"{s['regional_score']}%")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["Playable Map", "Decisions", "Bottlenecks", "Regional Competition", "Annual Reports", "Design Notes"])

with tab1:
    st.subheader("Goole Local Map — 9 Terrain Zones")
    df = zone_dataframe()
    st.dataframe(df, use_container_width=True, hide_index=True)

    c1, c2 = st.columns([1,1])
    with c1:
        fig = px.scatter(df, x="Traffic", y="Flood Risk", size="Dev", color="Type", hover_name="Zone",
                         title="Zone pressure: traffic vs flood risk")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.bar(df, x="Zone", y=["Pop", "Jobs"], title="Population and jobs by zone", barmode="group")
        st.plotly_chart(fig2, use_container_width=True)

    selected = st.selectbox("Inspect a zone", list(s["zones"].keys()), format_func=lambda x: f"{x} — {s['zones'][x]['name']}")
    z = s["zones"][selected]
    st.markdown(f"### {selected} — {z['name']}")
    st.write(z["notes"])
    st.write(f"**Elevation:** {z['elevation']} | **Flood Zone:** {z['flood']} | **Status:** {z['status']} | **Area:** {z['area']} ha")

with tab2:
    st.subheader("Council Action Register")
    action_rows = []
    for name, a in ACTIONS.items():
        action_rows.append({"Action": name, "Cost": a["cost"], "Political Effect": a["political"], "Description": a["desc"]})
    st.dataframe(pd.DataFrame(action_rows), use_container_width=True, hide_index=True)
    st.warning("Tip: port, rail and road upgrades generate income, but if flood defence and public services are neglected the town can still fail.")

with tab3:
    st.subheader("Designed Infrastructure Bottlenecks")
    bdf = bottleneck_dataframe()
    st.dataframe(bdf, use_container_width=True, hide_index=True)
    fig = px.bar(bdf, x="Name", y="Severity", color="Type", title="Current bottleneck severity")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Compound failures are modelled: Ocean Lock + rail constraints can cause port decline; sluice + pump failure can cause catastrophic flooding.")

with tab4:
    st.subheader("Regional Competition")
    comp = pd.DataFrame([
        {"City": "Goole", "Port": s["port_activity"], "Road": max(20, 100 - s["traffic"]), "Land": 78, "Flood Resilience": s["flood_protection"], "Skills": s["health"]},
        {"City": "Hull", "Port": 88, "Road": 72, "Land": 55, "Flood Resilience": 55, "Skills": 78},
        {"City": "Doncaster", "Port": 0, "Road": 84, "Land": 82, "Flood Resilience": 80, "Skills": 60},
        {"City": "Selby", "Port": 0, "Road": 58, "Land": 35, "Flood Resilience": 76, "Skills": 58},
        {"City": "Scunthorpe", "Port": 15, "Road": 70, "Land": 70, "Flood Resilience": 64, "Skills": 62},
    ])
    st.dataframe(comp, use_container_width=True, hide_index=True)
    fig = px.line_polar(comp.melt(id_vars="City", var_name="Dimension", value_name="Score"), r="Score", theta="Dimension", color="City", line_close=True, title="Regional attractiveness profile")
    st.plotly_chart(fig, use_container_width=True)
    st.write("Unlocked strategic areas:")
    if s["unlocked"]:
        for u in s["unlocked"]:
            st.success(u)
    else:
        st.caption("No expansion areas unlocked yet.")

with tab5:
    st.subheader("Annual History")
    if s["history"]:
        hdf = pd.DataFrame(s["history"])
        st.dataframe(hdf.tail(15), use_container_width=True, hide_index=True)
        fig = px.line(hdf, x="year", y=["population", "employment"], title="Population and employment")
        st.plotly_chart(fig, use_container_width=True)
        fig2 = px.line(hdf, x="year", y=["budget", "satisfaction", "traffic", "flood_protection", "port_activity"], title="Council indicators")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.caption("Advance one year to generate the first annual report.")

    st.subheader("Event Log")
    for e in s["events"][:12]:
        st.write("• " + e)

with tab6:
    st.subheader("Prototype Design Basis")
    st.write("""
    V4 is based around a two-scale Goole map concept: a detailed local map and a schematic regional layer.
    The playable local model uses the nine terrain zones, eight infrastructure bottlenecks, flood defence logic,
    port capacity, rail/road corridors, unlockable areas and seven-era historic progression.
    """)
    st.write("""
    Next logical step: replace the table map with a proper interactive 2D tile map using pydeck, Folium or a custom
    HTML canvas component, then connect each cell to zone-level economics and flood depth.
    """)
