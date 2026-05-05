from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeRemainingColumn
from rich.console import Console
from typing import Optional

console = Console()

class ProgressBar:
    @staticmethod
    def create_task(description: str, total: int = 100):
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeRemainingColumn(),
            console=console
        )
    
    @staticmethod
    def run_with_progress(task_name: str, steps: list):
        progress = ProgressBar.create_task(task_name, total=len(steps))
        with progress:
            task = progress.add_task(task_name, total=len(steps))
            for step in steps:
                progress.update(task, advance=1, description=step)
                yield step
