"""What GitHub says of each app and a repository, put together into one answer."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Self

from exactdocs.ingestion.adapters.driven.github_app._reader import GitHubAppReader
from exactdocs.ingestion.errors import (
    GitHubAppGoneError,
    GitHubAppRefusedError,
)
from exactdocs.ingestion.models import GitHubAppMatch, GitHubAppProfile, RepositoryUrl


@dataclass(frozen=True, slots=True, kw_only=True)
class Placed:
    """One app, and where it stands with a repository."""

    client_id: str
    """The app."""
    app: GitHubAppProfile | None = None
    """What GitHub says of it; None: it does not work any more."""
    installed: bool = False
    """Whether it is installed on the repository."""
    deleted: bool = False
    """It was deleted on GitHub; False without ``app``: GitHub refuses its key."""

    @classmethod
    async def ask(cls, reader: GitHubAppReader, repository: RepositoryUrl) -> Self:
        """Ask GitHub about an app and a repository on its host.

        Args:
            reader: The app.
            repository: The repository.

        Returns:
            Where the app stands with it.
        """
        client_id = reader.api.client_id
        try:
            app = await reader.ask()
            installed = await reader.is_installed(repository)
        except (GitHubAppGoneError, GitHubAppRefusedError) as lost:
            return cls(client_id=client_id, deleted=isinstance(lost, GitHubAppGoneError))
        return cls(client_id=client_id, app=app, installed=installed)

    @staticmethod
    def match(
        owner: str, found: Sequence[Placed], known: Mapping[str, GitHubAppProfile]
    ) -> GitHubAppMatch:
        """Choose the app to read a repository with.

        Args:
            owner: The repository's owner.
            found: Where each app stands with the repository.
            known: What the instance knows of its apps, by client ID.

        Returns:
            The app installed on it; else the owner's, to install or, when it is lost, to
            replace.
        """
        for place in found:
            if place.app is not None and place.installed:
                return GitHubAppMatch(app=place.app, installed=True)
        for place in found:
            if place.app is not None and place.app.belongs_to(owner):
                return GitHubAppMatch(app=place.app)
        for place in found:
            app = known.get(place.client_id)
            if (
                place.app is None
                and app is not None
                and (app.owner is None or app.belongs_to(owner))
            ):
                return GitHubAppMatch(lost=app, deleted=place.deleted)
        return GitHubAppMatch()
