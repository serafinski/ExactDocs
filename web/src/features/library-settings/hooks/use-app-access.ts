import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { installationPageQueryOptions } from "@/shared/lib/github-app/queries";
import { accessQueryOptions } from "../api/settings";

/**
 * Whether the library is read with a GitHub App, and whether none can read it now (`gone`). Asked
 * now: the app may be gone although the last sync went well.
 */
export function useAppAccess(owner: string, repo: string) {
  const access = useQuery(accessQueryOptions(owner, repo));
  const byApp = access.data?.credential === "github_app";
  const page = useQuery({ ...installationPageQueryOptions(`/${owner}/${repo}`), enabled: byApp });
  return { access, byApp, gone: byApp && page.data?.url === null };
}

/** What the syncs on this page said of the app: newer than any job. */
export function useSyncOutcome() {
  const [outcome, setOutcome] = useState<{ refused?: boolean; read: number }>({ read: 0 });
  return {
    /** The last one was refused because of the app; undefined before the first. */
    refused: outcome.refused,
    /** How many have read the repository. */
    read: outcome.read,
    onSynced: (refused: boolean) =>
      setOutcome(({ read }) => ({ refused, read: refused ? read : read + 1 })),
  };
}
