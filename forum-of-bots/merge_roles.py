#!/usr/bin/env python3
"""
Merger analysis for roles.

Compares never‑used roles against used roles and finds the best match.
Identifies which roles should merge, and which are completely missing.

Usage:
    python merge_roles.py [--data FILE] [--output FILE]

Options:
    --data FILE      Path to the CSV file (default: synthetic_data.csv)
    --output FILE    Output file for merge map (default: merge_map.txt)
"""

import csv
import argparse
import re
from collections import Counter
from pathlib import Path
from difflib import SequenceMatcher

# --- Import roles ---
try:
    from roles import ROLES, SAGE_CODE
    ALL_ROLE_CODES = list(ROLES.keys()) + [SAGE_CODE]
    ROLE_DATA = dict(ROLES)
    ROLE_DATA[SAGE_CODE] = {
        "name": "Sage",
        "verb": "Synthesize and Close",
        "description": "Reads the entire conversation and produces a final, structured summary..."
    }
except ImportError:
    print("❌ Could not import roles.py. Please run from the project directory.")
    exit(1)


def get_role_info(code):
    """Get the name, verb, and description for a role."""
    role = ROLE_DATA.get(code, {})
    return {
        "code": code,
        "name": role.get("name", code),
        "verb": role.get("verb", ""),
        "description": role.get("description", "")
    }


def similarity_score(a, b):
    """Calculate similarity between two strings."""
    if not a or not b:
        return 0.0
    # Combine name, verb, and description for better matching
    a_text = f"{a.get('name', '')} {a.get('verb', '')} {a.get('description', '')}"
    b_text = f"{b.get('name', '')} {b.get('verb', '')} {b.get('description', '')}"
    return SequenceMatcher(None, a_text.lower(), b_text.lower()).ratio()


def find_best_merge(unused_code, used_codes):
    """Find the best used role to merge an unused role into."""
    unused_info = get_role_info(unused_code)
    best = None
    best_score = 0.0

    for used_code in used_codes:
        used_info = get_role_info(used_code)
        score = similarity_score(unused_info, used_info)
        if score > best_score:
            best_score = score
            best = used_code

    return best, best_score


def get_used_roles_from_data(data_file):
    """Extract used role codes from the training data."""
    if not Path(data_file).exists():
        print(f"❌ File not found: {data_file}")
        return set()

    used_codes = set()
    with open(data_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            code = row.get("code", "").strip()
            if code:
                used_codes.add(code)
    return used_codes


def main():
    parser = argparse.ArgumentParser(description="Merger analysis for roles")
    parser.add_argument("--data", default="synthetic_data.csv",
                        help="Path to the training data CSV (default: synthetic_data.csv)")
    parser.add_argument("--output", default="merge_map.txt",
                        help="Output file for merge map (default: merge_map.txt)")
    args = parser.parse_args()

    # Get used roles from data
    used_codes = get_used_roles_from_data(args.data)
    if not used_codes:
        print("⚠️ No used roles found. Check your data file.")
        return

    print(f"📊 Used roles: {len(used_codes)}")
    print(f"📋 Total roles: {len(ALL_ROLE_CODES)}")

    # Identify never‑used roles
    never_used = set(ALL_ROLE_CODES) - used_codes
    print(f"🔴 Never‑used roles: {len(never_used)}")

    # Map each never‑used role to its best match
    merge_map = []
    missing = []

    for code in sorted(never_used):
        best, score = find_best_merge(code, used_codes)
        info = get_role_info(code)
        if score > 0.3:  # Threshold for meaningful similarity
            merge_map.append({
                "unused": code,
                "unused_name": info["name"],
                "best_match": best,
                "best_match_name": get_role_info(best)["name"] if best else "None",
                "score": score
            })
        else:
            missing.append({
                "code": code,
                "name": info["name"],
                "verb": info["verb"],
                "description": info["description"]
            })

    # Sort by score (highest first)
    merge_map.sort(key=lambda x: x["score"], reverse=True)

    # --- Print results ---
    print("\n" + "=" * 70)
    print("MERGE MAP: Never‑used roles → Best used role")
    print("=" * 70)

    if merge_map:
        print(f"\n🔄 Roles to MERGE ({len(merge_map)}):")
        print("-" * 70)
        for m in merge_map:
            print(f"   [{m['unused']}] {m['unused_name']} → [{m['best_match']}] {m['best_match_name']}  (score: {m['score']:.2f})")
    else:
        print("\n✅ No roles to merge.")

    # --- Missing roles ---
    print("\n" + "=" * 70)
    print(f"MISSING ROLES: Never‑used roles with no good match ({len(missing)})")
    print("=" * 70)

    if missing:
        print("\n❌ These roles have no close match in the used set:")
        for m in missing:
            print(f"   [{m['code']}] {m['name']}")
            print(f"        Verb: {m['verb']}")
            print(f"        Description: {m['description'][:80]}...")
            print()
    else:
        print("\n✅ All roles have a good match!")

    # --- Write to file ---
    with open(args.output, "w", encoding="utf-8") as f:
        f.write("MERGE MAP: Never‑used roles → Best used role\n")
        f.write("=" * 70 + "\n\n")

        if merge_map:
            f.write(f"🔄 Roles to MERGE ({len(merge_map)}):\n")
            for m in merge_map:
                f.write(f"   [{m['unused']}] {m['unused_name']} → [{m['best_match']}] {m['best_match_name']}  (score: {m['score']:.2f})\n")

        f.write("\n" + "=" * 70 + "\n")
        f.write(f"MISSING ROLES ({len(missing)}):\n")
        f.write("=" * 70 + "\n")

        for m in missing:
            f.write(f"\n[{m['code']}] {m['name']}\n")
            f.write(f"   Verb: {m['verb']}\n")
            f.write(f"   Description: {m['description']}\n")

    print(f"\n📝 Merge map saved to: {args.output}")

    # --- Summary ---
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"   Total never‑used roles: {len(never_used)}")
    print(f"   Roles with good match: {len(merge_map)}")
    print(f"   Roles with no match: {len(missing)}")
    print(f"   Used roles: {len(used_codes)}")
    print(f"   Merged role set size: {len(used_codes) + len(missing)}")

    if missing:
        print("\n💡 Recommendation:")
        print("   - Merge the {len(merge_map)} roles with good matches.")
        print("   - Keep the {len(missing)} missing roles as unique roles.")
        print("   - Your final role set would be approximately {len(used_codes) + len(missing)} roles.")


if __name__ == "__main__":
    main()
