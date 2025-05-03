class GoogleAuth:
    def __init__(
        self, credentials_file="credentials.json", token_pickle="token.pickle"
    ):
        # The file token.pickle stores the user's access and refresh tokens
        self.token_pickle = token_pickle
        self.credentials_file = credentials_file
