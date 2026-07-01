import asyncio
import logging
import socket
from collections.abc import Iterable
from ssl import SSLContext
from typing import Any

from aiosmtpd.smtp import (DATA_SIZE_DEFAULT, SMTP, AuthCallbackType,
                           AuthenticatorType, TLSSetupException, syntax)

log = logging.getLogger(__name__)


class TLSSetupException(Exception):
    """Raised when upgrading an SMTP connection to TLS fails."""


class _SMTP:
    """Small SMTP session helper focused on STARTTLS handling."""

    def __init__(
            self,
            handler: Any,
            *args: Any,
            data_size_limit: int = DATA_SIZE_DEFAULT,
            enable_SMTPUTF8: bool = False,
            decode_data: bool = False,
            hostname: str | None = None,
            ident: str | None = None,
            tls_context: SSLContext | None = None,
            require_starttls: bool = False,
            timeout: float = 300,
            auth_required: bool = False,
            auth_require_tls: bool = True,
            auth_exclude_mechanism: Iterable[str] | None = None,
            auth_callback: AuthCallbackType | None = None,
            command_call_limit: int | dict[str, int] | None = None,
            authenticator: AuthenticatorType | None = None,
            proxy_protocol_timeout: int | float | None = None,
            loop: asyncio.AbstractEventLoop | None = None
    ):
        if hostname:  # pragma: no cover
            _hostname = hostname
        else:
            _hostname = socket.gethostname()

        super().__init__(
            handler=handler,
            *args,
            data_size_limit=data_size_limit,
            enable_SMTPUTF8=enable_SMTPUTF8,
            decode_data=decode_data,
            hostname=_hostname,
            ident=ident,
            tls_context=tls_context,
            require_starttls=require_starttls,
            timeout=timeout,
            auth_required=auth_required,
            auth_require_tls=auth_require_tls,
            auth_exclude_mechanism=auth_exclude_mechanism,
            auth_callback=auth_callback,
            command_call_limit=command_call_limit,
            authenticator=authenticator,
            proxy_protocol_timeout=proxy_protocol_timeout,
            loop=loop,
        )

    @syntax('STARTTLS', when='tls_context')
    async def smtp_STARTTLS(self, arg: str) -> None:
        """Process the STARTTLS command when received.

        Overrides the smtp_STARTTLS from aiosmtpd because that
        implementation fails on python 3.11"""
        if arg:
            log.info("Unexpected argument received with STARTTLS command")
            await self.push("501 Syntax: STARTTLS")
            return cast(asyncio.Transport | None, self.transport)
        if not self.tls_context:
            log.info("STARTTLS received but TLS not configured")
            await self.push("454 TLS not available")
            return cast(asyncio.Transport | None, self.transport)

        await self.push("220 Ready to start TLS")
        if self.transport is None or self.protocol is None:
            raise TLSSetupException()

        try:
            new_transport = await self.loop.start_tls(
                transport=self.transport,
                protocol=self.protocol,
                sslcontext=self.tls_context,
                server_side=True,
                ssl_handshake_timeout=5.0,
            )
            if new_transport is None:
                raise TLSSetupException()
            self.transport = new_transport

            # Streams currently expose transport via private attributes.
            if (
                self._reader is not None
                and hasattr(self._reader, "_transport")
            ):
                self._reader._transport = new_transport
            if (
                self._writer is not None
                and hasattr(self._writer, "_transport")
            ):
                self._writer._transport = new_transport
            return new_transport
        except asyncio.CancelledError:
            raise
        except Exception as error:
            raise TLSSetupException() from error
