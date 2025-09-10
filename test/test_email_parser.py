import unittest
from src.utils.email_parser import parse_email

class TestParseEmail(unittest.TestCase):

    def test_plain_text_email(self):
        subject = "Thank you for applying to ADUSA!"
        body = """
        <html><body>
        Dear Aimar,<br>
        Thank you for your application to ADUSA!<br>
        Recruiting Team ADUSA
        </body></html>
        """
        result = parse_email(subject, body)
        self.assertEqual(result['company'], "ADUSA")
        self.assertEqual(result['position'], "Unknown")
        self.assertIsNone(result['link'])

    def test_email_with_plain_link(self):
        subject = "Your recent job application for Software Development Engineer Development Program"
        body = """
        <html><body>
        Hello, Aimar,<br>
        We received your application for Software Development Engineer Development Program.<br>
        Click here: <a href="https://careers.ti.com/s/UvovO3QDgS">Manage Application</a><br>
        Sincerely, Texas Instruments
        </body></html>
        """
        result = parse_email(subject, body)
        self.assertEqual(result['company'], "Texas Instruments")
        self.assertEqual(result['position'], "Software Development Engineer Development Program")
        self.assertEqual(result['link'], "https://careers.ti.com/s/UvovO3QDgS")

    def test_email_with_button_link(self):
        subject = "Haimar, your application was sent to Pulchritude® Fashion Studio"
        body = """
        <html><body>
        Your application was sent to Pulchritude® Fashion Studio<br>
        Software Engineer Intern<br>
        <a href="https://pulchritudefashionstudio.com/application/12345">View Application</a>
        </body></html>
        """
        result = parse_email(subject, body)
        self.assertEqual(result['company'], "Pulchritude® Fashion Studio")
        self.assertEqual(result['position'], "Software Engineer Intern")
        self.assertEqual(result['link'], "https://pulchritudefashionstudio.com/application/12345")

    def test_email_with_multiple_links(self):
        subject = "Thank you for applying to Vercel!"
        body = """
        <html><body>
        Hi Haimar,<br>
        Thanks for applying to Vercel Engineering Spring Intern role.<br>
        <a href="https://example.com/unrelated">Unrelated Link</a><br>
        <a href="https://vercel.com/jobs/12345">Check Status</a>
        </body></html>
        """
        result = parse_email(subject, body)
        self.assertEqual(result['company'], "Vercel")
        self.assertEqual(result['position'], "Engineering Spring Intern")
        self.assertEqual(result['link'], "https://vercel.com/jobs/12345")

    def test_email_without_explicit_position(self):
        subject = "Thank You for Your Application!"
        body = """
        <html><body>
        Thank you for your interest in the Intern, Software Engineering role.<br>
        We appreciate your application to Rockwell Automation.<br>
        You can check the status here: <a href="https://rockwellautomation.wd1.myworkdayjobs.com/External_Rockwell_Automation">Link</a>
        </body></html>
        """
        result = parse_email(subject, body)
        self.assertEqual(result['company'], "Rockwell Automation")
        self.assertEqual(result['position'], "Unknown")
        self.assertEqual(result['link'], "https://rockwellautomation.wd1.myworkdayjobs.com/External_Rockwell_Automation")


if __name__ == '__main__':
    unittest.main()
