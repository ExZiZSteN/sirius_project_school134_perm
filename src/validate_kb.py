import json
from pydantic import ValidationError
from pathlib import Path
from typing import List, Optional
from models import IncidentCard

class ValidateKnowledgeBase:
    def __init__(self):
        self.validated_items: List[IncidentCard] = []
        self.errors: List[str] = []


    def validate_id(self, id_value: str, ticket_type: Optional[str], source_name: str):
        if ticket_type  == "problem" and not id_value.startswith("PRB-"):
            msg = f"[{source_name}] Запись '{id_value}' имеет некорректный 'id'. Правельный вид 'PRB-...'"
            self.errors.append(msg)
            return msg
        elif ticket_type  == "incident" and not id_value.startswith("INC-"):
            msg = f"[{source_name}] Запись '{id_value}' имеет некорректный 'id'. Правельный вид 'INC-...'"
            self.errors.append(msg)
            return msg
        return None

    def validate_file(self, file_path: Path) -> List[IncidentCard]:
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден {file_path}")

        with file_path.open('r', encoding='utf-8') as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, list):
            raise ValueError(f"В файле {file_path.name} корневым элементом должен быть список [ ... ]")
        
        file_items: List[IncidentCard] = []
        file_errors: List[str] = []

        for index, item in enumerate(raw_data):
            item_id = item.get("id", f"<Без id, индекс {index}") if isinstance(item, dict) else f"<индекс {index}>"
            ticket_type = item.get("ticket_type") if isinstance(item, dict) else None
            id_error = self.validate_id(item_id, ticket_type, file_path.name)
            if id_error:
                file_errors.append(id_error)
            try:
                record = IncidentCard.model_validate(item)

                for field_name in ("id", "summary", "description", "service"):
                    value =  getattr(record, field_name)
                    if not value or not value.strip():
                        err = f"[{file_path.name}] Запись '{item_id}': поле '{field_name}' не должно быть пустым."
                        self.errors.append(err)
                        file_errors.append(err)

                file_items.append(record)

            except ValidationError as exc:
                err = f"[{file_path.name}] Ошибка валидации в записи '{item_id}':\n{exc}"
                self.errors.append(err)
                file_errors.append(err)

        if file_errors:
            raise ValueError("\n\n".join(file_errors))

        self.validated_items.extend(file_items)
        return file_items

    def validate_all(self) -> None:
            root_dir = Path(__file__).resolve().parent.parent
            data_dir = root_dir / "data"
            output_path = data_dir / "incidents_kb.json"

            existing_files = [
                data_dir / "kb_group_b.json"
            ]

            all_records: List[IncidentCard] = []
            seen_ids = set()

            for existing_file in existing_files:
                records = self.validate_file(existing_file)
                for rec in records:
                    if rec.id in seen_ids:
                        raise ValueError(f"Обнаружен дублирующийся id '{rec.id}' в файле {existing_file.name}")
                    seen_ids.add(rec.id)
                    all_records.append(rec)
                print(f"OK: {existing_file.name} — проверено карточек: {len(records)}")

            output_path.parent.mkdir(parents=True, exist_ok=True)
            serialized = [rec.model_dump(mode="json") for rec in all_records]

            with output_path.open("w", encoding="utf-8") as f:
                json.dump(serialized, f, ensure_ascii=False, indent=2)

            print(f"\nГотово! Итоговая база сохранена в {output_path} (всего записей: {len(all_records)}).")

if __name__ == "__main__":
    ValidateKnowledgeBase().validate_all()