# Goole: The Long Game — V4 Streamlit Prototype

A playable strategy prototype for a serious council-led city, transport, port, flood and logistics simulation set in Goole, East Yorkshire.

## What is new in V4

This version is built around the uploaded map design specification:

- 9 terrain zones
- 8 infrastructure bottlenecks
- 7 historical eras from 1850 to 2050
- Port, road, rail, drainage and flood interactions
- Unlockable expansion areas
- Regional competition with Hull, Doncaster, Selby and Scunthorpe
- Annual council decisions
- Random events
- Save/load via JSON
- Win/lose conditions
- More serious dashboard-style UI

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py` — full playable prototype
- `requirements.txt` — Python dependencies
- `README.md` — this file

## Suggested next development stage

1. Replace the table-based map with a clickable 2D grid or pydeck map.
2. Add individual asset cards for Ocean Lock, Dutch River Sluice, pump stations and rail corridors.
3. Add campaign missions for each era.
4. Add proper planning applications and consultation events.
5. Add JSON-based modding for eras, zones, actions and events.
