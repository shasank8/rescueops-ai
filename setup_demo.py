"""Bootstrap the competition sandbox on a persistent disk. No user secrets required."""

from pathlib import Path
import os
import requests
from cryptography.fernet import Fernet
from tms import BASE


def configure():
    root = Path(os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "data"))
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.environ.setdefault("DB_PATH", str(root / "rescue.db"))
    os.environ.setdefault("OPS_PIN", "")
    os.environ.setdefault("ENABLE_EVAL", "1")
    for name in ("DATA_KEY", "TMS_KEY"):
        if os.environ.get(name):
            continue
        file = root / name
        if not file.exists():
            if name == "DATA_KEY":
                value = Fernet.generate_key().decode()
            else:
                r = requests.post(
                    BASE + "/sandbox/tenants",
                    json={"name": "RescueOps sandbox"},
                    timeout=20,
                )
                r.raise_for_status()
                value = r.json()["api_key"]
            with file.open("x") as out:
                out.write(value)
            file.chmod(0o600)
        os.environ[name] = file.read_text().strip()
