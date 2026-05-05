import subprocess
import shlex
from pathlib import Path
from typing import List, Optional, Union
from core.logger import log

class Executor:
    @staticmethod
    def run(
        cmd: Union[str, List[str]],
        cwd: Optional[Path] = None,
        capture: bool = True,
        check: bool = True,
        sudo: bool = False
    ) -> subprocess.CompletedProcess:
        if isinstance(cmd, str):
            cmd = shlex.split(cmd)
        if sudo:
            cmd = ["sudo"] + cmd
        log.debug(f"Running: {' '.join(cmd)}")
        try:
            result = subprocess.run(
                cmd,
                cwd=cwd,
                capture_output=capture,
                text=True,
                check=check
            )
            if capture and result.stdout:
                log.debug(f"Output: {result.stdout[:200]}")
            return result
        except subprocess.CalledProcessError as e:
            log.error(f"Command failed: {e.stderr or e.stdout}")
            raise
