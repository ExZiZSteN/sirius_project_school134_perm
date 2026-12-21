from typing import Any, Dict, List, Optional, Union

from rich import box
from rich.panel import Panel
from rich.console import Console
from rich.table import Table
from rich.text import Text

from models import Incident, TicketType, PRIORITY_RU, STATUS_RU, IMPACT_RU, URGENCY_RU



class IncidentUI:
    def __init__(self, console: Optional[Console] = None):
        self.console = console or Console()

    @staticmethod
    def _priority_color(priority_value: Optional[str]) -> str:
        mapping = {
            "Очень высокий": "bold red",
            "Высокий": "red",
            "Желтый": "yellow",
            "Зеленый": "green",
        }
        return mapping.get(priority_value or "", "cyan")

    @staticmethod
    def _to_dict(incident: Union[Incident, Dict[str, Any]]) -> Dict[str, Any]:
        if isinstance(incident, Incident):
            return incident.model_dump(mode="json")
        return dict(incident)

    @staticmethod
    def _format_optional(value: Optional[str], fallback: str = "- не указано") -> str:
        if value is None or not str(value).strip():
            return f"[dim]{fallback}[/dim]"
        return str(value).strip()

    @staticmethod
    def _translate_code(mapping: Dict[Any, str], raw_value: Optional[str], fallback: str = "-") -> str:
        if not raw_value:
            return fallback
        for enum_key, label in mapping.items():
            if enum_key.value == raw_value:
                return label
        return str(raw_value)


    def build_incident_panel(self, incident: Union[Incident, Dict[str, Any]], show: bool = True) -> Panel:
        data = self._to_dict(incident)

        inc_id = data.get("id", "N/A")
        ticket_type = data.get("ticket_type", "")
        priority = self._translate_code(PRIORITY_RU, data.get("priority", ""), fallback="-")
        status = self._translate_code(STATUS_RU, data.get("status", "-"), fallback="-")
        service = data.get("service", '-')
        impact = self._translate_code(IMPACT_RU, data.get("impact"), fallback="-")    
        urgency = self._translate_code(URGENCY_RU, data.get("urgency"), fallback="-")
        summary = data.get('summary', 'Без загаловка')
        description = data.get("description", '')

        border_style = self._priority_color(priority)
        type_label = "PROBLEM (Проблема)" if ticket_type == TicketType.PROBLEM.value else "INCIDENT (Инцидент)"

        meta_table = Table.grid(padding=(0, 2))
        meta_table.add_column(style="bold cyan", no_wrap=True)
        meta_table.add_column()
        meta_table.add_column(style="bold cyan", no_wrap=True)
        meta_table.add_column()

        problem_ref = self._format_optional(data.get("problem_id"), fallback="нет")
        meta_table.add_row("Тип:", f"[bold]{type_label}[/bold]", "Приоритет", f"[{border_style}]{priority or '-'}[/{border_style}]")
        meta_table.add_row("Статус:", f"[bold white]{status}[/bold white]", "Сервис:", f"[magenta]{service}[/magenta]")
        meta_table.add_row("Влияния:", str(impact), "Срочность:", str(urgency))
        meta_table.add_row("Связь с Problem:", problem_ref, "ID", f"[bold]{inc_id}[/bold]")

        steps: List[str] = data.get("resolution_steps") or []

        if steps:
            steps_text = '\n'.join(f"   [bold cyan]{idx}.[/bold cyan] {step}" for idx, step in enumerate(steps, start=1))
        else:
            steps_text = "  [dim]- шаги не заданы[/dim]"

        tags: List[str] = data.get("tags") or []
        tags_text = "".join(f"[on grey23][white] #{tag} [/white][/on grey23]" for tag in tags) if tags else "[dim]- нет тегов[/dim]"

        sections: List[str] = [
            f"[bold white]{summary}[/bold white]\n",
            f"[bold]Описание:[/bold]\n{description}\n",
            f"[bold yellow]Обходное решение (Workaround):[/bold yellow]\n{self._format_optional(data.get('workaround'))}\n",
            f"[bold green]Корневая причина (Root Cause):[/bold green]\n{self._format_optional(data.get('root_cause'))}\n",
            f"[bold blue]Постоянное решение (Permanent Fix):[/bold blue]\n{self._format_optional(data.get('permanent_fix'))}\n",
            f"[bold]Шаги диагностики и восстановления:[/bold]\n{steps_text}\n",
            f"[bold]Теги:[/bold] {tags_text}",
        ]

        body_renderable = Table.grid(padding=(0, 0))
        body_renderable.add_row(meta_table)
        body_renderable.add_row(Text.from_markup("\n" + "\n".join(sections)))

        title = Text.assemble(
            ("* ", border_style),
            (f"{inc_id}", "bold white"),
            (" * ", "dim"),
            (f"{priority or "Без приоритета"}", border_style)
        )

        return Panel(
            body_renderable,
            title=title,
            title_align="left",
            subtitle=f"Статус: {status}",
            subtitle_align="right",
            border_style=border_style,
            box=box.ROUNDED,
            padding=(1, 2),
            expand=False,
        )

    def show_incident(self, incident: Union[Incident, Dict[str, Any]]) -> Panel:
        panel = self.build_incident_panel(incident)
        self.console.print(panel)
        return panel

if __name__ == "__main__":
    sample_incident = {
        "id": "INC-001",
        "ticket_type": "incident",
        "summary": "Обрыв IPsec VPN-туннеля между центральным офисом и филиалом",
        "description": "С 09:30 пропала связность с подсетью филиала 10.24.0.0/16. В логах маршрутизатора зафиксированы ошибки фазы IKEv2 и таймауты DPD.",
        "service": "site-to-site-vpn",
        "impact": "HIGH",
        "urgency": "HIGH",
        "priority": "HIGH",
        "status": "RESOLVED",
        "workaround": "Временно перенаправить критичный трафик филиала через резервный WireGuard-туннель.",
        "resolution_steps": [
            "Проверить доступность внешнего IP-адреса шлюза филиала через ping и traceroute.",
            "Перезапустить сессию IPsec VPN и проверить прохождение трафика.",
        ],
        "root_cause": "Рассинхронизация времени (NTP drift) на шлюзе филиала после перезагрузки.",
        "permanent_fix": "Настроить резервный NTP-сервер и мониторинг рассинхронизации времени.",
        "problem_id": None,
        "tags": ["vpn", "ipsec", "ikev2", "branch"],
    }
    ui = IncidentUI()
    ui.show_incident(incident=sample_incident)