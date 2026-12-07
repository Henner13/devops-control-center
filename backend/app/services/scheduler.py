import asyncio
import logging

from app.db.database import SessionLocal
from app.services.server_service import refresh_all_servers_status

CHECK_INTERVAL_SECONDS = 30


def run_check():
    with SessionLocal() as db:
        refresh_all_servers_status(db)

logger = logging.getLogger(__name__)

async def monitor_loop():
    while True:
        try:
            await asyncio.to_thread(run_check)
        except Exception:
            logger.exception("Fallo en la comprobación periódica")
        await asyncio.sleep(CHECK_INTERVAL_SECONDS)
