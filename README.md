# MLflyt Lead Generator 🚚

**Bygget:** 2026-01-30  
**Kategori:** MLflyt  
**Prioritet:** 9/10  
**Status:** ✅ Klar til brug

## Hvad gør det?

MLflyt Lead Generator er et automatiseret system der finder potentielle flytte-kunder fra forskellige online kilder:

- **Boligsiden.dk** - Finder folk der har købt/solgt bolig (skal flytte!)
- **Jobindex.dk** - Finder folk med nyt job i anden by (skal måske flytte!)
- **DBA.dk** - Finder folk der sælger alt pga flytning

Systemet scorer leads efter kvalitet, og kan automatisk sende tilbud via email.

## Værdi for MLflyt

💰 **Finder kunder automatisk** - Du behøver ikke lede manuelt  
⚡ **Hurtig respons** - Kontakt leads mens de stadig aktivt leder efter flyttefirma  
📊 **Scoring system** - Fokusér på de varmeste leads først  
🤖 **Automatiseret** - Kører på autopilot og sender emails mens du sover

---

## Installation

### 1. Gå til build mappen
```bash
cd ~/nightly-builds/2026-01-30
```

### 2. Installer afhængigheder (hvis nødvendigt)
```bash
# Systemet bruger kun standard Python 3.8+ biblioteker
# Ingen ekstra installation nødvendig!
```

### 3. Konfigurer systemet
```bash
python3 email_sender.py --configure
```

Eller rediger `config.json` manuelt med dine indstillinger.

---

## Hurtig Start

### Trin 1: Konfigurer MLflyt info
Rediger `config.json`:
```json
"mlflyt": {
    "company_name": "MLflyt",
    "email": "kontakt@mlflyt.dk",
    "phone": "+45 12 34 56 78",
    "website": "https://mlflyt.dk",
    "base_price": 1500,
    "price_per_km": 8,
    "price_per_room": 500
}
```

### Trin 2: Konfigurer Email
For at sende emails automatisk:

**Gmail:**
1. Gå til Google Account → Security → 2-Step Verification → App passwords
2. Generer en ny app password
3. Brug den i config.json (IKKE din normale password!)

**Andre udbydere:**
- Outlook: `smtp.office365.com`, port 587
- One.com: `send.one.com`, port 587

### Trin 3: Aktiver Scraping
Rediger `config.json`:
```json
"scraping": {
    "boligsiden_enabled": true,
    "jobindex_enabled": true,
    "dba_enabled": true
}
```

**BEMÆRK:** Dette er en skabelon. Faktisk scraping kræver at du implementerer API kald eller browser automation.

### Trin 4: Kør Lead Finder
```bash
python3 lead_finder.py
```

### Trin 5: Send Tilbud
```bash
# Interaktiv mode
python3 email_sender.py

# Eller command-line
python3 email_sender.py --preview --lead-id ABC123
python3 email_sender.py --send --lead-id ABC123
python3 email_sender.py --send-all
```

---

## Filstruktur

```
~/nightly-builds/2026-01-30/
├── lead_finder.py      # Hovedscript - finder leads
├── email_sender.py     # Sender emails til leads
├── templates.json      # Email skabeloner
├── config.json         # Konfiguration
├── leads_db.json       # Database med alle leads (oprettes automatisk)
├── sent_emails.log     # Log over sendte emails (oprettes automatisk)
└── README.md           # Denne fil
```

---

## Lead Scoring System

Hvert lead får en score (0-100) baseret på:

| Faktor | Points | Betydning |
|--------|--------|-----------|
| Har email | 30 | Kan kontaktes direkte |
| Har telefon | 20 | Alternativ kontakt |
| Har flyttedato | 25 | Klar til at booke |
| Specifikt antal værelser | 15 | Kvalificeret lead |
| I service område | 10 | Kan betjene dem |
| **TOTAL** | **100** | Jo højere, desto bedre |

### Score Fortolkning
- **80-100:** 🔥 Super varm - kontakt straks!
- **50-79:** 🌡️ Varm - god chance for konvertering
- **25-49:** 😐 Middel - kan være relevant
- **0-24:** ❄️ Kold - lav prioritet

---

## Email Templates

Systemet kommer med 5 skabeloner:

### 1. `initial_offer`
Første kontakt til nyt lead. Professionelt og vennligt tilbud med prisestimat.

### 2. `follow_up`
Opfølgning på leads der ikke har svaret efter første email.

### 3. `corporate_offer`
Til virksomheder der flytter medarbejdere (fra Jobindex).

### 4. `dba_quick_offer`
Hurtig tilbud til folk på DBA der skal flytte NU.

### 5. `confirmation`
Bekræftelse når en kunde har booket.

### Tilpas Skabeloner
Rediger `templates.json` og brug disse variabler:
- `{{name}}` - Leadets navn
- `{{email}}` - Email adresse
- `{{phone}}` - MLflyt telefon
- `{{from_address}}` - Flytte fra
- `{{to_address}}` - Flytte til
- `{{move_date}}` - Flyttedato
- `{{rooms}}` - Antal værelser
- `{{price_estimate}}` - Beregnet pris
- `{{company}}` - MLflyt
- `{{website}}` - MLflyt.dk

---

## Brug (Detaljeret)

### Finde Nye Leads
```bash
# Kør lead finder
python3 lead_finder.py

# Output:
# 🚚 MLflyt Lead Generator
# 📊 Eksisterende leads: 0
# 🔍 Søger efter nye leads...
#    Fundet 3 leads fra alle kilder
#    3 nye leads (ikke i database)
# 💾 Gemt 3 nye leads til database
```

