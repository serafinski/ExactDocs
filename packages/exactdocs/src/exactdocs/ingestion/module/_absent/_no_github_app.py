"""No GitHub App: private repositories are read with a token or a deploy key."""

from typing import Never

from exactdocs.ingestion.errors import GitHubAppNotConfiguredError
from exactdocs.ingestion.models import GitHubAppAccess, RepositoryUrl


class NoGitHubApp:
    """The default ``github_app`` of ``build``: the credential kind ``github_app`` is refused."""

    async def connect(self, repository: RepositoryUrl) -> Never:
        """Refuse: there is no app.

        Args:
            repository: The repository.

        Raises:
            GitHubAppNotConfiguredError: Always.
        """
        del repository
        raise GitHubAppNotConfiguredError

    async def issue(self, repository: RepositoryUrl, access: GitHubAppAccess) -> Never:
        """Refuse: there is no app.

        Args:
            repository: The repository.
            access: What the library stores.

        Raises:
            GitHubAppNotConfiguredError: Always.
        """
        del repository, access
        raise GitHubAppNotConfiguredError

    def forget(self, access: GitHubAppAccess) -> None:
        """Forget nothing: no token is kept.

        Args:
            access: What the library stores.
        """
        del access
