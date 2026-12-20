import json
import sys

from pydantic import ValidationError

from src.models import IncidentCard

path = sys.argv[1] if len(sys.argv) > 1 else "data/incidents_kb.json"

with open(path, encoding="utf-8") as f:
    cards = json.load(f)

errors = 0
for number, card in enumerate(cards, start=1):
    name = card.get("id", f"карточка №{number}")
    try:
        IncidentCard(**card)
        print(f"OK     {name}")
    except ValidationError as e:
        errors += 1
        print(f"ОШИБКА {name}")
        for err in e.errors():
            field = ".".join(str(p) for p in err["loc"])
            print(f"   - {field}: {err['msg']}")

print(f"\nВсего: {len(cards)}, с ошибками: {errors}")
sys.exit(1 if errors else 0)