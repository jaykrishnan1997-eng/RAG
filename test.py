python - <<'PY'
import json

path = "data/processed/index_file.json"

with open(path) as f:
    data = json.load(f)

print("Type:", type(data))
print("Entries:", len(data))

if isinstance(data, dict):
    print("Keys:", list(data.keys())[:20])
    first = next(iter(data.values()), None)
else:
    first = data[0] if data else None

print("\nFirst entry:")
print(first)
PY
