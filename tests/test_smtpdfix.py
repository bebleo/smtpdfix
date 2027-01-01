from email.message import EmailMessage
from importlib.metadata import version
from pathlib import Path
from smtplib import SMTP
from typing import Any

import portpicker
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from pytest import MonkeyPatch, TempPathFactory

import smtpdfix
from smtpdfix import SMTPDFix


def test_package_version() -> None:
    assert smtpdfix.__version__ == version("smtpdfix")


def test_smtpdfix(msg: EmailMessage) -> None:
    with SMTPDFix() as server, SMTP(server.hostname, server.port) as client:
        client.send_message(msg)
        assert len(server.messages) == 1


def test_configured_port_env_var(monkeypatch: MonkeyPatch,
                                 msg: EmailMessage) -> None:
    # As reported in #404 the SMTPD_PORT environment variable was ignored
    # and a random free port was bound instead of the configured one
    port = portpicker.pick_unused_port()
    monkeypatch.setenv("SMTPD_PORT", str(port))

    with SMTPDFix() as server:
        assert server.port == port
        assert server.config.port == port
        with SMTP(server.hostname, server.port) as client:
            client.send_message(msg)
            assert len(server.messages) == 1


def test_port_argument_takes_priority(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("SMTPD_PORT", str(portpicker.pick_unused_port()))
    port = portpicker.pick_unused_port()

    with SMTPDFix(port=port) as server:
        assert server.port == port
        assert server.config.port == port


def test_misconfigured_socket(monkeypatch: MonkeyPatch,
                              tmp_path_factory: TempPathFactory) -> None:
    # As reported in #195 a misconfigured system will raise an error if
    # the hostname won't resolve to an IP address
    def raise_GAIError(*args: Any) -> None:
        from socket import gaierror
        raise gaierror("[Errno 8] nodename nor servname "
                       "provided, or not known")
    monkeypatch.setattr("socket.gethostbyname", raise_GAIError)

    from smtpdfix.certs import _generate_certs
    path = tmp_path_factory.mktemp("certs")
    _generate_certs(path)

    assert Path.joinpath(path, "cert.pem").is_file()


def test_configured_socket(monkeypatch: MonkeyPatch,
                           tmp_path_factory: TempPathFactory) -> None:
    # Ensure that a properly configured socket still works
    import socket
    monkeypatch.setattr(socket, "gethostname", lambda: "127.0.0.1")

    from smtpdfix.certs import _generate_certs
    path = tmp_path_factory.mktemp("certs")
    _generate_certs(path)

    assert Path.joinpath(path, "cert.pem").is_file()


def test_generate_certs_combined_output(tmp_path: Path) -> None:
    from smtpdfix.certs import _generate_certs

    cert, key = _generate_certs(tmp_path)

    assert cert == tmp_path.joinpath("cert.pem")
    assert cert.is_file()
    assert key is None
    pem = cert.read_text()
    assert load_pem_private_key(cert.read_bytes(), password=None)
    assert "BEGIN CERTIFICATE" in pem


def test_generate_certs_separate_output(tmp_path: Path) -> None:
    from smtpdfix.certs import _generate_certs

    cert, key = _generate_certs(tmp_path, separate_key=True)

    assert cert == tmp_path.joinpath("cert.pem")
    assert key == tmp_path.joinpath("key.pem")
    assert cert.is_file()
    assert key is not None
    assert key.is_file()
    assert "BEGIN CERTIFICATE" in cert.read_text()
    assert load_pem_private_key(key.read_bytes(), password=None)
