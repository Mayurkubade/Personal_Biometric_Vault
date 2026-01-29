import tkinter as tk
from tkinter import messagebox
import threading
import os

# Import backend flows
from main import enrollment_flow, authentication_flow, owner_enrolled


class BiometricVaultGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal AI Biometric Vault")
        self.root.geometry("420x300")
        self.root.resizable(False, False)

        # Title
        self.title_label = tk.Label(
            root,
            text="PERSONAL AI BIOMETRIC VAULT",
            font=("Arial", 14, "bold")
        )
        self.title_label.pack(pady=20)

        # Status label
        self.status_label = tk.Label(
            root,
            text="Status: Vault Locked",
            font=("Arial", 11),
            fg="blue"
        )
        self.status_label.pack(pady=10)

        # Enroll button
        self.enroll_btn = tk.Button(
            root,
            text="Enroll Owner",
            width=20,
            height=2,
            command=self.start_enrollment
        )
        self.enroll_btn.pack(pady=10)

        # Authenticate button
        self.auth_btn = tk.Button(
            root,
            text="Authenticate",
            width=20,
            height=2,
            command=self.start_authentication
        )
        self.auth_btn.pack(pady=10)

        self.update_buttons()

    def update_status(self, text, color="black"):
        self.status_label.config(text=f"Status: {text}", fg=color)

    def update_buttons(self):
        if owner_enrolled():
            self.enroll_btn.config(state=tk.DISABLED)
            self.auth_btn.config(state=tk.NORMAL)
            self.update_status("Owner Enrolled – Vault Locked", "blue")
        else:
            self.enroll_btn.config(state=tk.NORMAL)
            self.auth_btn.config(state=tk.DISABLED)
            self.update_status("No Owner Enrolled", "red")

    def start_enrollment(self):
        if owner_enrolled():
            messagebox.showinfo("Info", "Owner already enrolled.")
            return

        self.update_status("Enrollment in progress...", "orange")
        self.disable_buttons()

        t = threading.Thread(target=self.run_enrollment, daemon=True)
        t.start()

    def run_enrollment(self):
        try:
            enrollment_flow()
            self.update_status("Enrollment Completed", "green")
            messagebox.showinfo("Success", "Enrollment completed successfully.")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.update_status("Enrollment Failed", "red")
        finally:
            self.update_buttons()

    def start_authentication(self):
        self.update_status("Authenticating...", "orange")
        self.disable_buttons()

        t = threading.Thread(target=self.run_authentication, daemon=True)
        t.start()

    def run_authentication(self):
        try:
            authentication_flow()
            self.update_status("Authentication Finished", "green")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.update_status("Authentication Error", "red")
        finally:
            self.update_buttons()

    def disable_buttons(self):
        self.enroll_btn.config(state=tk.DISABLED)
        self.auth_btn.config(state=tk.DISABLED)


def main():
    root = tk.Tk()
    app = BiometricVaultGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
