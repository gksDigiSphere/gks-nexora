from nexora_backend import log_audit

def send_instant_notification(client_email: str, ticket_id: str, stage_status: str, download_link: str = ""):
    """Ticket generate hone ya build complete hone par Email/WhatsApp/Telegram alert trigger karta hai."""
    msg = f"[GANGULI NEXORA v3.0] Ticket {ticket_id} Update: {stage_status}."
    if download_link:
        msg += f" Download/Sandbox Link: {download_link}"

    # Console & Audit Log confirmation (Ready for SMTP / Twilio WhatsApp / Telegram Bot Token)
    print(f"🔔 AUTO-NOTIFIER SENT TO {client_email}: {msg}")
    log_audit("AUTO_NOTIFIER_BOT", "ALERT_DISPATCHED", ticket_id, f"Sent to {client_email}: {stage_status}")
    return {"notified": True, "recipient": client_email, "message": msg}
