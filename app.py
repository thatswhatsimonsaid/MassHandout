import os
import smtplib
from datetime import date
from email.message import EmailMessage

import streamlit as st

from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_models import LiturgyOfTheEucharistLanguage
from src.main import ReadingLanguageMode, internal_main


def generate_booklet_from_web(
    target_date: date,
    org_name: str,
    language_mode: ReadingLanguageMode = ReadingLanguageMode.MIXED,
) -> str:
    return internal_main(custom_date=target_date, custom_org=org_name, language_mode=language_mode)


def send_email_with_attachment(recipient_email: str, file_path: str):
    # Retrieve credentials from Streamlit secrets (or environment variables)
    smtp_server = st.secrets.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(st.secrets.get("SMTP_PORT", 465))
    sender_email = st.secrets.get("EMAIL_USER", "simon.nguyen1@veym.net")
    sender_password = st.secrets.get("EMAIL_PASSWORD", "")

    msg = EmailMessage()
    msg["Subject"] = "Your Requested Mass Booklet"
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg.set_content(
        "Hello!\n\nAttached is your generated VEYM Mass Booklet. Please review and proofread before printing.\n\nLeave the Mass, live the Mass!"
    )

    # Attach the .docx file
    with open(file_path, "rb") as f:
        file_data = f.read()
        file_name = os.path.basename(file_path)

    msg.add_attachment(
        file_data,
        maintype="application",
        subtype="vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=file_name,
    )

    # Send securely via SSL
    with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
        server.login(sender_email, sender_password)
        server.send_message(msg)


def main():
    st.title("📖 VEYM Mass Booklet Generator")

    user_email = st.text_input("Your Email Address", type="email", value="simon.nguyen1@veym.net", required=True)
    target_date = st.date_input(
        "Mass Date (MMDDYY)",
        value=date.today(),
        required=True,
        min_value=date(month=1, day=1, year=2025),
        max_value=date.today(),
    )
    org_name = st.text_input("Organization / Chapter", value="VEYM Chapter", required=True)
    selected_language = st.radio(
        "Liturgy of the Word (Reading(s)) Language",
        options=[mode.value for mode in ReadingLanguageMode],
        index=2,
        horizontal=True,
    )
    language_mode = ReadingLanguageMode(selected_language)

    st.radio(
        "Liturgy of the Eucharist Language",
        options=[lang.value for lang in LiturgyOfTheEucharistLanguage],
        index=1,
        horizontal=True,
    )

    if st.button("Generate & Email Booklet"):
        if len(user_email) > 0:
            with st.spinner("Generating your booklet and dispatching email..."):
                try:
                    # 1. Run core generation logic returning the .docx path
                    output_path = generate_booklet_from_web(target_date, org_name, language_mode)

                    # 2. Send via SMTP to the specified email (default: 'simon.nguyen1@veym.net')
                    send_email_with_attachment(user_email, output_path)

                    st.success(f"Success! Your booklet has been emailed to {user_email}.")
                except Exception as e:
                    st.error(f"An error occurred: {e}")
        else:
            st.error("Please provide a valid (non-empty) email address.")


if __name__ == "__main__":
    main()
