from typing import Any, Dict, List, Optional, Union, Sequence

from rich import box
from rich.panel import Panel
from rich.console import Console
from rich.table import Table
from rich.text import Text

from models import IncidentCard, PRIORITY_RU, STATUS_RU, IMPACT_RU, URGENCY_RU


IncidentLike = Union[IncidentCard, Dict[str, Any]]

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
    def _status_color(status_code: Optional[str]) -> str:
        mapping = {
            "OPEN": "bold red",
            "IN_PROGRESS": "yellow",
            "KNOWN_ERROR": "magenta",
            "RESOLVED": "green",
            "COMPLETED": "green",
            "CLOSED": "dim",
        }
        return mapping.get((status_code or "").upper(), "white")

    @staticmethod
    def _to_dict(incident: Union[IncidentCard, Dict[str, Any]]) -> Dict[str, Any]:
        if isinstance(incident, IncidentCard):
            return incident.model_dump(mode="json")
        return dict(incident)

    @staticmethod
    def _format_optional(value: Optional[str], fallback: str = "- не указано") -> str:
        if value is None or not str(value).strip():
            return f"[dim]{fallback}[/dim]"
        return str(value).strip()

    @staticmethod
    def _translate_code(mapping: Dict[Any, str], raw_value: Optional[str], fallback: str = "-") -> str:
        return mapping[raw_value]


    def build_incidents_table(self, incidents: Sequence[IncidentLike], title: str = "Список инцидентов и проблем") -> Table:
        table = Table(title=title, box=box.ROUNDED, header_style="bold cyan", expand=True)
        table.add_column("ID", style="bold white", no_wrap=True, width=10)
        table.add_column("Тип", no_wrap=True, width=8)
        table.add_column("Приоритет", no_wrap=True, width=15)
        table.add_column("Статус",  no_wrap=True, width=15)
        table.add_column("Сервис", style="magenta", no_wrap=True, ratio=1)
        table.add_column("Краткое описание", ratio=3)
        table.add_column("Теги", ratio=1)

        if not incidents:
            table.add_row("-", '-', '-', '-', '-', "[dim]Нет данных[/dim]", '-')
            return table

        for item in incidents:
            data = self._to_dict(item)
            inc_id = str(data.get("id") or "N/A")

            ticket_type = str(data.get("ticket_type") or "N/A")
            type_badge = ("[bold cyan]PRB[/bold cyan]" if ticket_type == "problem" else "[bold cyan]INC[/bold cyan]")

            priority_raw = data.get("priority")
            priority_label = self._translate_code(PRIORITY_RU, priority_raw, fallback='-')
            priority_style = self._priority_color(priority_label)

            status_raw = data.get("status")
            status_label = self._translate_code(STATUS_RU, status_raw, fallback='-')
            status_style = self._status_color(str(status_raw))

            service = str(data.get("service") or '-')
            summary = str(data.get("summary") or "Без загаловка")

            tags: List[str] = data.get("tags") or []
            tags_str = " ".join(f"#{tag}" for tag in tags[:3]) if tags else "[dim]-[/dim]"

            table.add_row(
                inc_id,
                type_badge,
                f"[{priority_style}]{priority_label}[/{priority_style}]",
                f"[{status_style}]{status_label}[/{status_style}]",
                service,
                summary,
                tags_str,
            )
        return table


    def show_incidents_table(
        self,
        incidents: Sequence[IncidentLike],
        title: str = "Список инцидентов и проблем",
    ) -> Table:
        table = self.build_incidents_table(incidents, title=title)
        self.console.print(table)
        return table

    def build_incident_panel(self, incident: Union[IncidentCard, Dict[str, Any]], show: bool = True) -> Panel:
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
        type_label = "PROBLEM (Проблема)" if ticket_type == "problem" else "INCIDENT (Инцидент)"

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

    def show_incident(self, incident: Union[IncidentCard, Dict[str, Any]]) -> Panel:
        panel = self.build_incident_panel(incident)
        self.console.print(panel)
        return panel

if __name__ == "__main__":
    SAMPLE_INCIDENTS: List[Dict[str, Any]] = [
        {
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
            "problem_id": "PRB-010",
            "tags": ["vpn", "ipsec", "ikev2", "branch"],
        },
        {
            "id": "INC-002",
            "ticket_type": "incident",
            "summary": "Ошибка 502 при оплате картой в личном кабинете",
            "description": "Таймауты при обращении шлюза к payments-api во время пиковой нагрузки.",
            "service": "payments-api",
            "impact": "CRITICAL",
            "urgency": "HIGH",
            "priority": "CRITICAL",
            "status": "IN_PROGRESS",
            "workaround": "Выполнить rolling restart подов payments-api.",
            "resolution_steps": ["Проверить пул соединений к БД.", "Перезапустить проблемный pod."],
            "root_cause": None,
            "permanent_fix": None,
            "problem_id": None,
            "tags": ["502", "payments", "timeout"],
        },
        {
            "id": "PRB-010",
            "ticket_type": "problem",
            "summary": "Периодический дрейф часов на шлюзах филиалов",
            "description": "Повторяющийся сбой аутентификации VPN после обновления прошивки.",
            "service": "edge-routers",
            "impact": "MEDIUM",
            "urgency": "LOW",
            "priority": "LOW",
            "status": "KNOWN_ERROR",
            "workaround": "Синхронизация времени через chrony.",
            "resolution_steps": ["Собрать диагностику с 3 филиалов."],
            "root_cause": "Некорректный пул NTP в шаблоне конфигурации.",
            "permanent_fix": "Обновить роль настройки NTP.",
            "problem_id": None,
            "tags": ["ntp", "routers"],
        },
    ]
    ui = IncidentUI()
    ui.show_incidents_table(incidents=SAMPLE_INCIDENTS)
    ui.console.print()
    ui.show_incident(incident=SAMPLE_INCIDENTS[0])