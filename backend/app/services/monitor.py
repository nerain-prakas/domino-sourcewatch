import logging
import threading

from app.database import connect_database
from app.api.sources import check_link

logger = logging.getLogger(__name__)
CHECK_INTERVAL_SECONDS = 6 * 60 * 60


def check_tracked_sources(database_path):
    connection = connect_database(database_path)
    try:
        source_ids = [row['id'] for row in connection.execute("SELECT id FROM sources s WHERE s.source_url IS NOT NULL AND EXISTS (SELECT 1 FROM evidence e JOIN requirements r ON r.evidence_id=e.id WHERE e.source_id=s.id)")]
    finally:
        connection.close()
    for source_id in source_ids:
        connection = connect_database(database_path)
        try:
            check_link(source_id, connection)
        except Exception:
            logger.exception('Unable to check linked source %s', source_id)
        finally:
            connection.close()


def start_monitor(database_path):
    stop = threading.Event()
    def run():
        while not stop.wait(60):
            check_tracked_sources(database_path)
            if stop.wait(CHECK_INTERVAL_SECONDS - 60):
                break
    threading.Thread(target=run, daemon=True, name='source-monitor').start()
    return stop
