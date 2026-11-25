"""Independent auto-close snapshot. No account or stake writes."""
from datetime import timedelta
from pathlib import Path
import json
from commission_stats_164 import stamp_time, now_local, IDLE
from daily_close_log_102 import view_snapshot
from upgrade_core import atomic_json

class AutoClose164:
    def __init__(self, directory, log):
        self.path=Path(directory)/"auto-close-164.json"
        self.log=log
        self.pending=None
        self.error=None
        if self.path.exists():
            try:
                data=json.loads(self.path.read_text(encoding="utf-8"))
                self.pending=data.get("pending")
                if self.pending and not stamp_time(self.pending["played_at"]):
                    raise ValueError("自动收盘时间无效")
            except (OSError,ValueError,KeyError,TypeError) as exc:
                self.error=str(exc)
    def _save(self, pending):
        atomic_json(self.path,{"pending":pending})
        self.pending=pending
    def observe(self, view, now=None):
        if self.error:
            raise ValueError(self.error)
        now=now or now_local()
        stats=view.get("commission") or {}
        played=stamp_time(stats.get("last_at"))
        request=stats.get("last_request")
        if not played or not request:
            return False
        changed=False
        old=self.pending
        if old and old["request"]!=request:
            old_at=stamp_time(old["played_at"])
            if played<old_at:
                self._save(None)
            elif played-old_at>=IDLE:
                if not old.get("closed"):
                    self.log.close_automatic(old["snapshot"],old["request"],old_at+IDLE)
                    changed=True
                self._save(None)
        if self.pending is None or self.pending["request"]!=request:
            # Capture the last settled snapshot, not a later idle balance.
            self._save(dict(request=request,played_at=played.isoformat(),
                            snapshot=view_snapshot(view,clock=played),closed=False))
        if not self.pending.get("closed") and now-played>=IDLE:
            self.log.close_automatic(self.pending["snapshot"],request,played+IDLE)
            self._save(dict(self.pending,closed=True))
            changed=True
        return changed
