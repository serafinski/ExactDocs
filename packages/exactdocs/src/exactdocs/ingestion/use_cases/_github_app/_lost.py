"""Find the libraries that no GitHub App reads any more."""

from dataclasses import dataclass

from exactdocs.ingestion.ports.driven import CredentialVault, GitHubApp


@dataclass(frozen=True, slots=True, kw_only=True)
class LostLibraries:
    """The libraries read with an app that is not connected any more, and no other can take over.

    Only what the instance has stored is looked at. An app deleted on GitHub, or uninstalled there,
    is found by the next sync, which fails.
    """

    github_app: GitHubApp
    """The instance's GitHub Apps."""
    vault: CredentialVault
    """Knows which libraries are read with them."""

    async def ids(self) -> frozenset[str]:
        """Name them.

        Returns:
            Their IDs, case-folded.
        """
        read_by_apps = await self.vault.read_by_apps()
        if not read_by_apps:
            return frozenset()
        apps = await self.github_app.describe()
        return frozenset(
            read.library.casefold()
            for read in read_by_apps
            if not any(read.may_be_read_with(app) for app in apps)
        )
