import asyncio
from collections.abc import Coroutine
from contextlib import ExitStack, suppress
from errno import ENOENT
from logging import getLogger
from os import strerror
from pathlib import Path
from socket import create_connection
from ssl import (CERT_NONE, CERT_OPTIONAL, Purpose, SSLContext, TLSVersion,
                 create_default_context)
from threading import Event
from typing import Any, cast

from aiosmtpd.controller import Controller, get_localhost
from aiosmtpd.smtp import SMTP

from .authenticator import Authenticator
from .configuration import Config
from .handlers import AuthMessage
from .smtp import _SMTP

AsyncServer = asyncio.base_events.Server
ServerCoroutine = Coroutine[Any, Any, asyncio.base_events.Server]

log = getLogger(__name__)


class _ClosingProtocol(asyncio.Protocol):
    def connection_made(self, transport: asyncio.BaseTransport) -> None:
        transport.close()


class AuthController(Controller):
    def __init__(self,
                 loop: asyncio.AbstractEventLoop | None = None,
                 hostname: str | None = None,
                 port: int | None = None,
                 ready_timeout: float | None = None,
                 ssl_context: SSLContext | None = None,
                 config: Config | None = None,
                 authenticator: Authenticator | None = None,
                 **kwargs: Any) -> None:
        self.config = config or Config()
        self._messages = kwargs.get("messages") or []
        self._ssl_context = ssl_context
        self._authenticator = authenticator

        _handler = AuthMessage(messages=self._messages)
        _hostname = hostname or self.config.host
        _port = int(port or self.config.port)
        _ready_timeout = float(ready_timeout or self.config.ready_timeout)
        _loop = loop or asyncio.new_event_loop()
        _loop.set_exception_handler(self._handle_exception)

        def context_or_none() -> SSLContext | None:
            # Determines whether to return a sslContext or None to avoid a
            # situation where both could be used. Prefers STARTTLS to TLS.
            if (self.config.use_ssl and not self.config.use_starttls):
                context = ssl_context or self._get_ssl_context()
                context.verify_mode = CERT_OPTIONAL
                return context

            return None

        super().__init__(handler=_handler,
                         hostname=_hostname,
                         port=_port,
                         loop=_loop,
                         ready_timeout=_ready_timeout,
                         ssl_context=context_or_none(),
                         authenticator=self._authenticator,
                         **kwargs)

        # The event handler for changes to the config goes here to prevent it
        # firing when the obkect is initialized.
        self.config.host = _hostname
        if port is not None:
            self.config.port = port
        self.config.OnChanged += self.reset
        log.info(f"SMTPDFix running on {self.hostname}:{self.port}")

    def factory(self) -> _SMTP:
        use_starttls = self.config.use_starttls
        context = self._get_ssl_context() if use_starttls else None

        return _SMTP(handler=self.handler,
                     require_starttls=self.config.use_starttls,
                     auth_required=self.config.enforce_auth,
                     auth_require_tls=self.config.auth_require_tls,
                     tls_context=context,
                     authenticator=self._authenticator)

    def _factory_invoker(self) -> asyncio.BaseProtocol:
        protocol = super()._factory_invoker()
        if isinstance(protocol, SMTP):
            return cast(asyncio.BaseProtocol, protocol)
        # factory() failed and aiosmtpd substituted a placeholder that never
        # closes its connection. That leaks the transport and, from Python
        # 3.12, blocks Server.wait_closed() when stopping.
        return _ClosingProtocol()

    def _get_ssl_context(self) -> SSLContext:
        if self._ssl_context is not None:
            return self._ssl_context

        cert_file, key_file = self.config.ssl_cert_files

        def _resolve_file(file_: str | None) -> str:
            # NB: the paths are returned as strings becuase PYPY3 doesn't
            # support paths in sslcontext.load_cert_chain()
            if file_ and Path(file_).is_file():
                return str(Path(file_))

            raise FileNotFoundError(ENOENT,
                                    strerror(ENOENT),
                                    file_)

        cert_path = _resolve_file(cert_file)
        key_path = _resolve_file(key_file) if key_file else None

        context = create_default_context(Purpose.CLIENT_AUTH)
        context.check_hostname = False
        context.load_verify_locations(cert_path)
        context.load_cert_chain(cert_path, keyfile=key_path)
        return context

    def _handle_exception(self, loop: Any, context: Any) -> None:
        loop.default_exception_handler(context)

        status = "421 Service not available. Closing connection."
        asyncio.ensure_future(self.smtpd.push(status))
        self.smtpd.transport.close()
        self.server.close()

    def start(self) -> None:
        try:
            super().start()
        except Exception as error:
            # A failed SMTPDFix.__enter__ never gets a matching __exit__.
            # A bind error comes from the worker before the SMTP factory
            # runs. The readiness timeouts come from the calling thread.
            if error is self._thread_exception:
                failed_to_start = not self._factory_invoked.is_set()
            else:
                failed_to_start = isinstance(error, TimeoutError)
            if failed_to_start:
                self.stop()
            raise

    def _run(self, ready_event: Event) -> None:
        asyncio.set_event_loop(self.loop)
        startup = self.loop.create_task(self._start_server(ready_event))
        self.loop.run_forever()

        # stop() cancels tasks and stops the loop in the same callback.
        # Give a pending bind a chance to finish cancelling before closing.
        if not startup.done():
            with suppress(asyncio.CancelledError):
                self.loop.run_until_complete(startup)
        if self.server is not None:
            self.server.close()
            self.loop.run_until_complete(self.server.wait_closed())
        self.loop.close()

    async def _start_server(self, ready_event: Event) -> None:
        try:
            coro_kwargs = {}
            if self.ssl_context:
                coro_kwargs["ssl_handshake_timeout"] = 5.0

            # Keep the listener accessible to cleanup even if startup is
            # cancelled between binding the socket and serving clients.
            srv_coro: ServerCoroutine = self.loop.create_server(
                self._factory_invoker,
                host=self.hostname,
                port=self.port,
                ssl=self.ssl_context,
                start_serving=False,
                **coro_kwargs
            )
            self.server_coro = srv_coro
            srv: AsyncServer = await srv_coro
            self.server = srv
            await srv.start_serving()
        except Exception as error:
            self._thread_exception = error
            return
        ready_event.set()

    def reset(self, persist_messages: bool = True) -> None:
        _running = False
        try:
            self.stop()
            _running = True
        except AssertionError:
            pass

        # Remove the handler to avoid recursion
        self.config.OnChanged -= self.reset

        # Ignoring this for the purposes of type checking on the grounds that
        # this works and can't be replaced for now.
        self.__init__(  # type: ignore
            loop=None if self.loop.is_closed() else self.loop,
            hostname=self.config.host,
            port=self.config.port,
            ssl_context=self._ssl_context,
            config=self.config,
            authenticator=self._authenticator,
            messages=self._messages if persist_messages else None
        )

        if _running:
            self.start()

    def _trigger_server(self) -> None:
        hostname = self.hostname or get_localhost()
        with ExitStack() as stk:
            conn = create_connection((hostname, self.port), 1.0)
            s = stk.enter_context(conn)

            if self.config.use_ssl and not self.config.use_starttls:
                client_context = create_default_context(Purpose.SERVER_AUTH)
                client_context.minimum_version = TLSVersion.TLSv1_2
                client_context.check_hostname = False
                client_context.verify_mode = CERT_NONE
                s = stk.enter_context(
                    client_context.wrap_socket(s, server_hostname=hostname))

            _ = s.recv(1024)

    @property
    def messages(self) -> list[Any]:
        return self._messages.copy()
