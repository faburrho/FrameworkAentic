import logging
import signal
from threading import Event

logger = logging.getLogger(__name__)


def main() -> None:
    stop = Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    logger.info("Worker inicial en espera de integración con Temporal")
    stop.wait()
    logger.info("Worker detenido")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
