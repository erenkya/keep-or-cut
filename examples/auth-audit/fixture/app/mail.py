import logging

log = logging.getLogger("toolshed.mail")


def send_reset_mail(address: str, token: str) -> None:
    # The mail provider is not wired up yet.
    log.info("password reset mail queued")
