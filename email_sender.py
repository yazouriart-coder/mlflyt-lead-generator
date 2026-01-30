#!/usr/bin/env python3
"""
MLflyt Email Sender
Sender automatisk tilbud til leads via email

Bygget: 2026-01-30
Kategori: MLflyt
"""

import json
import argparse
import sys
from datetime import datetime
from pathlib import Path

# Import fra lead_finder
from lead_finder import load_config, load_leads, save_leads, Lead, EmailSender

LEADS_DB_FILE = Path(__file__).parent / "leads_db.json"
SENT_LOG_FILE = Path(__file__).parent / "sent_emails.log"

def show_menu():
    """Viser interaktivt menu"""
    print("\n📧 MLflyt Email Sender")
    print("=" * 60)
    print("\nVælg en handling:")
    print("  1. Vis alle leads der kan kontaktes")
    print("  2. Preview email til specifikt lead")
    print("  3. Send email til specifikt lead")
    print("  4. Send til alle varme leads (score >= 50)")
    print("  5. Vis sendt log")
    print("  6. Konfigurer email indstillinger")
    print("  0. Afslut")
    print()

def list_contactable_leads(leads: list) -> list:
    """Lister alle leads der kan kontaktes (har email)"""
    contactable = [l for l in leads if l.email and l.status == "new"]
    
    if not contactable:
        print("\nIngen leads med email og status 'new' fundet.")
        return []
    
    print(f"\n📋 LEADS KLAR TIL KONTAKT ({len(contactable)}):")
    print("-" * 100)
    print(f"{'#':<4} {'ID':<14} {'Score':<6} {'Navn':<25} {'Email':<30} {'Kilde'}")
    print("-" * 100)
    
    for i, lead in enumerate(contactable, 1):
        name = (lead.name or "-")[:23]
        email = (lead.email or "-")[:28]
        print(f"{i:<4} {lead.id:<14} {lead.score:<6} {name:<25} {email:<30} {lead.source}")
    
    print()
    return contactable

def select_lead_by_number(leads: list) -> Lead:
    """Lader brugeren vælge et lead med nummer"""
    while True:
        try:
            choice = input("Indtast nummer på lead (eller 0 for at annullere): ")
            idx = int(choice) - 1
            if choice == "0":
                return None
            if 0 <= idx < len(leads):
                return leads[idx]
            print("Ugyldigt nummer. Prøv igen.")
        except ValueError:
            print("Indtast et gyldigt nummer.")

def log_sent_email(lead: Lead, template: str, success: bool):
    """Logger afsendt email"""
    timestamp = datetime.now().isoformat()
    status = "✅ SENDT" if success else "❌ FEJL"
    log_entry = f"[{timestamp}] {status} | {lead.id} | {lead.email} | {template}\n"
    
    with open(SENT_LOG_FILE, "a") as f:
        f.write(log_entry)

def send_to_lead(lead: Lead, sender: EmailSender, auto_send: bool = False) -> bool:
    """Sender email til et lead"""
    if not auto_send:
        print(f"\n🔍 Preview for {lead.name or lead.email}:")
        sender.preview_email(lead)
        
        confirm = input("Send denne email? (ja/nej): ").lower()
        if confirm not in ["ja", "j", "yes", "y"]:
            print("Afbrudt.")
            return False
    
    success = sender.send_offer(lead)
    
    if success:
        lead.status = "contacted"
        log_sent_email(lead, "initial_offer", True)
        print(f"✅ Email sendt til {lead.email}")
    else:
        log_sent_email(lead, "initial_offer", False)
        print(f"❌ Kunne ikke sende til {lead.email}")
    
    return success

def send_to_all_hot_leads(config: dict, min_score: int = 50):
    """Sender til alle varme leads"""
    leads = load_leads()
    hot_leads = [l for l in leads if l.score >= min_score and l.email and l.status == "new"]
    
    if not hot_leads:
        print(f"\nIngen varme leads (score >= {min_score}) fundet.")
        return
    
    print(f"\n🔥 Fundet {len(hot_leads)} varme leads")
    sender = EmailSender(config)
    
    # Vis preview af første
    print("\n--- Preview af første email ---")
    sender.preview_email(hot_leads[0])
    
    confirm = input(f"\nSend til alle {len(hot_leads)} leads? (ja/nej): ").lower()
    if confirm not in ["ja", "j", "yes", "y"]:
        print("Afbrudt.")
        return
    
    # Send til alle
    sent_count = 0
    for lead in hot_leads:
        if sender.send_offer(lead):
            lead.status = "contacted"
            log_sent_email(lead, "initial_offer", True)
            sent_count += 1
            print(f"✅ {sent_count}/{len(hot_leads)}: {lead.email}")
        else:
            log_sent_email(lead, "initial_offer", False)
        
        # Lille delay mellem emails for at undgå spam filter
        import time
        time.sleep(2)
    
    # Gem opdaterede leads
    save_leads(leads)
    
    print(f"\n🎉 Færdig! Sendt {sent_count}/{len(hot_leads)} emails")

