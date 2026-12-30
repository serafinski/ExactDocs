"""List the instance's GitHub Apps."""

from collections import Counter
from dataclasses import dataclass

from exactdocs.ingestion.dtos import GitHubAppOut, GitHubAppsOut
from exactdocs.ingestion.kinds import GitHubAppOrigin
from exactdocs.ingestion.ports.driven import CredentialVault, GitHubApp


@dataclass(frozen=True, slots=True, kw_only=True)
class ListGitHubAppsUseCase:
    """Implements ``ports.driving.ListGitHubApps``."""

    github_app: GitHubApp
    """The instance's GitHub Apps."""
    vault: CredentialVault
    """Knows which libraries are read with them."""

    async def __call__(self) -> GitHubAppsOut:
        """Read what is configured or stored; GitHub is not asked, so a form need not wait.

        A library whose app is not known any more, or was not stored with it, may be read with any
        app of the account in its ID: it counts for each of them, and for an app whose account is
        not known, so that removing one does not hide that a library may stop.

        Returns:
            The apps, without their keys.
        """
        read_by_apps = await self.vault.read_by_apps()
        counts = Counter(read.access.client_id for read in read_by_apps)
        apps = await self.github_app.describe()
        known = {app.client_id for app in apps}
        orphans = [
            read.library.split("/")[1]
            for read in read_by_apps
            if read.access.client_id not in known
        ]
        return GitHubAppsOut(
            apps=[
                GitHubAppOut(
                    client_id=app.client_id,
                    origin=GitHubAppOrigin.CONFIGURATION
                    if app.configured
                    else GitHubAppOrigin.WEB_UI,
                    base_url=app.base_url or None,
                    name=app.name,
                    page=app.page,
                    owner=app.owner,
                    organization=app.organization,
                    unreadable=not app.readable,
                    libraries=counts[app.client_id]
                    + sum(app.owner is None or app.belongs_to(owner) for owner in orphans),
                )
                for app in apps
            ]
        )
