"""Why a question could not be saved."""


class ChatBusy(Exception):
    """The chat already has an answer in progress."""


class IdConflict(Exception):
    """The turn ID was already used for a different question."""