def show_sent_log():
    """Viser log over sendte emails"""
    if not SENT_LOG_FILE.exists():
        print("\nIngen sendt log endnu.")
        return
    
    print("\n📨 SENDTE EMAILS LOG:")
    print("-" * 80)
    
    with open(SENT_LOG_FILE) as f:
        lines = f.readlines()
    
    # Vis sidste 20 entries
    for line in lines[-20:]:
        print(line.strip())
    
    print(f"\nTotal sendt: {len(lines)} emails")

def configure_email():
    """Hjælper med at konfigurere email"""
    config = load_config()
    email_config = config.get("email", {})
    
    print("\n⚙️  EMAIL KONFIGURATION")
    print("=" * 60)
    print("\nNuværende indstillinger:")
    print(f"  SMTP Server: {email_config.get('smtp_server', 'smtp.gmail.com')}")
    print(f"  Port: {email_config.get('smtp_port', 587)}")
    print(f"  Username: {email_config.get('username', 'IKKE SAT')}")
    print(f"  Password: {'*' * len(email_config.get('password', '')) if email_config.get('password') else 'IKKE SAT'}")
    print(f"  Auto-send: {'AKTIVERET' if email_config.get('auto_send') else 'DEAKTIVERET'}")
    
    print("\nIndtast nye værdier (eller tryk Enter for at beholde nuværende):")
    
    new_server = input(f"SMTP Server [{email_config.get('smtp_server', 'smtp.gmail.com')}]: ").strip()
    new_port = input(f"Port [{email_config.get('smtp_port', 587)}]: ").strip()
    new_username = input(f"Username [{email_config.get('username', 'DIN_EMAIL@gmail.com')}]: ").strip()
    new_password = input("Password (skjult): ").strip()
    
    print("\nVælg auto-send:")
    print("  1. Deaktiveret (vis preview først)")
    print("  2. Aktiveret (send med det samme)")
    auto_choice = input("Valg [1]: ").strip() or "1"
    
    # Opdater config
    if new_server:
        email_config['smtp_server'] = new_server
    if new_port:
        email_config['smtp_port'] = int(new_port)
    if new_username:
        email_config['username'] = new_username
    if new_password:
        email_config['password'] = new_password
    
    email_config['auto_send'] = (auto_choice == "2")
    
    config['email'] = email_config
    
    # Gem
    config_file = Path(__file__).parent / "config.json"
    config_file.write_text(json.dumps(config, indent=2, ensure_ascii=False))
    
    print("\n✅ Konfiguration gemt!")
    print("   Test med: python3 email_sender.py --preview")

def interactive_mode(config: dict):
    """Interaktiv menu-mode"""
    while True:
        show_menu()
        choice = input("Dit valg: ").strip()
        
        if choice == "1":
            leads = load_leads()
            list_contactable_leads(leads)
        
        elif choice == "2":
            leads = load_leads()
            contactable = list_contactable_leads(leads)
            if contactable:
                lead = select_lead_by_number(contactable)
                if lead:
                    sender = EmailSender(config)
                    sender.preview_email(lead)
        
        elif choice == "3":
            leads = load_leads()
            contactable = list_contactable_leads(leads)
            if contactable:
                lead = select_lead_by_number(contactable)
                if lead:
                    sender = EmailSender(config)
                    if send_to_lead(lead, sender):
                        save_leads(leads)
        
        elif choice == "4":
            send_to_all_hot_leads(config)
        
        elif choice == "5":
            show_sent_log()
        
        elif choice == "6":
            configure_email()
            config = load_config()  # Reload
        
        elif choice == "0":
            print("Farvel!")
            break
        
        else:
            print("Ugyldigt valg. Prøv igen.")

def main():
    parser = argparse.ArgumentParser(description="MLflyt Email Sender")
    parser.add_argument("--preview", action="store_true", help="Vis preview af email")
    parser.add_argument("--send", action="store_true", help="Send email")
    parser.add_argument("--lead-id", type=str, help="Lead ID at sende til")
    parser.add_argument("--send-all", action="store_true", help="Send til alle varme leads")
    parser.add_argument("--min-score", type=int, default=50, help="Minimum score for auto-send")
    parser.add_argument("--configure", action="store_true", help="Konfigurer email")
    
    args = parser.parse_args()
    
    config = load_config()
    
    # Hvis ingen args, start interaktiv mode
    if len(sys.argv) == 1:
        interactive_mode(config)
        return
    
    if args.configure:
        configure_email()
        return
    
    if args.preview:
        if not args.lead_id:
            print("Brug --lead-id til at angive hvilket lead")
            return
        
        leads = load_leads()
        lead = next((l for l in leads if l.id == args.lead_id), None)
        
        if not lead:
            print(f"Lead {args.lead_id} ikke fundet")
            return
        
        sender = EmailSender(config)
        sender.preview_email(lead)
    
    elif args.send:
        if not args.lead_id:
            print("Brug --lead-id til at angive hvilket lead")
            return
        
        leads = load_leads()
        lead = next((l for l in leads if l.id == args.lead_id), None)
        
        if not lead:
            print(f"Lead {args.lead_id} ikke fundet")
            return
        
        sender = EmailSender(config)
        if send_to_lead(lead, sender, auto_send=config.get("email", {}).get("auto_send", False)):
            save_leads(leads)
    
    elif args.send_all:
        send_to_all_hot_leads(config, args.min_score)

if __name__ == "__main__":
    main()
