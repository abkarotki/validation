import logging

logging.getLogger("cerberus").setLevel(logging.CRITICAL)
logging.getLogger("jsonschema").setLevel(logging.CRITICAL)
logging.getLogger("fastjsonschema").setLevel(logging.CRITICAL)
logging.getLogger("marshmallow").setLevel(logging.CRITICAL)
logging.getLogger("pydantic").setLevel(logging.CRITICAL)
logging.getLogger("validation").setLevel(logging.CRITICAL)
logging.getLogger("voluptuous").setLevel(logging.CRITICAL)
