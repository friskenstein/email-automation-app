import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
from typing import TypedDict


class SmtpSettings(TypedDict):
	host: str
	port: int
	username: str
	password: str
	fromName: str
	fromAddress: str

class EmailProps(TypedDict):
	toName: str | None
	toAddress: str
	subject: str
	body: str

def send_email(smtp_settings: SmtpSettings, email_props: EmailProps):
	msg = MIMEMultipart()
	msg['From'] = formataddr((smtp_settings['fromName'], smtp_settings['fromAddress']))
	msg['To'] = formataddr((email_props['toName'], email_props['toAddress']))
	msg['Subject'] = email_props['subject']
	msg.attach(MIMEText(email_props['body'], 'plain'))

	with smtplib.SMTP_SSL(smtp_settings['host'], smtp_settings['port']) as server:
		# server.starttls()
		server.login(smtp_settings['username'], smtp_settings['password'])
		server.send_message(msg)

def mock_send_email(smtp_settings: SmtpSettings, email_props: EmailProps):
	print(email_props)

# TODO: add test
