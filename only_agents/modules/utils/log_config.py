import logging
import logging.config
import os
import yaml
import uuid
from pythonjsonlogger import jsonlogger

# Generate unique session and user IDs
SESSION_ID = str(uuid.uuid4())
USER_ID = os.getenv("USER_ID", str(uuid.uuid4()))  # Can override in .env

def setup_logging():
    # Use absolute path to the logging.yml
    config_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "configs", "logging.yml")
    config_path = os.path.abspath(config_path)

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    logging.config.dictConfig(config)

def get_logger(name=None):
    logger = logging.getLogger(name or "app")
    # Attach contextual data to logger
    return logging.LoggerAdapter(logger, {"session_id": SESSION_ID, "user_id": USER_ID})
