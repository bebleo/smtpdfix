import asyncio
import base64
import errno
import logging
from collections.abc import Coroutine
from contextlib import ExitStack, suppress
from os import strerror
from pathlib import Path
from socket import create_connection
from ssl import (CERT_NONE, CERT_OPTIONAL, Purpose, SSLContext,
                 create_default_context)
from threading import Event
from typing import Any

from aiosmtpd.controller import Controller, get_localhost

from .authenticator import Authenticator
from .configuration import Config
from .handlers import MISSING, AuthMessage
from .smtp import _SMTP, TLSSetupException

log = logging.getLogger(__name__)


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
        self._sock = sock

        self.handler = AuthMessage(messages=self._messages)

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

    def _get_ssl_context(self) -> SSLContext:
        if self._ssl_context is not None:
            return self._ssl_context

        cert_file, key_file = self.config.ssl_cert_files

        def _resolve_file(file_: str | None) -> str:
            # NB: the paths are returned as strings becuase PYPY3 doesn't
            # support paths in sslcontext.load_cert_chain()
            if file_ and Path(file_).is_file():
                return str(Path(file_))
            raise FileNotFoundError(
                errno.ENOENT, strerror(errno.ENOENT), file_
            )

        cert_path = _resolve_file(cert_file)
        key_path = _resolve_file(key_file) if key_file else None

        context = create_default_context(Purpose.CLIENT_AUTH)
        context.check_hostname = False
        context.load_verify_locations(cert_path)
        context.load_cert_chain(cert_path, keyfile=key_path)
        return context

    @property
    def ssl_context(self) -> SSLContext | None:
        if self.config.use_ssl and not self.config.use_starttls:
            context = self._get_ssl_context()
            context.verify_mode = CERT_OPTIONAL
            return context
        return None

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
            ready_event.set()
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
        if self._sock is not None:
            return

        hostname = self.hostname or "localhost"
        with create_connection((hostname, self.port), 1.0) as conn:
            s: Any = conn
            if self.config.use_ssl and not self.config.use_starttls:
                client_context = create_default_context(Purpose.SERVER_AUTH)
                client_context.check_hostname = False
                client_context.verify_mode = CERT_NONE
                s = client_context.wrap_socket(s, server_hostname=hostname)
            _ = s.recv(1024)

    def start(self) -> None:
        if self._started:
            return

        if self.config.use_starttls or self.config.use_ssl:
            # Validate certs early so start() fails fast.
            self._get_ssl_context()

        ready_event = threading.Event()
        self.thread = threading.Thread(
            target=self._run, args=(ready_event,), daemon=True
        )
        self.thread.start()

        if not ready_event.wait(self.ready_timeout):
            raise TimeoutError("SMTP server startup timed out")

        if self._thread_exception is not None:
            raise self._thread_exception

        self._trigger_server()
        self._started = True

    def stop(self, no_assert: bool = False) -> None:
        if not self._started:
            if no_assert:
                return
            raise AssertionError("SMTP server is not running")

        if self.loop.is_closed():
            self._started = False
            return

        self.loop.call_soon_threadsafe(self.loop.stop)

        if self.thread is not None and self.thread.is_alive():
            self.thread.join(timeout=self.ready_timeout)

        self._close_loop()

        self._started = False

    def _close_loop(self) -> None:
        if self.loop.is_closed() or self.loop.is_running():
            return

        try:
            self.loop.run_until_complete(self.loop.shutdown_asyncgens())
        except Exception:
            pass

        try:
            self.loop.run_until_complete(self.loop.shutdown_default_executor())
        except Exception:
            pass

        self.loop.close()

    def reset(self, persist_messages: bool = True) -> None:
        was_running = self._started
        if was_running:
            self.stop()
        else:
            self._close_loop()

        self.config.OnChanged -= self.reset
        if not persist_messages:
            self._messages.clear()

        self.hostname = self.config.host
        self.port = int(self.config.port)

        self.loop = asyncio.new_event_loop()
        self.loop.set_exception_handler(self._handle_exception)

        self.config.OnChanged += self.reset

        if was_running:
            self.start()

    def _handle_exception(
        self, loop: asyncio.AbstractEventLoop, context: Any
    ) -> None:
        loop.default_exception_handler(context)
        for writer in list(self._clients):
            transport = writer.transport
            if transport is not None:
                transport.close()
        if self.server is not None:
            self.server.close()

    @property
    def messages(self) -> list[Any]:
        return self._messages.copy()
