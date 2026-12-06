"""Search keys only. Never deduplicate people using folded names."""
import unicodedata

def fold(term):
    return ''.join(c for c in unicodedata.normalize('NFD',term.casefold()) if not unicodedata.combining(c))

LABELS={
 'Nāga':'Nagas Nāgas नाग नागाः', 'Mānava':'Manavas मानव', 'Deva':'Devas देव',
 'Asura':'Asuras असुर', 'Yaksha':'Yakshas Yakṣa Yakṣas यक्ष',
 'Rakshasa':'Rakshasas Rākṣasa Rākṣasas राक्षस', 'Arjuna':'अर्जुन',
 'Ulupi':'Ulūpī उलूपी', 'Kauravya':'कौरव्य', 'Vasuki':'Vāsuki वासुकि',
 'Takshaka':'Takṣaka तक्षक', 'Sesha':'Śeṣa Shesha शेष',
 'Krishna':'Kṛṣṇa कृष्ण', 'Dhritarashtra':'Dhṛtarāṣṭra धृतराष्ट्र'}
INDEX={fold(form):label for label,forms in LABELS.items() for form in [label,*forms.split()]}

def resolve(term):
    return INDEX.get(fold(term.strip()))
