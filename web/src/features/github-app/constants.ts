/** Where most apps live; the forms start with it. */
export const GITHUB_DOT_COM = "https://github.com/";

/** This page's own address: GitHub sends the browser back to it. */
export const RETURN_PATH = "/github-app";

/** The login of a person or an organization, as the server checks it. */
export const ACCOUNT = /^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$/;

/** How many repositories of an app are listed before the rest is asked for. */
export const REPOSITORIES_SHOWN = 8;

/** The field of GitHub's form that holds what the app may do. */
export const MANIFEST_FIELD = "manifest";

/** The form of an existing app before anything is typed. */
export const EMPTY_APP = { clientId: "", key: "", address: GITHUB_DOT_COM };

/** That form's boxes in the order they are shown, each with the ID of its input. */
export const APP_INPUTS = [
  ["clientId", "app-client-id"],
  ["key", "app-key"],
  ["address", "app-address"],
] as const;
