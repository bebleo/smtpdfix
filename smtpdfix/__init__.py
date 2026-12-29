from importlib.metadata import version

__all__ = (
    "AuthController",
    "Authenticator",
    "AuthMessage",
    "Config",
    "smtpd",
    "SMTPDFix",
)
__version__ = version("smtpdfix")

from .authenticator import Authenticator
from .configuration import Config
from .controller import AuthController
from .fixture import SMTPDFix, smtpd
from .handlers import AuthMessage
