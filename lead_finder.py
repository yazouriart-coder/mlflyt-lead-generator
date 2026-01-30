#!/usr/bin/env python3
"""
MLflyt Lead Generator
Finder flytte-kunder automatisk fra Boligsiden, Jobindex, etc.
Sender automatisk tilbud via email.

Bygget: 2026-01-30
Kategori: MLflyt
Prioritet: 9/10
"""

import json
import re
import time
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

# ============================================
# KONFIGURATION
# ============================================
CONFIG_FILE = Path(__file__).parent / "config.json"
LEADS_DB_FILE = Path(__file__).parent / "leads_db.json"
TEMPLATES_FILE = Path(__file__).parent / "templates.json"

@dataclass
class Lead:
    """Repræsenterer en potentiel kunde"""
    id: str
    source: str  # boligsiden, jobindex, facebook, etc.
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    address_from: Optional[str]
    address_to: Optional[str]
    move_date: Optional[str]
    property_type: Optional[str]  # lejlighed, hus, værelse
    rooms: Optional[int]
    square_meters: Optional[int]
    found_at: str
    status: str = "new"  # new, contacted, converted, rejected
    notes: str = ""
    score: int = 0  # 0-100, hvor varm leadet er

def load_config() -> dict:
    """Loader konfiguration fra config.json"""
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return create_default_config()

def create_default_config() -> dict:
    """Opretter default konfiguration"""
    config = {
        "tool": "MLflyt Lead Generator",
        "version": "1.0",
        "created": "2026-01-30",
        "mlflyt": {
            "company_name": "MLflyt",
            "email": "kontakt@mlflyt.dk",
            "phone": "+45 XX XX XX XX",
            "website": "https://mlflyt.dk",
            "base_price": 1500,  # kr
            "price_per_km": 8,   # kr
            "price_per_room": 500  # kr
        },
        "scraping": {
            "boligsiden_enabled": True,
            "jobindex_enabled": True,
            "dba_enabled": True,
            "facebook_enabled": False,  # Kræver login
            "check_interval_hours": 12
        },
        "filters": {
            "min_rooms": 1,
            "max_rooms": 10,
            "areas": ["Aarhus", "Århus", "Odense", "København", "Aalborg"],
            "exclude_words": ["container", "rydning", "dødsbo", "gratis"]
        },
        "email": {
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "username": "DIN_EMAIL@gmail.com",
            "password": "DIN_APP_PASSWORD",
            "sender_name": "MLflyt",
            "auto_send": False  # Sæt til True når du er klar
        },
        "scoring": {
            "has_email": 30,
            "has_phone": 20,
            "has_move_date": 25,
            "specified_rooms": 15,
            "in_service_area": 10
        }
    }
    save_config(config)
    return config

def save_config(config: dict):
    """Gemmer konfiguration"""
    CONFIG_FILE.write_text(json.dumps(config, indent=2, ensure_ascii=False))

def load_leads() -> List[Lead]:
    """Loader eksisterende leads fra database"""
    if not LEADS_DB_FILE.exists():
        return []
    
    data = json.loads(LEADS_DB_FILE.read_text())
    return [Lead(**lead_data) for lead_data in data]

def save_leads(leads: List[Lead]):
    """Gemmer leads til database"""
    data = [asdict(lead) for lead in leads]
    LEADS_DB_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False))

def load_templates() -> dict:
    """Loader email templates"""
    if TEMPLATES_FILE.exists():
        return json.loads(TEMPLATES_FILE.read_text())
    return {}

def calculate_lead_score(lead: Lead, config: dict) -> int:
    """Beregner en score for hvor varm leadet er (0-100)"""
    scoring = config.get("scoring", {})
    score = 0
    
    if lead.email:
        score += scoring.get("has_email", 30)
    if lead.phone:
        score += scoring.get("has_phone", 20)
    if lead.move_date:
        score += scoring.get("has_move_date", 25)
    if lead.rooms:
        score += scoring.get("specified_rooms", 15)
    
    # Check om adressen er i service område
    service_areas = config.get("filters", {}).get("areas", [])
    if any(area.lower() in (lead.address_from or "").lower() for area in service_areas):
        score += scoring.get("in_service_area", 10)
    
    return min(score, 100)

