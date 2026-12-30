import asyncio
import logging
import ssl
from email.message import EmailMessage
from smtplib import SMTP, SMTP_SSL, SMTPSenderRefused, SMTPServerDisconnected
from socket import socket
from typing import Any

import pytest
from pytest import FixtureRequest, TempPathFactory

from smtpdfix.certs import _generate_certs
from smtpdfix.configuration import Config
from smtpdfix.controller import AuthController
from smtpdfix.fixture import _Authenticator

log = logging.getLogger(__name__)


@pytest.mark.parametrize("error", [OSError("bind failed"),
                                   TimeoutError("bind timed out")])
def test_bind_error(monkeypatch: pytest.MonkeyPatch, error: OSError) -> None:
    controller = AuthController(hostname="127.0.0.1", ready_timeout=0.2)

    async def fail(*args: Any, **kwargs: Any) -> None:
        raise error

    monkeypatch.setattr(controller.loop, "create_server", fail)
    with pytest.raises(type(error)) as exc:
        controller.start()
    assert exc.value is error
    assert controller.loop.is_closed()
    assert controller._thread is None


def test_double_start_keeps_server_running(smtpd: AuthController) -> None:
    with pytest.raises(AssertionError, match="already running"):
        smtpd.start()
    with SMTP(smtpd.hostname, smtpd.port) as client:
        assert client.noop()[0] == 250


@pytest.mark.parametrize("phase", ["binding", "serving", "responding"])
def test_ready_timeout_releases_port(monkeypatch: pytest.MonkeyPatch,
                                     phase: str) -> None:
    controller = AuthController(hostname="127.0.0.1", ready_timeout=0.2)

    async def stall(*args: Any, **kwargs: Any) -> None:
        await asyncio.Event().wait()

    if phase == "binding":
        monkeypatch.setattr(controller.loop, "create_server", stall)
    elif phase == "serving":
        monkeypatch.setattr(asyncio.Server, "start_serving", stall)
    else:
        # Leave the real listener open without triggering the SMTP factory.
        monkeypatch.setattr(controller, "_trigger_server", lambda: None)

    message = "not responding" if phase == "responding" else "failed to start"
    with pytest.raises(TimeoutError, match=message):
        controller.start()

    with socket() as probe:
        probe.bind((controller.hostname, controller.port))
        probe.listen()
    assert controller.loop.is_closed()
    assert controller._thread is None


def test_missing_auth_handler(smtpd: AuthController) -> None:
    smtpd.config.auth_require_tls = False
    with SMTP(smtpd.hostname, smtpd.port) as client:
        client.helo()
        code, resp = client.docmd("AUTH", "PSEUDOMECH")
        assert code != 235  # This should be 504


def test_use_starttls(smtpd: AuthController,
                      msg: EmailMessage) -> None:
    smtpd.config.use_starttls = True
    with SMTP(smtpd.hostname, smtpd.port) as client:
        with pytest.raises(SMTPSenderRefused) as error:
            code, resp = client.send_message(msg)

    assert error.type == SMTPSenderRefused


def test_custom_ssl_context(request: FixtureRequest,
                            tmp_path_factory: TempPathFactory,
                            msg: EmailMessage) -> None:
    path = tmp_path_factory.mktemp("certs")
    _generate_certs(path, separate_key=True)

    cert_path = path.joinpath("cert.pem").resolve()
    key_path = path.joinpath("key.pem").resolve()

    _context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    _context.load_cert_chain(str(cert_path), str(key_path))

    server = AuthController(ssl_context=_context)
    request.addfinalizer(server.stop)
    server.config.use_starttls = True
    server.start()

    with SMTP(server.hostname, server.port) as client:
        client.starttls()
        client.send_message(msg)

    assert len(server.messages) == 1


def test_missing_certs(request: FixtureRequest, msg: EmailMessage) -> None:
    _config = Config()
    _config.use_starttls = True
    _config.ssl_cert_files = None
    _authenticator = _Authenticator(config=_config)
    server = AuthController(hostname=_config.host,
                            port=_config.port,
                            config=_config,
                            authenticator=_authenticator)
    request.addfinalizer(server.stop)
    with pytest.raises(FileNotFoundError):
        server.start()


def test_custom_cert_and_key(request: FixtureRequest,
                             tmp_path_factory: TempPathFactory,
                             msg: EmailMessage) -> None:
    path = tmp_path_factory.mktemp("certs")
    _generate_certs(path, separate_key=True)
    _config = Config()
    _config.use_ssl = True
    _config.ssl_cert_files = (path.joinpath("cert.pem"),
                              path.joinpath("key.pem"))

    server = AuthController(config=_config)
    request.addfinalizer(server.stop)
    server.start()

    with SMTP_SSL(server.hostname, server.port) as client:
        client.send_message(msg)

    assert len(server.messages) == 1


def test_trigger_server_closes_ssl_socket(
        smtpd: AuthController,
        monkeypatch: pytest.MonkeyPatch) -> None:
    wrapped: list[ssl.SSLSocket] = []
    wrap_socket = ssl.SSLContext.wrap_socket

    def spy(self: ssl.SSLContext, *args: Any,
            **kwargs: Any) -> ssl.SSLSocket:
        sock = wrap_socket(self, *args, **kwargs)
        wrapped.append(sock)
        return sock

    monkeypatch.setattr(ssl.SSLContext, "wrap_socket", spy)
    smtpd.config.use_ssl = True

    assert len(wrapped) == 1
    assert wrapped[0].fileno() == -1


def test_TLS_not_supported(request: FixtureRequest,
                           tmp_path_factory: TempPathFactory,
                           msg: EmailMessage) -> None:
    path = tmp_path_factory.mktemp("certs")
    _generate_certs(path)
    ssl_cert_files = str(path.joinpath("cert.pem"))
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_verify_locations(ssl_cert_files)
    context.load_cert_chain(ssl_cert_files)

    config = Config()
    config.enforce_auth = True
    config.use_ssl = True
    server = AuthController(config=config,
                            authenticator=_Authenticator(config),
                            ssl_context=context)
    request.addfinalizer(server.stop)
    server.start()

    with pytest.raises(SMTPServerDisconnected):
        with SMTP(server.hostname, server.port) as client:
            # this should return a 523 Encryption required error
            # but instead returns an SMTPServerDisconnected Error
            client.send_message(msg)
            assert len(server.messages) == 1


def test_exception_handler(request: FixtureRequest, msg: EmailMessage) -> None:
    def raise_error() -> None:
        raise Exception("Deliberately raised error.")

    server = AuthController()
    request.addfinalizer(server.stop)
    server.start()

    with pytest.raises(Exception):
        with SMTP(server.hostname, server.port) as client:
            client.ehlo()
            server.loop.call_soon_threadsafe(raise_error)
            client.send_message(msg)

        assert len(server.messages) == 1
