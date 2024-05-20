from email_automation_app.template import body_and_email, pick_and_replace

def test_correct_rendering():
	email_settings = {
		'delay': 1,
		'subject': 'Hakuna Matata',
		'template': 'Hello {Name},\n\nThis is a template email.\n\nBest regards,\n{Company}',
		'columnName': 'Email',
	}	
	data = [
		['Email', 'Name', 'Company'],
		['johan@gitlab.com', 'Johan', 'Gitlab'],
	]

	assert pick_and_replace(data, email_settings['template'], 1) == 'Hello Johan,\n\nThis is a template email.\n\nBest regards,\nGitlab'

def test_body_and_email():
	email_settings = {
		'delay': 1,
		'subject': 'Hakuna Matata',
		'template': 'Hello {Name},\n\nThis is a template email.\n\nBest regards,\n{Company}',
		'columnName': 'Email',
	}	
	data = [
		['Email', 'Name', 'Company'],
		['johan@gitlab.com', 'Johan', 'Gitlab'],
	]

	assert body_and_email(
		data,
		email_settings['template'],
		1,
		email_settings['columnName']
	) == (
		'Hello Johan,\n\nThis is a template email.\n\nBest regards,\nGitlab',
		'johan@gitlab.com'
	)
	
