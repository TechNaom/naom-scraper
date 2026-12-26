class ScrapeError(Exception):
    """Something went wrong while getting a page."""


class NotAllowed(ScrapeError):
    """The site's robots.txt does not allow this page."""


class Blocked(ScrapeError):
    """The site refused us or showed a human check. We stop here."""


class EngineMissing(ScrapeError):
    """The chosen tool is not installed or not set up."""
