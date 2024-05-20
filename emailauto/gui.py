import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter import ttk
import csv
import json
from time import sleep
from mail import mock_send_email

from template import body_and_email


class Gui:

	def open_settings(self):
		settings_window = tk.Toplevel(self.root)
		settings_window.title("Settings")

		def create_label_entry(master, row, text, variable):
			label = tk.Label(master, text=text)
			label.grid(row=row, column=0, padx=5, pady=5, sticky="w")
			entry = tk.Entry(master, textvariable=variable, width=50)
			entry.grid(row=row, column=1, padx=5, pady=5, sticky="we")
			return entry

		smtp_settings = self.settings['smtp']
		email_settings = self.settings['email']

		smtp_host = tk.StringVar(value=smtp_settings['host'])
		smtp_port = tk.IntVar(value=smtp_settings['port'])
		smtp_username = tk.StringVar(value=smtp_settings['username'])
		smtp_password = tk.StringVar(value=smtp_settings['password'])
		smtp_fromName = tk.StringVar(value=smtp_settings['fromName'])
		smtp_fromAddress = tk.StringVar(value=smtp_settings['fromAddress'])
		email_delay = tk.IntVar(value=email_settings['delay'])

		create_label_entry(settings_window, 0, "SMTP Host:", smtp_host)
		create_label_entry(settings_window, 1, "SMTP Port:", smtp_port)
		create_label_entry(settings_window, 2, "SMTP Username:", smtp_username)
		create_label_entry(settings_window, 3, "SMTP Password:", smtp_password)
		create_label_entry(settings_window, 4, "From Name:", smtp_fromName)
		create_label_entry(settings_window, 5, "From Address:", smtp_fromAddress)
		create_label_entry(settings_window, 6, "Send Delay (s):", email_delay)

		def save_and_close():
			smtp_settings['host'] = smtp_host.get()
			smtp_settings['port'] = smtp_port.get()
			smtp_settings['username'] = smtp_username.get()
			smtp_settings['password'] = smtp_password.get()
			smtp_settings['fromName'] = smtp_fromName.get()
			smtp_settings['fromAddress'] = smtp_fromAddress.get()
			email_settings['delay'] = email_delay.get()
			self.save_settings()
			settings_window.destroy()

		save_button = tk.Button(settings_window, text="Save", command=save_and_close)
		save_button.grid(row=7, column=1, padx=5, pady=5, sticky="e")

	def send_email(self):
		if not self.data:
			messagebox.showerror("Error", "No recipients found")
			return

		# redundant
		self.settings['email']['subject'] = self.subject_entry.get()
		self.settings['email']['template'] = self.template_text.get("1.0", tk.END).strip()

		subject = self.settings['email']['subject']
		template = self.settings['email']['template']

		progress_window = tk.Toplevel(self.root)
		progress_window.title("Sending Emails")

		progress_label = tk.Label(progress_window, text="Sending emails...")
		progress_label.pack(padx=10, pady=10)

		progress_bar = ttk.Progressbar(progress_window, orient="horizontal", length=300, mode="determinate")
		progress_bar.pack(padx=10, pady=10)

		#valid_recipients = len(self.valid_rows)
		#progress_bar["maximum"] = valid_recipients

		progress_bar['maximum'] = len(self.data) - 1

		for recipient_idx in range(1, len(self.data)):
			# TODO: check, doesn't work?
			#recipient_email = self.data[recipient_idx][self.settings['email']['columnName']]
			body, email = body_and_email(self.data, template, recipient_idx, self.settings['email']['columnName'])

			if not self.is_valid_email(email):
				continue

			try:
				mock_send_email({
					"host": self.settings['smtp']['host'],
					"port": self.settings['smtp']['port'],
					"username": self.settings['smtp']['username'],
					"password": self.settings['smtp']['password'],
					"fromName": self.settings['smtp']['fromName'],
					"fromAddress": self.settings['smtp']['fromAddress']
				}, {
					"toName": None, # TODO: add name
					"toAddress": email,
					"subject": subject,
					"body": body
				})
			except Exception as e:
				# prompt to abort or skip and keep going
				answer = messagebox.askyesnocancel(
					"Error",
					f"Error sending email to {email}\n{e}\nAbort (yes) or skip and keep going?",
					icon="warning"
				)
				if answer is True:
					progress_window.destroy()
					return

			# Update progress bar
			try:
				progress_bar["value"] = recipient_idx
				progress_label.config(text=f'Sent {recipient_idx}/{len(self.data)-1} emails')
				progress_window.update()
			except:
				messagebox.showinfo('Info', 'Sending emails cancelled')
				return

			if recipient_idx != len(self.data) - 1:
				sleep(self.settings['email']['delay'])

		messagebox.showinfo("Info", "All emails sent")
		progress_window.destroy()


	def update_preview(self, event=None):
		if self.data:
			preview, email = body_and_email(self.data, self.settings['email']['template'], self.current_row, self.settings['email']['columnName'])
			self.preview_email_label.config(text=email)
			self.preview_text.config(state=tk.NORMAL)
			self.preview_text.delete("1.0", tk.END)
			self.preview_text.insert("1.0", preview)
			self.preview_text.config(state=tk.DISABLED)

	def import_csv(self):
		"""Import CSV and display it in the table"""

		file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
		if file_path:
			with open(file_path, newline='') as csvfile:
				reader = csv.reader(csvfile)
				data = list(reader)
				if data:
					self.data = data
					self.count_valid_emails()
					self.current_row = self.valid_rows[0] if self.valid_rows else 1
					self.update_preview()
					self.display_table()

	def display_table(self):
		"""Display the CSV data in the Treeview"""

		if not self.data:
			return

		for widget in self.table_frame.winfo_children():
			widget.destroy()
		
		tree = ttk.Treeview(self.table_frame)
		
		# Define columns based on the first row (header)
		columns = self.data[0]
		tree["columns"] = columns
		tree["show"] = "headings"  # Hide the first empty column
		
		# Define headings
		for col in columns:
			tree.heading(col, text=col)
			tree.column(col, anchor=tk.W, width=100)  # Adjust the width as needed
		
		for row in self.data[1:]:
			tree.insert("", "end", values=row)
		
		tree.pack(fill=tk.BOTH, expand=True)

	def on_closing(self):
		self.save_settings()
		self.root.destroy()

	def __init__(self):
		self.root = tk.Tk()
		self.root.title("Email Automation App")

		self.data = None
		self.current_row = 1
		self.valid_rows = []

		self.settings_file = 'settings.json'
		self.load_settings()

		self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

		self.create_widgets()

	def load_settings(self):
		try:
			with open(self.settings_file, 'r') as f:
				self.settings = json.load(f)
		except FileNotFoundError:
			self.settings = {
				"smtp": {
					"host": "smtp.gmail.com",
					"port": 465,
					"username": "",
					"password": "",
					"fromName": "",
					"fromAddress": "",
				},
				"email": {
					"delay": 1,
					"subject": "Default Subject",
					"template": "Hello {Name},\n\nThis is a template email.\n\nBest regards,\nYour Company",
					"columnName": "Email",
				}
			}
			self.save_settings()

	def save_settings(self):
		with open(self.settings_file, 'w') as f:
			json.dump(self.settings, f, indent=4)

	def edit_subject(self):
		self.settings['email']['subject'] = self.subject_entry.get()
		return True
	
	def edit_template(self, event=None):
		self.template_text.edit_modified(False)  # Reset the modified flag
		self.settings['email']['template'] = self.template_text.get("1.0", tk.END).strip()
		self.update_preview()

	def create_widgets(self):
		subject_label = tk.Label(self.root, text="Subject:")
		subject_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")

		self.subject_entry = tk.Entry(self.root, width=50, validate="focusout", validatecommand=self.edit_subject)
		self.subject_entry.grid(row=0, column=1, padx=5, pady=5, sticky="we")
		self.subject_entry.insert(0, self.settings['email']['subject'])

		template_label = tk.Label(self.root, text="Template:")
		template_label.grid(row=1, column=0, padx=5, pady=5, sticky="nw")

		self.template_text = tk.Text(self.root, width=60, height=20)
		self.template_text.grid(row=1, column=1, padx=5, pady=5, sticky="we")
		self.template_text.insert("1.0", self.settings['email']['template'])
		self.template_text.bind("<<Modified>>", self.edit_template)

		email_columnname_label = tk.Label(self.root, text="Email column name:")
		email_columnname_label.grid(row=0, column=2, padx=5, pady=5, sticky="w")
		self.email_columnname_entry = tk.Entry(self.root, width=50)
		self.email_columnname_entry.grid(row=0, column=3, padx=5, pady=5, sticky="we")
		self.email_columnname_entry.insert(0, self.settings['email']['columnName'])
		self.email_columnname_entry.bind("<KeyRelease>", self.update_email_column_name)

		preview_label = tk.Label(self.root, text="Preview:")
		preview_label.grid(row=1, column=2, padx=5, pady=5, sticky="nw")

		self.preview_text = tk.Text(self.root, width=60, height=20, state=tk.DISABLED)
		self.preview_text.grid(row=1, column=3, padx=5, pady=5, sticky="we")

		preview_email_label = tk.Label(self.root, text="Recipient:")
		preview_email_label.grid(row=2, column=2, padx=5, pady=5, sticky="w")

		self.preview_email_label = tk.Label(self.root, text="")
		self.preview_email_label.grid(row=2, column=3, padx=5, pady=5, sticky="w")

		self.valid_email_count_label = tk.Label(self.root, text="")
		self.valid_email_count_label.grid(row=2, column=1, padx=5, pady=5, sticky="w")

		import_button = tk.Button(self.root, text="Import CSV", command=self.import_csv)
		import_button.grid(row=3, column=0, padx=5, pady=5, sticky="w")

		settings_button = tk.Button(self.root, text="Settings", command=self.open_settings)
		settings_button.grid(row=3, column=1, padx=5, pady=5, sticky="w")

		send_button = tk.Button(self.root, text="Send Email", command=self.send_email)
		send_button.grid(row=3, column=3, padx=5, pady=5, sticky="e")

		next_button = tk.Button(self.root, text="Next", command=self.next_row)
		next_button.grid(row=3, column=2, padx=5, pady=5, sticky="e")

		prev_button = tk.Button(self.root, text="Previous", command=self.prev_row)
		prev_button.grid(row=3, column=1, padx=5, pady=5, sticky="e")


		self.table_frame = tk.Frame(self.root)
		self.table_frame.grid(row=4, column=0, columnspan=4, padx=5, pady=5, sticky="nsew")


		self.root.grid_rowconfigure(4, weight=1)
		self.root.grid_columnconfigure(1, weight=1)
		self.root.grid_columnconfigure(3, weight=1)

		self.root.mainloop()

	def next_row(self):
		if self.data and self.valid_rows:
			current_index = self.valid_rows.index(self.current_row)
			next_index = (current_index + 1) % len(self.valid_rows)
			self.current_row = self.valid_rows[next_index]
			self.update_preview()

	def prev_row(self):
		if self.data and self.valid_rows:
			current_index = self.valid_rows.index(self.current_row)
			prev_index = (current_index - 1) % len(self.valid_rows)
			self.current_row = self.valid_rows[prev_index]
			self.update_preview()

	def is_valid_email(self, email):
		# TODO: Add stricter validation
		return "@" in email and "." in email

	def count_valid_emails(self):
		if not self.data:
			return

		email_column = self.settings['email']['columnName']
		email_col_idx = self.data[0].index(email_column) if email_column in self.data[0] else -1

		if email_col_idx != -1:
			self.valid_rows = [
				idx for idx, row in enumerate(self.data[1:], start=1)
				if self.is_valid_email(row[email_col_idx])
			]
		else:
			self.valid_rows = []

		valid_count = len(self.valid_rows)
		self.valid_email_count_label.config(text=f"Number of valid email addresses: {valid_count} / {len(self.data) - 1}")


	def update_email_column_name(self, event=None):
		new_column_name = self.email_columnname_entry.get()
		self.settings['email']['columnName'] = new_column_name
		self.count_valid_emails()
		self.current_row = self.valid_rows[0] if self.valid_rows else 1
		self.update_preview()
