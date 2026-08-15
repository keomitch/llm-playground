#!/usr/bin/env python3
"""
Remap training data labels from old role codes to new merged/pruned role set.
Drops the 11 never-used roles entirely.
"""

import csv
from pathlib import Path

# Merge map from old → new (for roles that were merged)
MERGE_MAP = {
    "SY": "SG", "OR": "OG", "BR": "CN", "BD": "CN", "MD": "CS",
    "TR": "CS", "HR": "UN",
    # The rest from the full merge analysis
    "AM": "MD", "RH": "CS", "DG": "SB", "AJ": "MD", "LC": "GD",
    "TF": "CS", "AS": "SY", "RW": "CS", "PH": "CS", "PS": "LZ",
    "IV": "CS", "RN": "OR", "VF": "JY", "CO": "CN", "OC": "CN",
    "MR": "MZ", "FS": "AN", "CD": "CN", "TE": "AN", "NG": "CS",
    "IQ": "IP", "SI": "LZ", "CV": "IP", "ED": "WG", "PL": "AN",
    "RF": "XL", "CF": "JY", "CH": "OG", "FO": "FM", "PD": "RV",
    "VC": "LZ", "DN": "MD", "TP": "FR", "SZ": "MZ", "WI": "IP",
    "LK": "OL", "AC": "JY", "US": "UN", "NR": "OG", "CX": "OG",
    "VL": "EX", "BK": "DM", "DT": "CN", "PN": "AN", "SC": "IL",
    "TM": "BR", "DB": "DI", "PW": "WV", "FX": "WG", "MT": "DL",
    "SU": "UN", "TH": "ET", "AB": "BL", "ME": "CS", "AD": "AK",
    "EN": "DM", "RZ": "OG", "FP": "AL", "IN": "EX", "RC": "CT",
    "BC": "CT", "CY": "IP", "EP": "XF", "RG": "TR", "TL": "ST",
    "PV": "TR", "RS": "DM", "XP": "CS", "AR": "RV", "LS": "OL",
    "IC": "MZ", "DS": "DI", "MF": "XF", "PO": "XF", "EM": "WV",
    "AG": "CS", "AF": "ST", "TC": "RV", "CP": "OP", "RP": "EV",
    "GV": "WV", "SF": "WV", "SD": "CS", "BH": "IP", "RD": "CS",
    "SM": "EX", "CM": "OG", "VT": "WV", "PT": "IP", "RL": "RV",
    "SP": "WV", "SN": "OP", "DR": "RV", "IS": "EV", "TW": "BD",
    "EC": "FR", "FE": "WV", "FL": "CL", "CW": "CE", "UT": "UC",
    "IM": "BD", "IU": "EV", "LG": "OG", "AU": "OL", "AP": "OR",
    "FW": "JY", "XD": "EX", "AW": "DL",
}

# Roles that were pruned entirely (never used)
DROP_SET = {"DR", "EC", "IM", "IU", "LS", "RN", "SM", "SU", "US", "VF", "WI"}


def remap_data(input_file="synthetic_data.csv", output_file="synthetic_data_43.csv"):
    """Remap old role codes to new merged codes and drop pruned roles."""
    if not Path(input_file).exists():
        print(f"❌ Input file not found: {input_file}")
        return

    mapped_count = 0
    unmapped_count = 0
    dropped_count = 0
    unmapped_codes = set()

    with open(input_file, "r", encoding="utf-8") as infile, \
         open(output_file, "w", newline="", encoding="utf-8") as outfile:

        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            old_code = row.get("code", "").strip()

            # Drop pruned roles
            if old_code in DROP_SET:
                dropped_count += 1
                continue

            if old_code in MERGE_MAP:
                new_code = MERGE_MAP[old_code]
                row["code"] = new_code
                mapped_count += 1
            else:
                unmapped_count += 1
                unmapped_codes.add(old_code)

            writer.writerow(row)

    print(f"✅ Remapped and pruned data saved to {output_file}")
    print(f"   Mapped roles (merged): {mapped_count}")
    print(f"   Unmapped roles (kept as-is): {unmapped_count}")
    print(f"   Dropped roles (pruned): {dropped_count}")
    if unmapped_codes:
        print(f"   Unmapped codes: {', '.join(sorted(unmapped_codes))}")


if __name__ == "__main__":
    remap_data()
