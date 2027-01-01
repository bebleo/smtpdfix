import os
from collections.abc import Generator
from logging import getLogger
from typing import Any

from pytest import TempPathFactory, fixture

from .authenticator import Authenticator
from .certs import _generate_certs
from .configuration import Config
from .controller import AuthController

log = getLogger(__name__)


class _Authenticator(Authenticator):
    def __init__(self, config: Config) -> None:
        self.config = config

    def validate(self, username: str, password: str) -> bool:
        if (
            username == self.config.login_username
            and password == self.config.login_password
        ):
            log.debug("Validating username and password for succeeded")
            return True

        log.debug("Validating username and password failed")
        return False

    def verify(self, username: str) -> bool:
        return username == self.config.login_username

    def get_password(self, username: str | None) -> str:
        if username == self.config.login_username:
            return str(self.config.login_password)
        raise KeyError(username)


class SMTPDFix():
    def __init__(self,
                 hostname: str | None = None,
                 port: int | None = None,
                 config: Config | None = None) -> None:
        # The config is built first because an unset port argument falls back
        # to its port, which honours SMTPD_PORT and SMTPD_HOST from the
        # environment. Picking a fresh random port here instead would have
        # AuthController write it back over the configured one (#404).
        self.config = config or Config()
        self.hostname = hostname
        self.port = (
            int(port)
            if port is not None
            else self.config.port
        )

    def __enter__(self) -> AuthController:
        self.controller = AuthController(
            hostname=self.hostname,
            port=self.port,
            config=self.config,
            authenticator=_Authenticator(self.config)
        )
        self.controller.start()
        return self.controller

    def __exit__(self, type: Any, value: Any, traceback: Any) -> None:
        self.controller.stop()


@fixture
def smtpd(
    tmp_path_factory: TempPathFactory
) -> Generator[AuthController, None, None]:
    """A small SMTP server for use when testing applications that send email
    messages. To access the messages call `smtpd.messages` which returns a copy
    of the list of messages sent to the server.

    Example:
        def test_mail(smtpd):
            from smtplib import SMTP
            with SMTP(smtpd.hostname, smtpd.port) as client:
                code, resp = client.noop()
                assert code == 250
    """
    if os.getenv("SMTPD_SSL_CERTIFICATE_FILE") is None:
        path = tmp_path_factory.mktemp("certs")
        cert, _ = _generate_certs(path, separate_key=False)
        os.environ["SMTPD_SSL_CERTIFICATE_FILE"] = str(cert.resolve())

    with SMTPDFix() as fixture:
        yield fixture
