import logging
import os

DATABASE_URL = os.environ["DATABASE_URL"]
APP_VERSION = "1.0.0"

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("servicedesk")
