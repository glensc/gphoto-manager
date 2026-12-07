from __future__ import annotations

import os
import pickle
from functools import cached_property

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

# If modifying these scopes, delete the file token.pickle.
SCOPES = [
    "https://www.googleapis.com/auth/photoslibrary",
    "https://www.googleapis.com/auth/photoslibrary.sharing",
]


class GoogleAuth:
    def __init__(
        self, credentials_file="credentials.json", token_pickle="token.pickle"
    ):
        # The file token.pickle stores the user's access and refresh tokens
        self.token_pickle = token_pickle
        self.credentials_file = credentials_file

    @cached_property
    def credentials(self):
        creds = None
        if os.path.exists(self.token_pickle):
            with open(self.token_pickle, "rb") as f:
                creds = pickle.load(f)

        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save the credentials for the next run
            with open(self.token_pickle, "wb") as f:
                pickle.dump(creds, f)

        return creds
