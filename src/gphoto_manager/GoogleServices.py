from __future__ import annotations

from googleapiclient.discovery import build

from .AlbumService import AlbumService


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

    @property
    def album_service(self):
        return AlbumService(self.photos_library)
