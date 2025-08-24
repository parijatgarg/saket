#!/usr/bin/env python3
"""
Concept index generation script for Project Saket.
Automatically creates and updates index pages for concepts/hashtags.
"""

import argparse
from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict
from utils import SaketUtils

class ConceptIndexGenerator:
    """Generates index pages for concepts found across all content."""
    
    def __init__(self, root_path: str = None):
        self.utils = SaketUtils(root_path)
        self.concept_definitions = self.utils.load_config('concept-definitions')
        self.generated_files = []
    
    def generate_all_concept_indices(self) -> bool:
        """Generate index pages for all concepts."""
        print("🏷️ Generating concept index pages for Project Saket...")
        
        # Collect all concept usage
        concept_data = self._collect_concept_usage()
        
        # Generate index pages
        for concept, data in concept_data.items():
            self._generate_concept_page(concept, data)
        
        # Generate master concept index
        self._generate_master_concept_index(concept_data)
        
        print(f"\n✅ Generated {len(self.generated_files)} concept index pages")
        for file_path in self.generated_files:
            print(f"  • {file_path}")
        
        return True
    
    def _collect_concept_usage(self) -> Dict:
        """Collect all concept usage across stories, characters, and places."""
        print("📊 Collecting concept usage...")
        
        concept_data = defaultdict(lambda: {
            'stories': [],
            'characters': [],
            'places': [],
            'definition': None,
            'aliases': [],
            'related_concepts': []
        })
        
        # Collect from stories
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if 'concepts' in metadata:
                for concept in metadata['concepts']:
                    concept_data[concept]['stories'].append({
                        'id': metadata.get('id'),
                        'title': metadata.get('title', metadata.get('id', '')),
                        'file_path': story_file,
                        'source': metadata.get('source', ''),
                        'region': metadata.get('region', '')
                    })
        
        # Collect from characters
        for char_file in self.utils.get_character_files():
            metadata, content = self.utils.extract_frontmatter(char_file)
            
            if 'associated_concepts' in metadata:
                for concept in metadata['associated_concepts']:
                    concept_data[concept]['characters'].append({
                        'id': metadata.get('id'),
                        'name': metadata.get('title', metadata.get('id', '')),
                        'file_path': char_file,
                        'type': metadata.get('type', ''),
                        'significance': 'associated'
                    })
            
            # Also check regular concepts field
            if 'concepts' in metadata:
                for concept in metadata['concepts']:
                    concept_data[concept]['characters'].append({
                        'id': metadata.get('id'),
                        'name': metadata.get('title', metadata.get('id', '')),
                        'file_path': char_file,
                        'type': metadata.get('type', ''),
                        'significance': 'embodies'
                    })
        
        # Collect from places
        for place_file in self.utils.get_place_files():
            metadata, content = self.utils.extract_frontmatter(place_file)
            
            if 'concepts' in metadata:
                for concept in metadata['concepts']:
                    concept_data[concept]['places'].append({
                        'id': metadata.get('id'),
                        'name': metadata.get('title', metadata.get('id', '')),
                        'file_path': place_file,
                        'significance': metadata.get('significance', 'represents')
                    })
        
        # Add definitions from config
        for concept in concept_data:
            if concept in self.concept_definitions:
                definition_data = self.concept_definitions[concept]
                concept_data[concept]['definition'] = definition_data.get('definition', '')
                concept_data[concept]['aliases'] = definition_data.get('aliases', [])
                concept_data[concept]['related_concepts'] = definition_data.get('related', [])
        
        print(f"  Found {len(concept_data)} unique concepts")
        return dict(concept_data)
    
    def _generate_concept_page(self, concept: str, data: Dict):
        """Generate an index page for a specific concept."""
        concept_dir = self.utils.concepts_path / concept
        self.utils.ensure_directory_exists(concept_dir)
        
        index_file = concept_dir / "index.md"
        
        # Create metadata
        metadata = {
            'title': f"{concept.title()} - Concept Index",
            'id': f"concept-{concept}",
            'type': 'concept-index',
            'concept': concept,
            'auto_generated': True,
            'last_updated': self.utils.get_timestamp(),
            'stories_count': len(data['stories']),
            'characters_count': len(data['characters']),
            'places_count': len(data['places'])
        }
        
        if data['aliases']:
            metadata['aliases'] = data['aliases']
        
        # Generate content
        content = self._generate_concept_content(concept, data)
        
        # Write file
        self.utils.write_file_with_frontmatter(index_file, metadata, content)
        self.generated_files.append(index_file)
        
        print(f"  Generated index for '{concept}' ({len(data['stories'])} stories, "
              f"{len(data['characters'])} characters, {len(data['places'])} places)")
    
    def _generate_concept_content(self, concept: str, data: Dict) -> str:
        """Generate the content for a concept index page."""
        content = [f"# {concept.title()}"]
        
        # Add aliases if available
        if data['aliases']:
            aliases_str = ", ".join(data['aliases'])
            content.append(f"\n**Also known as:** {aliases_str}")
        
        # Add definition if available
        if data['definition']:
            content.append(f"\n## Definition\n\n{data['definition']}")
        else:
            content.append(f"\n## Definition\n\n*[Definition for {concept} needs to be added to concept-definitions.yaml]*")
        
        # Stories section
        if data['stories']:
            content.append(f"\n## Stories Featuring This Concept ({len(data['stories'])})")
            
            # Group stories by source/tradition
            stories_by_source = defaultdict(list)
            for story in data['stories']:
                source = story['source'] or 'Unknown Source'
                stories_by_source[source].append(story)
            
            for source, stories in sorted(stories_by_source.items()):
                if len(stories_by_source) > 1:
                    content.append(f"\n### {source}")
                
                for story in sorted(stories, key=lambda s: s['title']):
                    relative_path = self.utils.get_relative_path(
                        self.utils.concepts_path / concept / "index.md",
                        story['file_path']
                    )
                    content.append(f"- [{story['title']}]({relative_path})")
                    if story['region']:
                        content.append(f"  - *Region: {story['region']}*")
        
        # Characters section
        if data['characters']:
            content.append(f"\n## Characters Associated with {concept.title()} ({len(data['characters'])})")
            
            # Group by significance/type
            chars_by_sig = defaultdict(list)
            for char in data['characters']:
                sig = char['significance']
                chars_by_sig[sig].append(char)
            
            for significance, chars in sorted(chars_by_sig.items()):
                if len(chars_by_sig) > 1:
                    content.append(f"\n### {significance.title()}")
                
                for char in sorted(chars, key=lambda c: c['name']):
                    relative_path = self.utils.get_relative_path(
                        self.utils.concepts_path / concept / "index.md",
                        char['file_path']
                    )
                    content.append(f"- [{char['name']}]({relative_path})")
                    if char['type']:
                        content.append(f"  - *Type: {char['type']}*")
        
        # Places section
        if data['places']:
            content.append(f"\n## Places Connected to {concept.title()} ({len(data['places'])})")
            
            for place in sorted(data['places'], key=lambda p: p['name']):
                relative_path = self.utils.get_relative_path(
                    self.utils.concepts_path / concept / "index.md",
                    place['file_path']
                )
                content.append(f"- [{place['name']}]({relative_path})")
                if place['significance'] != 'represents':
                    content.append(f"  - *{place['significance']}*")
        
        # Related concepts section
        if data['related_concepts']:
            content.append(f"\n## Related Concepts")
            for related in data['related_concepts']:
                related_path = f"../{related}/index.md"
                content.append(f"- [{related.title()}]({related_path})")
        
        # Footer
        content.append(f"\n---")
        content.append(f"\n*This page is automatically generated and updated. Last scan: {self.utils.get_timestamp()}*")
        
        return "\n".join(content)
    
    def _generate_master_concept_index(self, concept_data: Dict):
        """Generate a master index of all concepts."""
        index_file = self.utils.concepts_path / "index.md"
        self.utils.ensure_directory_exists(self.utils.concepts_path)
        
        # Create metadata
        metadata = {
            'title': 'Concepts Index - Project Saket',
            'id': 'concepts-master-index',
            'type': 'master-index',
            'auto_generated': True,
            'last_updated': self.utils.get_timestamp(),
            'total_concepts': len(concept_data)
        }
        
        # Generate content
        content = [
            "# Concepts in Hindu Mythology",
            "",
            "This page provides an index of all philosophical, cultural, and thematic concepts found throughout the stories in Project Saket.",
            "",
            f"**Total Concepts:** {len(concept_data)}",
            "",
            "## All Concepts"
        ]
        
        # Sort concepts alphabetically
        sorted_concepts = sorted(concept_data.items(), key=lambda x: x[0])
        
        for concept, data in sorted_concepts:
            concept_path = f"{concept}/index.md"
            title = concept.title()
            
            # Add aliases to display
            if data['aliases']:
                aliases_str = " (" + ", ".join(data['aliases']) + ")"
            else:
                aliases_str = ""
            
            # Count totals
            total_items = len(data['stories']) + len(data['characters']) + len(data['places'])
            
            content.append(f"- [{title}]({concept_path}){aliases_str}")
            content.append(f"  - {len(data['stories'])} stories, {len(data['characters'])} characters, {len(data['places'])} places")
            
            if data['definition']:
                # Show first sentence of definition
                first_sentence = data['definition'].split('.')[0] + '.'
                content.append(f"  - *{first_sentence}*")
        
        # Add footer
        content.extend([
            "",
            "---",
            "",
            "## About This Index",
            "",
            "This index is automatically generated by scanning all stories, character profiles, and place descriptions for concept tags. Each concept page shows all the content associated with that theme, making it easy to explore related stories and characters.",
            "",
            f"*Last updated: {self.utils.get_timestamp()}*"
        ])
        
        # Write file
        self.utils.write_file_with_frontmatter(index_file, metadata, "\n".join(content))
        self.generated_files.append(index_file)
    
    def generate_single_concept(self, concept: str):
        """Generate index page for a single concept."""
        print(f"🏷️ Generating index for concept: {concept}")
        
        concept_data = self._collect_concept_usage()
        
        if concept in concept_data:
            self._generate_concept_page(concept, concept_data[concept])
            print(f"✅ Generated index for '{concept}'")
        else:
            print(f"❌ Concept '{concept}' not found in any content")
    
    def list_all_concepts(self):
        """List all concepts found in the content."""
        concept_data = self._collect_concept_usage()
        
        print(f"\n📋 Found {len(concept_data)} concepts:")
        for concept, data in sorted(concept_data.items()):
            total = len(data['stories']) + len(data['characters']) + len(data['places'])
            print(f"  • {concept} ({total} references)")

def main():
    parser = argparse.ArgumentParser(description="Generate concept indices for Project Saket")
    parser.add_argument("--root", "-r", help="Root directory of the project", default=".")
    parser.add_argument("--concept", "-c", help="Generate index for a specific concept")
    parser.add_argument("--list", "-l", help="List all concepts found", action="store_true")
    
    args = parser.parse_args()
    
    generator = ConceptIndexGenerator(args.root)
    
    if args.list:
        generator.list_all_concepts()
    elif args.concept:
        generator.generate_single_concept(args.concept)
    else:
        generator.generate_all_concept_indices()

if __name__ == "__main__":
    main()
