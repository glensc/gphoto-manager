from googleapiclient.discovery import build


class GoogleServices:
    def __init__(self, auth):
        self.auth = auth

    @property
    def photos_library(self):
        return build(
            "photoslibrary",
            "v1",
            credentials=self.auth.credentials,
            discoveryServiceUrl="https://photoslibrary.googleapis.com/$discovery/rest?version=v1",
        )
