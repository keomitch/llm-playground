#!/usr/bin/env python3
"""
Analyse the training data for the Conductor.
Now includes detection of roles that were NEVER used.

Usage:
    python analyse_training_data.py [--file PATH] [--top N] [--show-missing]

Options:
    --file PATH      Path to the CSV file (default: conductor_data.csv)
    --top N          Show top N roles (default: all)
    --show-missing   Show roles that never appear in the data
"""

import csv
import argparse
from collections import Counter
from pathlib import Path

# --- Import the full role set from roles.py ---
try:
    from roles import ROLES, SAGE_CODE
    ALL_ROLE_CODES = list(ROLES.keys()) + [SAGE_CODE]
except ImportError:
    # Fallback if roles.py is not available
    print("⚠️ Could not import roles.py. Using a minimal role set.")
    ALL_ROLE_CODES = [
        "DF", "OR", "OL", "FR", "SI", "PO", "CT", "EX", "SY", "ST",
        "OG", "CL", "DL", "FM", "CG", "CX", "CD", "SM", "SD", "NR",
        "RG", "OC", "CO", "AL", "BL", "HR", "IN", "UN", "CS", "CP",
        "AB", "SU", "AK", "CV", "OP", "FO", "TR", "CN", "WV", "ET",
        "BD", "RN", "FL", "DR", "CR", "LK", "BR", "CH", "CD", "CY",
        "TM", "CM", "EP", "AR", "UT", "VC", "RL", "AS", "CR", "PR",
        "MR", "EC", "RS", "RP", "CS", "SM", "FP", "SF", "RF", "DS",
        "PV", "TW", "PD", "QS", "IM", "IV", "RV", "SB", "DC", "DM",
        "PT", "AG", "US", "DB", "CH", "CF", "OP", "CT", "NG", "DN",
        "RP", "AU", "VF", "WI", "RC", "SC", "DT", "UC", "DI", "HA",
        "IN", "EX", "SC", "PR", "IQ", "CE", "VL", "CF", "SB", "CR",
        "AC", "CR", "AD", "AP", "EN", "SN", "RT", "LG", "JY", "RZ",
        "XL", "AF", "RP", "DG", "LG", "CH", "TL", "SI", "EM", "AD",
        "TF", "CV", "TP", "TC", "LZ", "CS", "PS", "TR", "AJ", "MD",
        "MT", "ME", "IP", "RN", "PH", "RH", "RD", "CS", "RW", "ED",
        "AM", "RV", "PD", "RF", "AN", "WG", "GD", "TH", "BC", "CR",
        "ST", "LC", "ED", "RT", "PL", "FS", "SC", "SZ", "FX", "PN",
        "MR", "TE", "MZ", "IC", "IS", "XF", "IL", "DM", "EV", "SP",
        "BK", "ST", "CW", "SP", "BH", "FE", "IU", "LS", "EM", "AR",
        "SU", "MF", "AP", "IS", "EN", "RD", "XD", "XP", "VT", "RL",
        "UT", "VC", "GV", "PW", "FW", "AW", "SG"
    ]


def get_role_name(code):
    """Get role name from roles.py if available."""
    try:
        from roles import ROLES, SAGE_ROLE
        if code == "SG":
            return SAGE_ROLE.get("name", "Sage")
        role = ROLES.get(code, {})
        return role.get("name", code)
    except:
        return code


def analyse_file(filepath, top_n=None, show_missing=False):
    """Analyse the CSV and print statistics."""
    if not Path(filepath).exists():
        print(f"❌ File not found: {filepath}")
        return

    print(f"📊 Analysing: {filepath}\n")

    # Read the CSV
    rows = []
    timestamps = []
    contexts = []
    codes = []

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
            timestamps.append(row.get("timestamp", ""))
            contexts.append(row.get("context", ""))
            codes.append(row.get("code", ""))

    total = len(rows)
    if total == 0:
        print("⚠️ The file is empty.")
        return

    # 1. Total examples
    print(f"📦 Total examples: {total}")

    # 2. Unique roles in data
    present_roles = set(codes)
    print(f"🎭 Unique roles in data: {len(present_roles)}")

    # 3. Total roles in system
    total_roles = len(ALL_ROLE_CODES)
    print(f"📋 Total roles in system: {total_roles}")

    # 4. Never-used roles
    never_used = set(ALL_ROLE_CODES) - present_roles
    if never_used:
        print(f"\n❌ Roles NEVER used: {len(never_used)}")
        # Sort for clean output
        for code in sorted(never_used):
            name = get_role_name(code)
            print(f"   [{code}] {name}")
    else:
        print("\n✅ All roles appear at least once!")

    # 5. Role counts (sorted by frequency)
    role_counts = Counter(codes)
    print("\n📋 Role distribution (count, percentage):")
    for code, count in role_counts.most_common(top_n):
        pct = (count / total) * 100
        name = get_role_name(code)
        print(f"   [{code}] {name}: {count:5d} ({pct:5.1f}%)")

    if top_n and len(role_counts) > top_n:
        print(f"   ... and {len(role_counts) - top_n} more roles")

    # 6. Context length statistics
    if contexts:
        context_lens = [len(c) for c in contexts]
        avg_len = sum(context_lens) / len(context_lens)
        max_len = max(context_lens)
        min_len = min(context_lens)
        print(f"\n📏 Context length (characters):")
        print(f"   Average: {avg_len:.0f}")
        print(f"   Min:     {min_len}")
        print(f"   Max:     {max_len}")

    # 7. Timestamp range (if present)
    valid_timestamps = [ts for ts in timestamps if ts.strip()]
    if valid_timestamps:
        try:
            first = min(valid_timestamps)
            last = max(valid_timestamps)
            print(f"\n🕐 Timestamp range:")
            print(f"   First: {first}")
            print(f"   Last:  {last}")
        except:
            print("\n⚠️ Could not parse timestamps.")

    # 8. Sample contexts (first 5)
    print("\n📝 Sample contexts (first 5):")
    for i, ctx in enumerate(contexts[:5]):
        preview = ctx[:80] + "..." if len(ctx) > 80 else ctx
        print(f"   {i+1}. {preview}")

    # 9. Show missing roles if requested
    if show_missing and never_used:
        print("\n🔴 NEVER-USED ROLES (simple list):")
        print(", ".join(sorted(never_used)))

    print("\n✅ Analysis complete.")


def main():
    parser = argparse.ArgumentParser(description="Analyse Conductor training data")
    parser.add_argument("--file", default="conductor_data.csv",
                        help="Path to the CSV file (default: conductor_data.csv)")
    parser.add_argument("--top", type=int, default=None,
                        help="Show top N roles (default: all)")
    parser.add_argument("--show-missing", action="store_true",
                        help="Show roles that never appear in the data")
    args = parser.parse_args()

    analyse_file(args.file, args.top, args.show_missing)


if __name__ == "__main__":
    main()
