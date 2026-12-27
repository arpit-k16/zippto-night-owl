"""Scenario arithmetic behind the CFO memo, using only published aggregates."""
from dashboard.metrics import read

# Assigned users by city (control, free delivery), from the balance table in
# reports/experiment_results.md. The aggregates only hold buyers, not assignees.
ASSIGNED = {"Bengaluru": (7119, 7255), "Gurugram": (3798, 3729),
            "Hyderabad": (3731, 3727), "Mumbai": (6254, 6387)}
PAUSE = ("Gurugram", "Hyderabad")
STORE_COST = 2300
NIGHTS = 56


def cities():
    night = read("metrics").query("band == 'Night'")
    out = {}
    for city, (control_n, free_n) in ASSIGNED.items():
        rows = night[night.city == city]
        control = rows[rows.arm == "Control"]
        stores = rows.store.nunique()
        fixed = rows.fixed.sum()
        variable = control.cm.sum() + control.fixed.sum()
        scale = (control_n + free_n) / control_n
        out[city] = {
            "stores": stores,
            "orders_per_store_night": rows.orders.sum() / (stores * NIGHTS),
            "today": rows.cm.sum(),
            # Every assigned customer behaves like the control group.
            "standard_fee": variable * scale - fixed,
            "standard_fee_orders_per_store_night": control.orders.sum() * scale / (stores * NIGHTS),
            "break_even_today": STORE_COST / ((rows.cm.sum() + fixed) / rows.orders.sum()),
            "break_even_standard_fee": STORE_COST / (variable / control.orders.sum()),
        }
    return out


def scenarios(data=None):
    data = data or cities()
    keep = [c for c in data if c not in PAUSE]
    return {
        "Continue as today": sum(v["today"] for v in data.values()),
        "Standard fee for everyone": sum(v["standard_fee"] for v in data.values()),
        "Pause Gurugram and Hyderabad nights": sum(data[c]["today"] for c in keep),
        "Both actions": sum(data[c]["standard_fee"] for c in keep),
    }


if __name__ == "__main__":
    data = cities()
    for city, values in data.items():
        print(city, {k: round(v, 1) for k, v in values.items()})
    for name, value in scenarios(data).items():
        print(f"{name}: ₹{value:,.0f}")
