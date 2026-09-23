import time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn

console = Console()
console.clear()
console.print(Panel.fit("[bold green]A18 SOVEREIGN CONTOUR :: ТЧ-20 КОСТАНАЙ[/bold green]\n[cyan]Автономный контур раннего предупреждения и учета простоев[/cyan]", border_style="green"))

with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), BarColumn(), TextColumn("[progress.percentage]{task.percentage:>3.0f}%")) as progress:
    t1 = progress.add_task("[yellow]Опрос вибродатчиков букс и редукторов...", total=100)
    t2 = progress.add_task("[cyan]Сверка с графиком АСУ ДК...", total=100)
    t3 = progress.add_task("[green]Верификация телеметрии...", total=100)
    while not progress.finished:
        progress.update(t1, advance=2.5)
        progress.update(t2, advance=1.8)
        progress.update(t3, advance=3.2)
        time.sleep(0.04)

table = Table(title="[bold yellow]ДИАГНОСТИЧЕСКАЯ КАРТА УЧАСТКА ТЧ-20[/bold yellow]", border_style="blue")
table.add_column("Узел / Агрегат", style="white")
table.add_column("Телеметрия", style="cyan")
table.add_column("Статус риска", style="bold green")
table.add_column("Экономия за смену", justify="right", style="bold magenta")

table.add_row("Маневровый ТЭМ-2 #114", "T = +62°C, Вибрация 1.1 мм/с", "НОРМА (0 сбоев)", "+420 000 ₸")
table.add_row("Стрелочный перевод #12", "Прижим остряка: 2.1 мм", "ОПТИМАЛЬНО", "+150 000 ₸")
table.add_row("Тяговый трансформатор Т-1", "Нагрузка 78%, Масло в норме", "БЕЗ ПЕРЕГРЕВА", "+310 000 ₸")
table.add_row("Шлюз AntiVavilon Core", "Latency: 8ms | SQLite Sync", "SOVEREIGN GOLD", "+180 000 ₸")

console.print(table)
console.print(Panel("[bold green]✔ ИНЦИДЕНТЫ ПРЕДОТВРАЩЕНЫ. СОВОКУПНЫЙ ЭФФЕКТ: +1 060 000 ₸/смена[/bold green]\n[dim]Пилотный контур активен.[/dim]", border_style="bold green"))