def generate_lead_id(source: str, unique_data: str) -> str:
    """Genererer unik ID for et lead"""
    import hashlib
    return hashlib.md5(f"{source}:{unique_data}".encode()).hexdigest()[:12]

# ============================================
# SCRAPERS - Disse skal tilpasses til hver kilde
# ============================================

class BoligsidenScraper:
    """
    Scraper for Boligsiden.dk
    Finder folk der har solgt købt bolig (skal flytte!)
    
    BEMÆRK: Dette er en skabelon. Faktisk scraping kræver:
    1. API adgang eller
    2. Browser automation med playwright/selenium
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.source = "boligsiden"
    
    def search_new_listings(self) -> List[Lead]:
        """
        Søger efter nyudsolgte boliger i Aarhus området
        Disse folk skal flytte inden for 3 måneder!
        """
        leads = []
        
        # TODO: Implementér faktisk scraping her
        # Eksempel på hvad der skal gøres:
        # 1. Gå til boligsiden.dk/solgt
        # 2. Filtrer for Aarhus + omegn
        # 3. Sorter efter senest solgt
        # 4. For hver ejendom, prøv at finde kontaktinfo
        
        print(f"[{self.source}] Søger efter ny-solgte boliger...")
        
        # PLACEHOLDER DATA - fjern når scraping virker
        # Dette viser strukturen for hvad der findes
        placeholder_leads = [
            Lead(
                id=generate_lead_id(self.source, "ny_mosegade_12"),
                source=self.source,
                name="Familie Møller",
                email=None,  # Skal findes via offentlige registre eller ejendomsmægler
                phone=None,
                address_from="Mosegade 12, 8200 Aarhus N",
                address_to=None,
                move_date=None,
                property_type="lejlighed",
                rooms=3,
                square_meters=85,
                found_at=datetime.now().isoformat(),
                status="new",
                notes="Solgt for 2.450.000 kr. d. 15/1-2026. Skal flytte senest 15/4-2026"
            )
        ]
        
        print(f"[{self.source}] Fundet {len(placeholder_leads)} potentielle leads (PLACEHOLDER)")
        return placeholder_leads

class JobindexScraper:
    """
    Scraper for Jobindex.dk
    Finder folk der har fået nyt job (skal måske flytte!)
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.source = "jobindex"
    
    def search_relocation_jobs(self) -> List[Lead]:
        """
        Søger efter stillinger med 'relocation' eller i andre byer
        Folk der får job i ny by skal flytte
        """
        leads = []
        
        print(f"[{self.source}] Søger efter jobs med relocation...")
        
        # TODO: Implementér faktisk scraping
        # 1. Søg på jobindex.dk med keywords: "relocation package", "flytte", etc.
        # 2. Identificer jobs i andre byer end ansøgerens nuværende
        # 3. Notér virksomheder (kan kontaktes for firmakunder!)
        
        placeholder_leads = [
            Lead(
                id=generate_lead_id(self.source, "tech_job_aarhus"),
                source=self.source,
                name="Software Engineer Ansøger",
                email=None,
                phone=None,
                address_from="København",
                address_to="Aarhus",
                move_date=None,
                property_type=None,
                rooms=2,
                square_meters=None,
                found_at=datetime.now().isoformat(),
                status="new",
                notes="Stilling hos tech virksomhed i Aarhus. Relocation assistance nævnt i annonce."
            )
        ]
        
        print(f"[{self.source}] Fundet {len(placeholder_leads)} potentielle leads (PLACEHOLDER)")
        return placeholder_leads

