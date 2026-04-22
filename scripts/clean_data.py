import pandas as pd 
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

ELECTRICITY_FILE = DATA_DIR / "HS861 2010-.xlsx"
DATACENTER_FILE = DATA_DIR / "data_centers.csv"

ELECTRICITY_OUTPUT = DATA_DIR / "electricity_clean_2019_2024.csv"
FINAL_OUTPUT = DATA_DIR / "final_dataset.csv"

STATE_ABBR_TO_NAME = {
    "AL": "Alabama",
    "AK": "Alaska",
    "AZ": "Arizona",
    "AR": "Arkansas",
    "CA": "California",
    "CO": "Colorado",
    "CT": "Connecticut",
    "DC": "District Of Columbia",
    "DE": "Delaware",
    "FL": "Florida",
    "GA": "Georgia",
    "HI": "Hawaii",
    "IA": "Iowa",
    "ID": "Idaho",
    "IL": "Illinois",
    "IN": "Indiana",
    "KS": "Kansas",
    "KY": "Kentucky",
    "LA": "Louisiana",
    "MA": "Massachusetts",
    "MD": "Maryland",
    "ME": "Maine",
    "MI": "Michigan",
    "MN": "Minnesota",
    "MO": "Missouri",
    "MS": "Mississippi",
    "MT": "Montana",
    "NC": "North Carolina",
    "ND": "North Dakota",
    "NE": "Nebraska",
    "NH": "New Hampshire",
    "NJ": "New Jersey",
    "NM": "New Mexico",
    "NV": "Nevada",
    "NY": "New York",
    "OH": "Ohio",
    "OK": "Oklahoma",
    "OR": "Oregon",
    "PA": "Pennsylvania",
    "RI": "Rhode Island",
    "SC": "South Carolina",
    "SD": "South Dakota",
    "TN": "Tennessee",
    "TX": "Texas",
    "UT": "Utah",
    "VA": "Virginia",
    "VT": "Vermont",
    "WA": "Washington",
    "WI": "Wisconsin",
    "WV": "West Virginia",
    "WY": "Wyoming",
}


def clean_state_name(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.title()
    )

def load_electricity_data() -> pd.DataFrame:
    raw = pd.read_excel(
        ELECTRICITY_FILE,
        sheet_name="Total Electric Industry",
        header=None
    )

    #The row 2 (0-based index) contains the usable column names:  Year, STATE, then repeated groups for residential/commercial/etc.
    raw.columns = raw.iloc[2]
    raw = raw.iloc[3:].copy()

    # keeps only the first 6 columns
    raw = raw.iloc[:, :6].copy()

    # we rename residential Price column manually
    raw.columns = [
        "Year",
        "StateAbbr",
        "ResidentialRevenue",
        "ResidentialSales",
        "ResidentialCustomers",
        "ResidentialPrice",
    ]

    raw["Year"] = pd.to_numeric(raw["Year"], errors="coerce")
    raw["ResidentialPrice"] = pd.to_numeric(raw["ResidentialPrice"], errors="coerce")

    # we keep only 2019 -2024
    raw = raw[raw["Year"].between(2019, 2024, inclusive="both")].copy()

    # this converts abb. to full state names
    raw["State"] = raw["StateAbbr"].astype(str).str.strip().map(STATE_ABBR_TO_NAME)

    # this drop's rows that do not map 
    raw = raw.dropna(subset=["State", "Year", "ResidentialPrice"])

    elec = raw[["State", "Year", "ResidentialPrice"]].copy()
    elec["State"] = clean_state_name(elec["State"])
    elec = elec.sort_values(["State", "Year"]).reset_index(drop=True)

    return elec


def load_datacenter_data() -> pd.DataFrame:
    dc = pd.read_csv(DATACENTER_FILE)

    dc = dc.rename(columns={
        "Under Construction": "UnderConstruction"
    })

    dc = dc[["State", "Operational", "UnderConstruction", "Announced"]].copy()
    dc["State"] = clean_state_name(dc["State"])

    for col in ["Operational", "UnderConstruction", "Announced"]:
        dc[col] = pd.to_numeric(dc[col], errors="coerce").fillna(0)

    dc["Total"] = dc["Operational"] + dc["UnderConstruction"] + dc["Announced"]

    # UnderConstruction / Operational, with divide-by-zero protection
    dc["GrowthRatio"] = np.where(
        dc["Operational"] > 0,
        dc["UnderConstruction"] / dc["Operational"],
        0
    )

    return dc.sort_values("State").reset_index(drop=True)


def build_summary(elec: pd.DataFrame) -> pd.DataFrame:
    elec_2019 = (
        elec[elec["Year"] == 2019][["State", "ResidentialPrice"]]
        .rename(columns={"ResidentialPrice": "Price2019"})
    )
    
    elec_2024 = (
        elec[elec["Year"] == 2024][["State", "ResidentialPrice"]]
        .rename(columns={"ResidentialPrice": "Price2024"})
    )

    summary = elec_2019.merge(elec_2024, on="State", how="inner")
    summary["PctChange"] = (
        (summary["Price2024"] - summary["Price2019"]) / summary["Price2019"]
    ) * 100

    return summary.sort_values("State").reset_index(drop=True)


def main():
    elec = load_electricity_data()
    elec.to_csv(ELECTRICITY_OUTPUT, index=False)
    print(f"Saved: {ELECTRICITY_OUTPUT}")

    dc = load_datacenter_data()

    elec_summary = build_summary(elec)

    final_df = elec_summary.merge(dc, on="State", how="inner")
    final_df = final_df.sort_values("State").reset_index(drop=True)

    final_df.to_csv(FINAL_OUTPUT, index=False)
    print(f"Saved: {FINAL_OUTPUT}")

    print("\nElectricity cleaned preview:")
    print(elec.head())

    print("\nFinal merged preview:")
    print(final_df.head())

    print(f"\nYearly rows: {len(elec)}")
    print(f"Merged state rows: {len(final_df)}")


if __name__ == "__main__":
    main()