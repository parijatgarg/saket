# Project Saket - Directory Structure

## Proposed Directory Organization

```
├── README.md
├── CONTRIBUTING.md
├── LICENSE.md
├── DIRECTORY_STRUCTURE.md
│
├── stories/
│   ├── epics/
│   │   ├── ramayana/
│   │   │   ├── bala-kanda/
│   │   │   ├── ayodhya-kanda/
│   │   │   ├── aranya-kanda/
│   │   │   ├── kishkindha-kanda/
│   │   │   ├── sundara-kanda/
│   │   │   ├── yuddha-kanda/
│   │   │   └── uttara-kanda/
│   │   ├── mahabharata/
│   │   │   ├── adi-parva/
│   │   │   ├── sabha-parva/
│   │   │   ├── vana-parva/
│   │   │   ├── virata-parva/
│   │   │   ├── udyoga-parva/
│   │   │   ├── bhishma-parva/
│   │   │   ├── drona-parva/
│   │   │   ├── karna-parva/
│   │   │   ├── shalya-parva/
│   │   │   ├── sauptika-parva/
│   │   │   ├── stri-parva/
│   │   │   ├── shanti-parva/
│   │   │   ├── anushasana-parva/
│   │   │   ├── ashvamedhika-parva/
│   │   │   ├── ashramavasika-parva/
│   │   │   ├── mausala-parva/
│   │   │   ├── mahaprasthanika-parva/
│   │   │   └── svargarohana-parva/
│   │   └── other-epics/
│   │
│   ├── puranas/
│   │   ├── vishnu-purana/
│   │   ├── shiva-purana/
│   │   ├── devi-purana/
│   │   ├── bhagavata-purana/
│   │   ├── matsya-purana/
│   │   ├── kurma-purana/
│   │   ├── varaha-purana/
│   │   ├── vamana-purana/
│   │   ├── narada-purana/
│   │   ├── garuda-purana/
│   │   ├── agni-purana/
│   │   ├── bhavishya-purana/
│   │   ├── brahma-purana/
│   │   ├── brahmanda-purana/
│   │   ├── brahmavaivarta-purana/
│   │   ├── markandeya-purana/
│   │   ├── padma-purana/
│   │   └── skanda-purana/
│   │
│   ├── regional-folklore/
│   │   ├── north-indian/
│   │   ├── south-indian/
│   │   ├── east-indian/
│   │   ├── west-indian/
│   │   ├── central-indian/
│   │   └── tribal-traditions/
│   │
│   ├── devotional-stories/
│   │   ├── krishna-leela/
│   │   ├── rama-stories/
│   │   ├── shiva-stories/
│   │   ├── devi-stories/
│   │   ├── ganesha-stories/
│   │   ├── hanuman-stories/
│   │   └── saints-stories/
│   │
│   └── miscellaneous/
│       ├── creation-myths/
│       ├── cosmic-stories/
│       ├── moral-tales/
│       └── uncategorized/
│
├── characters/
│   ├── deities/
│   │   ├── primary-deities/
│   │   │   ├── brahma.md
│   │   │   ├── vishnu.md
│   │   │   ├── shiva.md
│   │   │   ├── devi-durga.md
│   │   │   ├── lakshmi.md
│   │   │   ├── saraswati.md
│   │   │   └── ...
│   │   ├── avatars/
│   │   │   ├── vishnu-avatars/
│   │   │   │   ├── rama.md
│   │   │   │   ├── krishna.md
│   │   │   │   ├── narasimha.md
│   │   │   │   └── ...
│   │   │   └── other-avatars/
│   │   └── other-deities/
│   │       ├── ganesha.md
│   │       ├── hanuman.md
│   │       ├── kartikeya.md
│   │       └── ...
│   │
│   ├── humans/
│   │   ├── kings-queens/
│   │   ├── sages-rishis/
│   │   ├── warriors/
│   │   ├── devotees/
│   │   └── common-people/
│   │
│   ├── demons-asuras/
│   │   ├── major-asuras/
│   │   ├── rakshasas/
│   │   └── other-antagonists/
│   │
│   └── mythical-beings/
│       ├── gandharvas/
│       ├── apsaras/
│       ├── nagas/
│       ├── kinnaras/
│       └── yakshas/
│
├── places/
│   ├── sacred-cities/
│   ├── mountains/
│   ├── rivers/
│   ├── forests/
│   ├── cosmic-realms/
│   └── temples/
│
├── concepts/
│   ├── dharma/
│   ├── karma/
│   ├── moksha/
│   ├── yugas/
│   ├── festivals/
│   └── rituals/
│
├── references/
│   ├── sources/
│   ├── timeline/
│   ├── genealogy/
│   └── cross-references/
│
├── media/
│   ├── images/
│   ├── maps/
│   └── diagrams/
│
└── tools/
    ├── scripts/
    ├── templates/
    └── validation/
```

## Directory Structure Rationale

### 1. **stories/** - Main Content Repository
- **epics/**: Major epics like Ramayana and Mahabharata, organized by traditional divisions (kandas/parvas)
- **puranas/**: 18 major Puranas, each with their own subdirectory
- **regional-folklore/**: Stories specific to different regions of India
- **devotional-stories/**: Stories focused on specific deities and their leela
- **miscellaneous/**: Other stories that don't fit the above categories

### 2. **characters/** - Character Profiles & Cross-References
- Organized by character type (deities, humans, demons, mythical beings)
- Each character gets their own markdown file with:
  - Biography/description
  - List of stories they appear in
  - Relationships with other characters
  - Regional variations

### 3. **places/** - Geographical and Mythical Locations
- Sacred geography of Hindu mythology
- Each location file can reference stories that take place there

### 4. **concepts/** - Philosophical and Cultural Concepts
- Key concepts that appear across multiple stories
- Helps readers understand deeper meanings

### 5. **references/** - Navigation and Research Aids
- **sources/**: Bibliography and source materials
- **timeline/**: Chronological organization of events
- **genealogy/**: Family trees and lineages
- **cross-references/**: Index files linking stories, characters, and places

### 6. **media/** - Visual Assets
- Supporting images, maps, and diagrams

### 7. **tools/** - Project Maintenance
- Scripts for validation, cross-reference generation, etc.

## File Naming Conventions

### Stories
- Use descriptive, hyphenated names: `sita-swayamvara.md`
- Include source/tradition if relevant: `ganga-descent-valmiki.md`

### Characters
- Use standard transliteration: `krishna.md`, `arjuna.md`
- For multiple names: use most common, add aliases in file

### Cross-Referencing Strategy
Each file should include YAML frontmatter for metadata:

```yaml
---
title: "Story Title"
source: "Valmiki Ramayana, Bala Kanda"
characters:
  - rama
  - sita
  - vishwamitra
places:
  - ayodhya
  - mithila
concepts:
  - dharma
  - duty
related_stories:
  - "rama-birth.md"
  - "sita-birth.md"
region: "pan-indian"
language: "english"
---
```

This structure provides:
1. **Scalability**: Easy to add new stories and categories
2. **Cross-referencing**: Clear character and story relationships
3. **Cultural sensitivity**: Respects traditional divisions and sources
4. **Accessibility**: Logical organization for readers and contributors
5. **Maintenance**: Tools and references for project management