class DBAScraper:
    """
    Scraper for DBA.dk
    Finder folk der sælger møbler + skal flytte
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.source = "dba"
    
    def search_move_sales(self) -> List[Lead]:
        """
        Søger efter annoncer med tekster som:
        - "flytter" 
        - "skal flytte"
        - "rydder ud"
        - "afrejser"
        """
        leads = []
        
        print(f"[{self.source}] Søger efter flytter-salg...")
        
        # TODO: Implementér faktisk scraping
        # 1. Søg på dba.dk med keywords: "flytter", "skal flytte", "rydder"
        # 2. Parse annoncetekster for kontaktinfo
        # 3. Gem leads med høj score (de skal flytte NU!)
        
        placeholder_leads = [
            Lead(
                id=generate_lead_id(self.source, "dba_flytter_123"),
                source=self.source,
                name="Hansen",
                email="hansen@email.dk",
                phone="12345678",
                address_from="Aarhus C",
                address_to=None,
                move_date="2026-02-15",
                property_type=None,
                rooms=None,
                square_meters=None,
                found_at=datetime.now().isoformat(),
                status="new",
                notes="Sælger alt pga flytning. 'Skal flytte 15/2, alt skal væk!'"
            )
        ]
        
        print(f"[{self.source}] Fundet {len(placeholder_leads)} potentielle leads (PLACEHOLDER)")
        return placeholder_leads

# ============================================
# EMAIL SYSTEM
# ============================================

class EmailSender:
    """Håndterer afsendelse af tilbud til leads"""
    
    def __init__(self, config: dict):
        self.config = config.get("email", {})
        self.templates = load_templates()
        self.mlflyt = config.get("mlflyt", {})
    
    def send_offer(self, lead: Lead, template_name: str = "initial_offer") -> bool:
        """Sender tilbud til et lead"""
        
        if not self.config.get("auto_send", False):
            print(f"[EMAIL] AUTO-SEND er slået fra. ville have sendt til {lead.email}")
            print(f"        Brug --dry-run=false for at aktivere")
            return False
        
        if not lead.email:
            print(f"[EMAIL] Ingen email for lead {lead.id}")
            return False
        
        template = self.templates.get(template_name, {})
        subject = template.get("subject", "Dit flyttetilbud fra MLflyt")
        body = self.fill_template(template.get("body", ""), lead)
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = f"{self.config.get('sender_name', 'MLflyt')} <{self.config.get('username')}>"
            msg['To'] = lead.email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            server = smtplib.SMTP(self.config.get('smtp_server'), self.config.get('smtp_port'))
            server.starttls()
            server.login(self.config.get('username'), self.config.get('password'))
            server.send_message(msg)
            server.quit()
            
            print(f"[EMAIL] ✅ Sendt til {lead.email}")
            return True
            
        except Exception as e:
            print(f"[EMAIL] ❌ Fejl ved afsendelse: {e}")
            return False
    
    def fill_template(self, template: str, lead: Lead) -> str:
        """Fylder variabler ind i email template"""
        price_estimate = self.estimate_price(lead)
        
        replacements = {
            "{{name}}": lead.name or "Kære kunde",
            "{{company}}": self.mlflyt.get("company_name", "MLflyt"),
            "{{phone}}": self.mlflyt.get("phone", ""),
            "{{website}}": self.mlflyt.get("website", ""),
            "{{from_address}}": lead.address_from or "(adresse ikke angivet)",
            "{{to_address}}": lead.address_to or "(adresse ikke angivet)",
            "{{move_date}}": lead.move_date or "(dato ikke angivet)",
            "{{rooms}}": str(lead.rooms) if lead.rooms else "(ukendt)",
            "{{price_estimate}}": f"{price_estimate:,} kr.".replace(",", "."),
        }
        
        result = template
        for key, value in replacements.items():
            result = result.replace(key, value)
        
        return result
    
    def estimate_price(self, lead: Lead) -> int:
        """Estimerer pris baseret på lead data"""
        base = self.mlflyt.get("base_price", 1500)
        per_room = self.mlflyt.get("price_per_room", 500)
        
        if lead.rooms:
            return base + (lead.rooms * per_room)
        return base
    
    def preview_email(self, lead: Lead, template_name: str = "initial_offer"):
        """Viser preview af email uden at sende"""
        template = self.templates.get(template_name, {})
        
        print("\n" + "="*60)
        print("EMAIL PREVIEW")
        print("="*60)
        print(f"Til: {lead.email}")
        print(f"Emne: {template.get('subject', 'Dit flyttetilbud fra MLflyt')}")
        print("-"*60)
        print(self.fill_template(template.get("body", ""), lead))
        print("="*60 + "\n")

# ============================================
# HOVEDPROGRAM
# ============================================

def find_new_leads(config: dict) -> List[Lead]:
    """Finder nye leads fra alle kilder"""
    all_leads = []
    
    scraping = config.get("scraping", {})
    
    if scraping.get("boligsiden_enabled", False):
        scraper = BoligsidenScraper(config)
        all_leads.extend(scraper.search_new_listings())
    
    if scraping.get("jobindex_enabled", False):
        scraper = JobindexScraper(config)
        all_leads.extend(scraper.search_relocation_jobs())
    
    if scraping.get("dba_enabled", False):
        scraper = DBAScraper(config)
        all_leads.extend(scraper.search_move_sales())
    
    # Beregn score for alle leads
    for lead in all_leads:
        lead.score = calculate_lead_score(lead, config)
    
    # Sortér efter score (højest først)
    all_leads.sort(key=lambda x: x.score, reverse=True)
    
    return all_leads

def filter_existing_leads(new_leads: List[Lead], existing_leads: List[Lead]) -> List[Lead]:
    """Filtrerer leads der allerede findes i databasen"""
    existing_ids = {lead.id for lead in existing_leads}
    return [lead for lead in new_leads if lead.id not in existing_ids]

def display_leads(leads: List[Lead]):
    """Viser leads i en overskuelig tabel"""
    if not leads:
        print("Ingen leads fundet.")
        return
    
    print(f"\n{'ID':<14} {'Score':<6} {'Kilde':<12} {'Navn':<20} {'Email':<25} {'Telefon':<12} {'Status'}")
    print("-" * 120)
    
    for lead in leads:
        email = (lead.email or "-")[:23]
        name = (lead.name or "-")[:18]
        phone = (lead.phone or "-")[:10]
        print(f"{lead.id:<14} {lead.score:<6} {lead.source:<12} {name:<20} {email:<25} {phone:<12} {lead.status}")
    
    print()

def main():
    print("🚚 MLflyt Lead Generator")
    print("=" * 60)
    print()
    
    # Load konfiguration
    config = load_config()
    print(f"⚙️  Config loaded: {CONFIG_FILE}")
    
    # Check om config er blevet redigeret
    if config.get("email", {}).get("username") == "DIN_EMAIL@gmail.com":
        print("\n⚠️  ADVARSEL: Du skal konfigurere din email før afsendelse!")
        print("   Rediger config.json med dine email indstillinger\n")
    
    # Load eksisterende leads
    existing_leads = load_leads()
    print(f"📊 Eksisterende leads i database: {len(existing_leads)}")
    
    # Find nye leads
    print("\n🔍 Søger efter nye leads...")
    new_leads = find_new_leads(config)
    print(f"   Fundet {len(new_leads)} leads fra alle kilder")
    
    # Filtrer eksisterende
    unique_leads = filter_existing_leads(new_leads, existing_leads)
    print(f"   {len(unique_leads)} nye leads (ikke i database)")
    
    if unique_leads:
        # Beregn score
        for lead in unique_leads:
            lead.score = calculate_lead_score(lead, config)
        
        # Vis nye leads
        print("\n📋 NYE LEADS:")
        display_leads(unique_leads)
        
        # Tilføj til database
        existing_leads.extend(unique_leads)
        save_leads(existing_leads)
        print(f"💾 Gemt {len(unique_leads)} nye leads til database")
        
        # Vis høj-score leads der kan kontaktes
        hot_leads = [l for l in unique_leads if l.score >= 50 and l.email]
        if hot_leads:
            print(f"\n🔥 {len(hot_leads)} VARME LEADS (score >= 50 med email):")
            for lead in hot_leads:
                print(f"   - {lead.name or 'Ukendt'} ({lead.email}) - Score: {lead.score}")
            
            print("\n💡 Brug 'python3 email_sender.py --preview' for at se email")
            print("   Brug 'python3 email_sender.py --send' for at sende tilbud")
    else:
        print("\n✅ Ingen nye leads fundet denne gang.")
    
    # Vis statistik
    print("\n" + "=" * 60)
    print("📊 STATISTIK")
    print("=" * 60)
    by_status = {}
    by_source = {}
    for lead in existing_leads:
        by_status[lead.status] = by_status.get(lead.status, 0) + 1
        by_source[lead.source] = by_source.get(lead.source, 0) + 1
    
    print(f"Total leads: {len(existing_leads)}")
    print(f"Status: {dict(by_status)}")
    print(f"Kilder: {dict(by_source)}")
    
    print("\n" + "=" * 60)
    print("✅ Lead generation færdig!")
    print("=" * 60)

if __name__ == "__main__":
    main()
