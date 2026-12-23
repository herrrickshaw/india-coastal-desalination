"""Screening model behind the Tamil Nadu desalination assessment (TAMIL_NADU.md).

Population: Census 2011, DES Tamil Nadu handbook. Everything else marked
"assumption" is a planning assumption, not a measurement.
"""

# (total, urban), 2011 districts
CHENNAI_REGION = {
    "Chennai": (4646732, 4646732),
    "Thiruvallur": (3728104, 2428395),
    "Kancheepuram": (3998252, 2538336),
}
OTHER_COASTAL = {
    "Cuddalore": (2605914, 885189),
    "Viluppuram": (3458873, 519088),
    "Thanjavur": (2405890, 851359),
    "Nagapattinam": (1616450, 364624),
    "Thiruvarur": (1264277, 257795),
    "Pudukkottai": (1618345, 316354),
    "Ramanathapuram": (1353445, 410699),
    "Thoothukudi": (1750176, 876802),
    "Tirunelveli": (3077233, 1520229),
    "Kanniyakumari": (1870374, 1539802),
}

LOSSES = 1.2                # assumption
AVAILABILITY = 0.85         # assumption
URBAN_2035 = 46200 / 34917  # interpolated from state urban projection (thousands)
RURAL_2035 = (78070 - 46200) / (72147 - 34917)


def coastal_demand_2035():
    """Demand in MLD that desalination could reach."""
    urban = sum(u for _, u in OTHER_COASTAL.values())
    rural = sum(t for t, _ in OTHER_COASTAL.values()) - urban
    return {
        "chennai_region": 32 * 28.317 / 365 * 1000,  # WRD: 32 TMC by 2035
        "other_urban": urban * URBAN_2035 * 135 * LOSSES / 1e6,
        "other_industry": 150,                        # assumption
        "rural_excluded": rural * RURAL_2035 * 55 * LOSSES / 1e6,
    }


def cost_per_m3(capex_cr_per_mld, wacc, years, kwh, price, other_om):
    annuity = wacc / (1 - (1 + wacc) ** -years)
    capital = capex_cr_per_mld * 1e7 * annuity / (365 * 1000 * AVAILABILITY)
    return capital + kwh * price + other_om


def river_water_freed():
    """River source audit, MLD (design capacity or stated requirement)."""
    group_a = {"Veeranam (Chennai)": 180, "Thoothukudi city": 66,
               "Thoothukudi industry": 28, "Cuddalore city": 5.5}
    group_b = {"Ramanathapuram CWSS": 100, "Ramanathapuram-Dindigul (half)": 70,
               "Nagapattinam": 93, "Tiruvarur": 32,
               "Cuddalore phase I": 29, "Chidambaram": 17}
    a, b = sum(group_a.values()), sum(group_b.values())
    return {"low": a, "central": a + b / 2, "high": a + b}


# All coastal states (ALL_COASTAL_STATES.md). Both tables are judgement ranges.
CAPACITY_2035_MLD = {  # (low, high)
    "Tamil Nadu": (2200, 2200), "Gujarat": (800, 1200),
    "Maharashtra": (400, 1000), "Andhra Pradesh": (200, 500),
    "Odisha": (100, 200), "Puducherry": (100, 150), "Karnataka": (30, 100),
    "Kerala": (0, 50), "Islands": (0, 25),
}
FREED_MLD = {  # (low, high); all other states zero
    "Gujarat Saurashtra-Kutch towns": (270, 600),
    "Gujarat coastal industry": (100, 340), "Gujarat Surat-Hazira": (0, 200),
    "Tamil Nadu": (280, 620), "Andhra Pradesh Vizag industry": (0, 90),
}


def all_states():
    cap = [sum(v[i] for v in CAPACITY_2035_MLD.values()) for i in (0, 1)]
    freed = [sum(v[i] for v in FREED_MLD.values()) for i in (0, 1)]
    central = sum(freed) / 2
    twh = [c * 1000 * AVAILABILITY * 365 * k / 1e9 for c, k in zip(cap, (3.5, 4.0))]
    capex = [cap[0] * 9, cap[1] * 12]  # Rs crore
    return {"capacity_mld": cap, "freed_mld": freed, "freed_central_mld": central,
            "freed_central_mcm": central * 365 / 1000, "power_twh": twh,
            "capex_crore": capex}


if __name__ == "__main__":
    for name, mld in coastal_demand_2035().items():
        print(f"{name:16s} {mld:7.0f} MLD")
    print("cost low/high Rs/m3: %.0f / %.0f" % (
        cost_per_m3(9, .06, 20, 3.5, 7, 8), cost_per_m3(12, .10, 20, 4, 8, 10)))
    for name, mld in river_water_freed().items():
        mcm = mld * 365 / 1000
        print(f"freed {name:8s} {mld:4.0f} MLD  {mcm:4.0f} MCM  {mcm / 28.317:.1f} TMC")
    power = 2200 * 1000 * AVAILABILITY * 3.75 * 365 / 1e9
    print(f"power at 2200 MLD: {power:.1f} TWh a year")
    print("all coastal states:")
    for name, value in all_states().items():
        print(f"  {name}: {value}")