### Send Email til Ét Lead
```bash
# Vis alle leads der kan kontaktes
python3 email_sender.py

# Vælg option 1 for at se leads
# Vælg option 2 for preview
# Vælg option 3 for at sende
```

### Send til Mange Leads
```bash
# Send til alle med score >= 50
python3 email_sender.py --send-all --min-score 50
```

### Konfigurer Email
```bash
python3 email_sender.py --configure
```

---

## Automatisering (Cron Job)

For at køre automatisk hver dag kl. 08:00:

```bash
# Åbn crontab
export EDITOR=nano && crontab -e

# Tilføj denne linje:
0 8 * * * cd ~/nightly-builds/2026-01-30 && /usr/bin/python3 lead_finder.py >> ~/nightly-builds/2026-01-30/cron.log 2>&1

# Gem og luk (Ctrl+O, Enter, Ctrl+X)
```

Dette vil:
- Finde nye leads hver morgen kl. 08:00
- Gemme dem i databasen
- Du kan derefter manuelt sende emails

---

## Implementér Faktisk Scraping

Denne version er en skabelon med placeholder data. For at få rigtige leads:

### Option A: Boligsiden API
Kontakt Boligsiden for API adgang. Kræver typisk partnerskabsaftale.

### Option B: Browser Automation
Brug Playwright eller Selenium:

```python
# Eksempel med Playwright
from playwright.sync_api import sync_playwright

def scrape_boligsiden():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("https://www.boligsiden.dk/solgt")
        # ... ekstraher data
        browser.close()
```

### Option C: Manuel Import
Hvis du finder leads manuelt, kan du tilføje dem direkte til `leads_db.json`:

```json
{
  "id": "manual_001",
  "source": "manual",
  "name": "Peter Hansen",
  "email": "peter@example.dk",
  "phone": "12345678",
  "address_from": "Aarhus C",
  "move_date": "2026-03-15",
  "found_at": "2026-01-30T10:00:00",
  "status": "new"
}
```

---

## Tips til Succes

### 🎯 Fokuser på Kvalitet
- Prioritér leads med score 70+
- Personliggør emails før afsendelse
- Følg op efter 3-5 dage

### ⏰ Timing er Alt
- Kontakt leads inden for 24 timer
- DBA leads: Kontakt SAMME DAG (de skal flytte hurtigt!)
- Boligsiden leads: Kontakt inden for 3 dage

### 📧 Email Best Practices
- Hold det kort og professionelt
- Inkluder altid telefonnummer
- Tilføj social proof (anmeldelser)
- Én klar call-to-action

### 🔄 Følg Op
- Første email: Dag 0
- Opfølgning: Dag 3
- Sidste opfølgning: Dag 7
- Marker som rejected hvis ingen svar

---

## Fejlfinding

### Problem: "Ingen email konfigureret"
**Løsning:**
```bash
python3 email_sender.py --configure
```

### Problem: Emails kommer ikke frem
**Tjek:**
1. Er auto_send slået til i config?
2. Er email/password korrekt?
3. Tjek spam folder
4. Brug App Password (Gmail) ikke normal password

### Problem: Ingen leads fundet
**Årsager:**
- Scraping er slået fra i config
- Placeholder data - implementér rigtig scraping
- Ingen aktive annoncer på kilderne

---

## Statistik og Tracking

Systemet gemmer automatisk:
- **leads_db.json:** Alle leads med status
- **sent_emails.log:** Historik over sendte emails
- **Score udvikling:** Se hvilke kilder giver bedste leads

### Vis Statistik
```bash
python3 lead_finder.py
# Se "STATISTIK" sektionen i output
```

---

## Sikkerhed og Etik

### ⚠️ Vigtige Regler
1. **Altid opt-in** - Kontakt kun folk der aktivt søger flyttehjælp
2. **Respekter afmeldinger** - Stop med det samme hvis nogen siger nej tak
3. **GDPR compliance** - Gem kun nødvendige data
4. **Spam regler** - Max 50 emails per dag
5. **Professionel tone** - Aldrig aggressivt salg

### Anbefalet Fremgangsmåde
- Varme leads (DBA): Email + telefonopringing
- Kolde leads (Boligsiden): Email først, ring derefter
- Virksomheder (Jobindex): Professionel email, ingen opkald

---

## Næste Skridt

### Uge 1: Opsætning
- [ ] Konfigurer email
- [ ] Tilpas email skabeloner
- [ ] Test med dummy data
- [ ] Implementér én scraper (start med DBA - nemmest)

### Uge 2: Testing
- [ ] Kør lead finder dagligt
- [ ] Send 5-10 test emails
- [ ] Tilpas baseret på respons
- [ ] Track konverteringsrater

### Uge 3: Skalering
- [ ] Implementér alle scrapers
- [ ] Automatiser med cron job
- [ ] Optimer email copy baseret på data
- [ ] Etablér opfølgning workflow

---

## Integration med Andre Systemer

### Med Dashboard
- Eksporter leads som CSV til Google Sheets
- Importér kontakter til CRM
- Track konverteringer i dashboard

### Med N8N
- Trigger workflow når nyt lead findes
- Send notifikation til telefon
- Opret opgave i projektstyring

---

## Support

Har du spørgsmål eller brug for hjælp?
- Spørg Ghetto! 🤖
- Se kode kommentarer for tekniske detaljer
- Tjek `config.json` for alle indstillinger

---

## Ændringslog

**v1.0 (2026-01-30)**
- ✅ Initial release
- ✅ Lead scoring system
- ✅ 5 email templates
- ✅ Email sender med SMTP
- ✅ Lead database med JSON
- ✅ Kommandolinje interface
- ✅ Konfigurations styring

---

*Bygget af Nightly Builder PRO – optimeret til Mujaffa's behov* 🚀
