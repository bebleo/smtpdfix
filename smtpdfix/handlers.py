from base64 import b64decode
from binascii import Error as Base64Error
from datetime import datetime
from email.message import Message as EmailMessage
from hmac import HMAC, compare_digest
from logging import getLogger
from secrets import token_hex

from aiosmtpd.handlers import Message
from aiosmtpd.smtp import MISSING, SMTP, AuthResult, auth_mechanism

log = getLogger(__name__)


class AuthMessage(Message):
    def __init__(self, messages: list[EmailMessage]) -> None:
        super().__init__()
        self._messages = messages

    @auth_mechanism("CRAM-MD5")
    async def auth_CRAM_MD5(self, server: SMTP, args: list[str]) -> AuthResult:
        log.debug("AUTH CRAM-MD5 received")

        # Generate challenge
        secret = token_hex(8)
        ts = datetime.now().timestamp()
        hostname = server.hostname
        challenge = f"<{secret}{ts}@{hostname}>"
        response = await server.challenge_auth(challenge)
        if response is MISSING:
            return AuthResult(success=False, handled=True)

        parts = response.split()
        if len(parts) != 2:
            return AuthResult(success=False, handled=False)

        user, received = parts
        try:
            username = user.decode("utf-8")
        except UnicodeDecodeError:
            return AuthResult(success=False, handled=False)

        if not server._authenticator.verify(username):
            log.debug("AUTH CRAM-MD5 failed")
            return AuthResult(success=False, handled=False)

        password = server._authenticator.get_password(username)

        # Verify
        mac = HMAC(password.encode(),
                   challenge.encode(),
                   "md5")
        expected = mac.hexdigest().encode()
        if compare_digest(expected, received):
            log.debug("AUTH CARM-MD5 succeeded")
            return AuthResult(success=True, handled=True, auth_data=user)
        log.debug("AUTH CRAM-MD5 failed")
        return AuthResult(success=False, handled=False)

    async def auth_LOGIN(self, server: SMTP, args: list[str]) -> AuthResult:
        log.info("AUTH LOGIN received")

        login = []
        for n in range(1, len(args)):
            try:
                arg = b64decode(args[n], validate=True).decode("utf-8")
            except (Base64Error, UnicodeDecodeError):
                return AuthResult(success=False, handled=False)
            login.extend(arg.split(maxsplit=1))

        while len(login) < 2:
            prompt = "Password" if len(login) >= 1 else ""
            response = await server.challenge_auth(prompt)
            if response is MISSING:
                return AuthResult(success=False, handled=True)
            try:
                response_text = response.decode("utf-8")
            except UnicodeDecodeError:
                return AuthResult(success=False, handled=False)
            login.extend(response_text.split(maxsplit=1 - len(login)))

        username = login[0]
        password = login[1]

        if server._authenticator.validate(username, password):
            log.info("AUTH LOGIN succeeded.")
            return AuthResult(success=True, handled=True, auth_data=username)
        log.info("AUTH LOGIN failed.")
        return AuthResult(success=False, handled=False)

    async def auth_PLAIN(self, server: SMTP, args: list[str]) -> AuthResult:
        log.debug("AUTH PLAIN received")

        response = b""
        if len(args) >= 2:
            try:
                response = b64decode(args[1], validate=True)
            except (Base64Error, ValueError):
                return AuthResult(success=False, handled=False)
        else:
            response = await server.challenge_auth("")
            if response is MISSING:
                return AuthResult(success=False, handled=True)

        if b"\x00" in response:
            fields = response.split(b"\x00")
            if len(fields) != 3 or not fields[1] or not fields[2]:
                return AuthResult(success=False, handled=False)
            if fields[0] and fields[0] != fields[1]:
                log.debug(
                    "AUTH PLAIN rejected unsupported authorization identity"
                )
                return AuthResult(success=False, handled=False)
            try:
                username = fields[1].decode("utf-8")
                password = fields[2].decode("utf-8")
            except UnicodeDecodeError:
                return AuthResult(success=False, handled=False)
        else:
            try:
                decoded_resp = response.decode("utf-8")
            except UnicodeDecodeError:
                return AuthResult(success=False, handled=False)
            split_resp = decoded_resp.split(maxsplit=1)
            if len(split_resp) != 2:
                return AuthResult(success=False, handled=False)
            username, password = split_resp

        if server._authenticator.validate(username, password):
            log.debug("AUTH PLAIN succeeded")
            return AuthResult(success=True, handled=True, auth_data=username)

        log.debug("AUTH PLAIN failed")
        return AuthResult(success=False, handled=False)

    def handle_message(self, message: EmailMessage) -> None:
        self._messages.append(message)
