from __future__ import annotations


class AlbumService:
    def __init__(self, service):
        self.service = service

    def get_albums(self, page_size=50):
        page_token = None

        while True:
            results = (
                self.service.albums()
                .list(pageSize=page_size, pageToken=page_token)
                .execute()
            )

            if "albums" not in results:
                raise RuntimeError("Unexpected response without albums")

            yield from results["albums"]

            page_token = results.get("nextPageToken")
            if not page_token:
                break
