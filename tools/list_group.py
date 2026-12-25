"""What the list wants of a group. Usage: python3 tools/list_group.py interior.decor [group ...]"""
import csv, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
done = {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "objects", "objects", "*", "*.json"))}
for row in csv.DictReader(open(os.path.join(ROOT, "reference", "objects.csv"), encoding="utf-8-sig"), delimiter=";"):
    if row["group"] in sys.argv[1:]:
        today = f" | today: {row['today_kind']} {row['today_w_m']} x {row['today_d_m']} x {row['today_h_m']} m ({row['today_in']})" if row["today_kind"] else ""
        print(f"{'done ' if row['id'] in done else ''}{row['id']} | {row['name_pt']} | {row['place']} | {row['parameters']}{today}")
