#!/usr/bin/env python3
"""
Backlink generation script for Project Saket.
Automatically updates character and place files with references to stories they appear in.
"""

import argparse
from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict
from utils import SaketUtils

class BacklinkGenerator:
    """Generates and updates backlinks between stories and other entities."""
    
    def __init__(self, root_path: str = None):
        self.utils = SaketUtils(root_path)
        self.updated_files = []
    
    def generate_all_backlinks(self) -> bool:
        """Generate backlinks for all entities."""
        print("🔗 Generating backlinks for Project Saket...")
        
        # Generate character backlinks
        self._generate_character_backlinks()
        
        # Generate place backlinks
        self._generate_place_backlinks()
        
        # Generate story cross-references
        self._generate_story_crossrefs()
        
        print(f"\n✅ Updated {len(self.updated_files)} files with new backlinks")
        for file_path in self.updated_files:
            print(f"  • {file_path}")
        
        return True
    
    def _generate_character_backlinks(self):
        """Generate backlinks from stories to character files."""
        print("👥 Generating character backlinks...")
        
        character_appearances = defaultdict(list)
        
        # Scan all stories for character references
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if 'id' not in metadata:
                continue
                
            story_id = metadata['id']
            story_title = metadata.get('title', story_id)
            
            # Process character references
            if 'characters' in metadata:
                for character in metadata['characters']:
                    if isinstance(character, dict):
                        char_id = character.get('id')
                        role = character.get('role', 'appears')
                    elif isinstance(character, str):
                        char_id = character
                        role = 'appears'
                    else:
                        continue
                    
                    if char_id:
                        character_appearances[char_id].append({
                            'story_id': story_id,
                            'story_title': story_title,
                            'role': role,
                            'file_path': story_file
                        })
        
        # Update character files with appearance information
        for char_id, appearances in character_appearances.items():
            char_file = self.utils.find_file_by_id(char_id, 'character')
            if char_file:
                self._update_character_backlinks(char_file, char_id, appearances)
    
    def _update_character_backlinks(self, char_file: Path, char_id: str, appearances: List[Dict]):
        """Update a character file with story appearances."""
        metadata, content = self.utils.extract_frontmatter(char_file)
        
        # Create or update appears_in_stories
        updated_appearances = []
        for appearance in appearances:
            updated_appearances.append({
                'id': appearance['story_id'],
                'title': appearance['story_title'],
                'role': appearance['role']
            })
        
        # Sort by story title for consistency
        updated_appearances.sort(key=lambda x: x['title'])
        
        # Check if update is needed
        current_appearances = metadata.get('appears_in_stories', [])
        if self._appearances_different(current_appearances, updated_appearances):
            # Create backup
            self.utils.backup_file(char_file)
            
            # Update metadata
            metadata['appears_in_stories'] = updated_appearances
            metadata['last_modified'] = self.utils.get_timestamp()
            
            # Write updated file
            self.utils.write_file_with_frontmatter(char_file, metadata, content)
            self.updated_files.append(char_file)
            
            print(f"  Updated {char_id} with {len(updated_appearances)} story appearances")
    
    def _generate_place_backlinks(self):
        """Generate backlinks from stories to place files."""
        print("🏛️ Generating place backlinks...")
        
        place_appearances = defaultdict(list)
        
        # Scan all stories for place references
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if 'id' not in metadata:
                continue
                
            story_id = metadata['id']
            story_title = metadata.get('title', story_id)
            
            # Process place references
            if 'places' in metadata:
                for place in metadata['places']:
                    if isinstance(place, dict):
                        place_id = place.get('id')
                        significance = place.get('significance', 'mentioned')
                    elif isinstance(place, str):
                        place_id = place
                        significance = 'mentioned'
                    else:
                        continue
                    
                    if place_id:
                        place_appearances[place_id].append({
                            'story_id': story_id,
                            'story_title': story_title,
                            'significance': significance,
                            'file_path': story_file
                        })
        
        # Update place files with appearance information
        for place_id, appearances in place_appearances.items():
            place_file = self.utils.find_file_by_id(place_id, 'place')
            if place_file:
                self._update_place_backlinks(place_file, place_id, appearances)
    
    def _update_place_backlinks(self, place_file: Path, place_id: str, appearances: List[Dict]):
        """Update a place file with story appearances."""
        metadata, content = self.utils.extract_frontmatter(place_file)
        
        # Create or update featured_in_stories
        updated_appearances = []
        for appearance in appearances:
            updated_appearances.append({
                'id': appearance['story_id'],
                'title': appearance['story_title'],
                'significance': appearance['significance']
            })
        
        # Sort by story title for consistency
        updated_appearances.sort(key=lambda x: x['title'])
        
        # Check if update is needed
        current_appearances = metadata.get('featured_in_stories', [])
        if self._appearances_different(current_appearances, updated_appearances):
            # Create backup
            self.utils.backup_file(place_file)
            
            # Update metadata
            metadata['featured_in_stories'] = updated_appearances
            metadata['last_modified'] = self.utils.get_timestamp()
            
            # Write updated file
            self.utils.write_file_with_frontmatter(place_file, metadata, content)
            self.updated_files.append(place_file)
            
            print(f"  Updated {place_id} with {len(updated_appearances)} story features")
    
    def _generate_story_crossrefs(self):
        """Generate bidirectional story cross-references."""
        print("📚 Generating story cross-references...")
        
        story_relationships = defaultdict(list)
        
        # Collect all story relationships
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if 'id' not in metadata:
                continue
                
            story_id = metadata['id']
            
            # Process related stories
            if 'related_stories' in metadata:
                for related in metadata['related_stories']:
                    if isinstance(related, dict):
                        related_id = related.get('id')
                        relationship = related.get('relationship', 'related')
                    elif isinstance(related, str):
                        related_id = related
                        relationship = 'related'
                    else:
                        continue
                    
                    if related_id:
                        # Add forward relationship
                        story_relationships[story_id].append({
                            'target_id': related_id,
                            'relationship': relationship
                        })
                        
                        # Add reverse relationship
                        reverse_relationship = self._get_reverse_relationship(relationship)
                        story_relationships[related_id].append({
                            'target_id': story_id,
                            'relationship': reverse_relationship
                        })
        
        # Note: For now, we don't automatically update story cross-references
        # as they might be manually curated. This could be enabled as an option.
        print(f"  Found {len(story_relationships)} stories with relationships")
    
    def _get_reverse_relationship(self, relationship: str) -> str:
        """Get the reverse relationship type."""
        reverse_map = {
            'prequel': 'sequel',
            'sequel': 'prequel',
            'parallel': 'parallel',
            'continuation': 'precedes',
            'precedes': 'continuation',
            'related': 'related'
        }
        return reverse_map.get(relationship, 'related')
    
    def _appearances_different(self, current: List, updated: List) -> bool:
        """Check if the appearances list has changed."""
        if len(current) != len(updated):
            return True
        
        # Convert to comparable format
        current_set = set()
        updated_set = set()
        
        for item in current:
            if isinstance(item, dict):
                key = (item.get('id', ''), item.get('role', ''), item.get('significance', ''))
                current_set.add(key)
        
        for item in updated:
            if isinstance(item, dict):
                key = (item.get('id', ''), item.get('role', ''), item.get('significance', ''))
                updated_set.add(key)
        
        return current_set != updated_set
    
    def update_single_entity(self, entity_id: str, entity_type: str = None):
        """Update backlinks for a single entity."""
        if entity_type == 'character' or entity_type is None:
            # Find character file and update its backlinks
            char_file = self.utils.find_file_by_id(entity_id, 'character')
            if char_file:
                self._update_single_character(entity_id, char_file)
        
        if entity_type == 'place' or entity_type is None:
            # Find place file and update its backlinks
            place_file = self.utils.find_file_by_id(entity_id, 'place')
            if place_file:
                self._update_single_place(entity_id, place_file)
    
    def _update_single_character(self, char_id: str, char_file: Path):
        """Update backlinks for a single character."""
        appearances = []
        
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if 'characters' in metadata:
                for character in metadata['characters']:
                    check_id = character.get('id') if isinstance(character, dict) else character
                    if check_id == char_id:
                        appearances.append({
                            'story_id': metadata.get('id'),
                            'story_title': metadata.get('title', metadata.get('id', '')),
                            'role': character.get('role', 'appears') if isinstance(character, dict) else 'appears'
                        })
        
        if appearances:
            self._update_character_backlinks(char_file, char_id, appearances)
    
    def _update_single_place(self, place_id: str, place_file: Path):
        """Update backlinks for a single place."""
        appearances = []
        
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if 'places' in metadata:
                for place in metadata['places']:
                    check_id = place.get('id') if isinstance(place, dict) else place
                    if check_id == place_id:
                        appearances.append({
                            'story_id': metadata.get('id'),
                            'story_title': metadata.get('title', metadata.get('id', '')),
                            'significance': place.get('significance', 'mentioned') if isinstance(place, dict) else 'mentioned'
                        })
        
        if appearances:
            self._update_place_backlinks(place_file, place_id, appearances)

def main():
    parser = argparse.ArgumentParser(description="Generate backlinks in Project Saket")
    parser.add_argument("--root", "-r", help="Root directory of the project", default=".")
    parser.add_argument("--entity", "-e", help="Update backlinks for a specific entity ID")
    parser.add_argument("--type", "-t", help="Entity type (character, place)", choices=['character', 'place'])
    parser.add_argument("--dry-run", "-d", help="Show what would be updated without making changes", action="store_true")
    
    args = parser.parse_args()
    
    generator = BacklinkGenerator(args.root)
    
    if args.entity:
        generator.update_single_entity(args.entity, args.type)
    else:
        generator.generate_all_backlinks()

if __name__ == "__main__":
    main()
