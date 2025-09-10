import unittest
from unittest.mock import patch, MagicMock
from src.utils.gmail_utils import authenticate_gmail, fetch_recent_emails

class TestGmailUtils(unittest.TestCase):

    @patch('utils.gmail_utils.build')
    @patch('utils.gmail_utils.InstalledAppFlow')
    @patch('utils.gmail_utils.pickle')
    @patch('utils.gmail_utils.os.path.exists')
    def test_authenticate_gmail_creates_service(self, mock_exists, mock_pickle, mock_flow, mock_build):
        # Simulate no token.json existing
        mock_exists.return_value = False

        # Mock OAuth flow
        mock_flow.from_client_secrets_file.return_value.run_local_server.return_value = "fake_creds"

        # Mock build to return a fake service
        mock_build.return_value = "fake_service"

        service = authenticate_gmail("credentials.json", "token.json")
        self.assertEqual(service, "fake_service")
        mock_build.assert_called_once()

    @patch('utils.gmail_utils.build')
    def test_fetch_recent_emails(self, mock_build):
        # Create a fake service
        fake_service = MagicMock()
        fake_service.users.return_value.messages.return_value.list.return_value.execute.return_value = {
            "messages": [{"id": "1"}, {"id": "2"}]
        }

        # Mock messages().get().execute() for each ID
        fake_service.users.return_value.messages.return_value.get.return_value.execute.side_effect = [
            {"id": "1", "snippet": "Email 1"},
            {"id": "2", "snippet": "Email 2"}
        ]

        emails = fetch_recent_emails(fake_service, "subject:test")
        self.assertEqual(len(emails), 2)
        self.assertEqual(emails[0]["id"], "1")
        self.assertEqual(emails[1]["id"], "2")

if __name__ == '__main__':
    unittest.main()
