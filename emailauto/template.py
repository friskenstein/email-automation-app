
def body_and_email(data: list[list[str]]|None, template: str, row_idx, email_column_name):
	# TODO: temporary - remove

	if not data or len(data) < 2:
		return template

	column_names = data[0]
	row_data = data[row_idx]

	tmpl = replace(column_names, row_data, template)

	try:
		email_col_idx = column_names.index(email_column_name)
		email = row_data[email_col_idx]
	except ValueError:
		email = ''
	
	return tmpl, email

def pick_and_replace(data: list[list[str]]|None, template: str, row_idx):
	"""Replace placeholders in template with data from CSV.
	"""
	if not data or len(data) < 2:
		return template

	column_names = data[0]
	row_data = data[row_idx]

	return replace(column_names, row_data, template)

def replace(column_names, row_data, template):
	"""Replace placeholders in template with data from CSV.
	"""
	for col_name, value in zip(column_names, row_data):
		template = template.replace(f'{{{col_name}}}', value)
	
	return template
