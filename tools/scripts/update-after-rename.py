#!/usr/bin/env python3
"""
Link update script for Project Saket.
Updates all references when file IDs are renamed or moved.
"""

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Set
from utils import SaketUtils

class LinkUpdater:
    """Updates links when IDs change or files are moved."""
    
    def __init__(self, root_path: str = None):
        self.utils = SaketUtils(root_path)
        self.updated_files = []
    
    def update_id_references(self, old_id: str, new_id: str, entity_type: str = None) -> bool:
        """Update all references when an ID changes."""
        print(f"🔄 Updating all references from '{old_id}' to '{new_id}'...")
        
        if entity_type:
            print(f"   Entity type: {entity_type}")
        
        # Update references in all markdown files
        all_files = (self.utils.get_story_files() + self.utils.get_character_files() + 
                    self.utils.get_place_files())
        
        for file_path in all_files:
            if self._update_file_references(file_path, old_id, new_id, entity_type):
                self.updated_files.append(file_path)
        
        print(f"\n✅ Updated {len(self.updated_files)} files")
        for file_path in self.updated_files:
            print(f"  • {file_path}")
        
        return True
    
    def _update_file_references(self, file_path: Path, old_id: str, new_id: str, entity_type: str = None) -> bool:
        """Update references in a single file."""
        metadata, content = self.utils.extract_frontmatter(file_path)
        
        updated = False
        
        # Update character references
        if entity_type in [None, 'character'] and 'characters' in metadata:
            for i, char_ref in enumerate(metadata['characters']):
                if isinstance(char_ref, dict):
                    if char_ref.get('id') == old_id:
                        metadata['characters'][i]['id'] = new_id
                        updated = True
                elif isinstance(char_ref, str) and char_ref == old_id:
                    metadata['characters'][i] = new_id
                    updated = True
        
        # Update place references
        if entity_type in [None, 'place'] and 'places' in metadata:
            for i, place_ref in enumerate(metadata['places']):
                if isinstance(place_ref, dict):
                    if place_ref.get('id') == old_id:
                        metadata['places'][i]['id'] = new_id
                        updated = True
                elif isinstance(place_ref, str) and place_ref == old_id:
                    metadata['places'][i] = new_id
                    updated = True
        
        # Update story references
        if entity_type in [None, 'story'] and 'related_stories' in metadata:
            for i, story_ref in enumerate(metadata['related_stories']):
                if isinstance(story_ref, dict):
                    if story_ref.get('id') == old_id:
                        metadata['related_stories'][i]['id'] = new_id
                        updated = True
                elif isinstance(story_ref, str) and story_ref == old_id:
                    metadata['related_stories'][i] = new_id
                    updated = True
        
        # Update family references (in character files)
        if entity_type in [None, 'character'] and 'family' in metadata:
            family = metadata['family']
            for relation, person in family.items():
                if isinstance(person, str) and person == old_id:
                    family[relation] = new_id
                    updated = True
                elif isinstance(person, list):
                    for j, p in enumerate(person):
                        if p == old_id:
                            person[j] = new_id
                            updated = True
        
        # Update backlink references
        if 'appears_in_stories' in metadata:
            for i, appearance in enumerate(metadata['appears_in_stories']):
                if isinstance(appearance, dict) and appearance.get('id') == old_id:
                    metadata['appears_in_stories'][i]['id'] = new_id
                    updated = True
        
        if 'featured_in_stories' in metadata:
            for i, feature in enumerate(metadata['featured_in_stories']):
                if isinstance(feature, dict) and feature.get('id') == old_id:
                    metadata['featured_in_stories'][i]['id'] = new_id
                    updated = True
        
        # Update inline links in content
        content_updated, new_content = self._update_inline_links(content, old_id, new_id)
        if content_updated:
            content = new_content
            updated = True
        
        # Write updated file if changes were made
        if updated:
            # Create backup first
            self.utils.backup_file(file_path)
            
            # Update timestamp
            metadata['last_modified'] = self.utils.get_timestamp()
            
            # Write file
            self.utils.write_file_with_frontmatter(file_path, metadata, content)
            
            return True
        
        return False
    
    def _update_inline_links(self, content: str, old_id: str, new_id: str) -> tuple:
        """Update inline [[link]] references in content."""
        import re
        
        # Pattern to match [[old_id]] links
        pattern = r'\[\[' + re.escape(old_id) + r'\]\]'
        replacement = f'[[{new_id}]]'
        
        new_content = re.sub(pattern, replacement, content)
        
        return content != new_content, new_content
    
    def bulk_update_from_mapping(self, mapping_file: Path) -> bool:
        """Update multiple ID mappings from a file."""
        print(f"📋 Processing bulk updates from {mapping_file}...")
        
        try:
            import yaml
            with open(mapping_file, 'r', encoding='utf-8') as f:
                mappings = yaml.safe_load(f)
        except Exception as e:
            print(f"❌ Error reading mapping file: {e}")
            return False
        
        total_updated = 0
        
        for mapping in mappings.get('mappings', []):
            old_id = mapping.get('old_id')
            new_id = mapping.get('new_id')
            entity_type = mapping.get('type')
            
            if not old_id or not new_id:
                print(f"⚠️ Skipping invalid mapping: {mapping}")
                continue
            
            print(f"\n🔄 Updating {old_id} → {new_id}")
            self.updated_files = []  # Reset for each mapping
            
            if self.update_id_references(old_id, new_id, entity_type):
                total_updated += len(self.updated_files)
        
        print(f"\n✅ Bulk update completed. {total_updated} total file updates.")
        return True
    
    def validate_id_change(self, old_id: str, new_id: str, entity_type: str = None) -> bool:
        """Validate that an ID change is safe to perform."""
        print(f"🔍 Validating ID change: {old_id} → {new_id}")
        
        # Check if old_id exists
        old_file = self.utils.find_file_by_id(old_id, entity_type)
        if not old_file:
            print(f"❌ Old ID '{old_id}' not found")
            return False
        
        # Check if new_id already exists
        new_file = self.utils.find_file_by_id(new_id, entity_type)
        if new_file:
            print(f"❌ New ID '{new_id}' already exists in {new_file}")
            return False
        
        # Check how many references would be updated
        all_files = (self.utils.get_story_files() + self.utils.get_character_files() + 
                    self.utils.get_place_files())
        
        reference_count = 0
        for file_path in all_files:
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            # Count references in metadata
            if self._count_references_in_metadata(metadata, old_id):
                reference_count += 1
            
            # Count references in content
            import re
            pattern = r'\[\[' + re.escape(old_id) + r'\]\]'
            if re.search(pattern, content):
                reference_count += 1
        
        print(f"✅ Validation passed. {reference_count} references would be updated.")
        return True
    
    def _count_references_in_metadata(self, metadata: dict, target_id: str) -> bool:
        """Count references to an ID in metadata."""
        # Check various fields that might contain the ID
        fields_to_check = ['characters', 'places', 'related_stories', 'appears_in_stories', 'featured_in_stories']
        
        for field in fields_to_check:
            if field in metadata:
                for item in metadata[field]:
                    if isinstance(item, dict):
                        if item.get('id') == target_id:
                            return True
                    elif isinstance(item, str) and item == target_id:
                        return True
        
        # Check family references
        if 'family' in metadata:
            family = metadata['family']
            for relation, person in family.items():
                if isinstance(person, str) and person == target_id:
                    return True
                elif isinstance(person, list) and target_id in person:
                    return True
        
        return False
    
    def find_orphaned_references(self) -> Dict[str, List[str]]:
        """Find references to IDs that don't exist."""
        print("🔍 Searching for orphaned references...")
        
        valid_ids = self.utils.collect_all_ids()
        orphaned = {
            'characters': [],
            'places': [],
            'stories': [],
            'concepts': []
        }
        
        all_files = (self.utils.get_story_files() + self.utils.get_character_files() + 
                    self.utils.get_place_files())
        
        for file_path in all_files:
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            # Check character references
            if 'characters' in metadata:
                for char_ref in metadata['characters']:
                    char_id = char_ref.get('id') if isinstance(char_ref, dict) else char_ref
                    if char_id and char_id not in valid_ids['characters']:
                        orphaned['characters'].append(f"{char_id} in {file_path}")
            
            # Check place references
            if 'places' in metadata:
                for place_ref in metadata['places']:
                    place_id = place_ref.get('id') if isinstance(place_ref, dict) else place_ref
                    if place_id and place_id not in valid_ids['places']:
                        orphaned['places'].append(f"{place_id} in {file_path}")
            
            # Check story references
            if 'related_stories' in metadata:
                for story_ref in metadata['related_stories']:
                    story_id = story_ref.get('id') if isinstance(story_ref, dict) else story_ref
                    if story_id and story_id not in valid_ids['stories']:
                        orphaned['stories'].append(f"{story_id} in {file_path}")
        
        return orphaned

def main():
    parser = argparse.ArgumentParser(description="Update links in Project Saket")
    parser.add_argument("--root", "-r", help="Root directory of the project", default=".")
    parser.add_argument("--old-id", help="Old ID to replace")
    parser.add_argument("--new-id", help="New ID to use")
    parser.add_argument("--type", "-t", help="Entity type", choices=['character', 'place', 'story'])
    parser.add_argument("--mapping-file", "-m", help="YAML file with bulk ID mappings")
    parser.add_argument("--validate", "-v", help="Validate ID change without making it", action="store_true")
    parser.add_argument("--find-orphaned", "-o", help="Find orphaned references", action="store_true")
    
    args = parser.parse_args()
    
    updater = LinkUpdater(args.root)
    
    if args.find_orphaned:
        orphaned = updater.find_orphaned_references()
        print("\n📋 Orphaned References:")
        for category, refs in orphaned.items():
            if refs:
                print(f"\n{category.title()}:")
                for ref in refs:
                    print(f"  • {ref}")
        
    elif args.mapping_file:
        mapping_path = Path(args.mapping_file)
        if not mapping_path.exists():
            print(f"❌ Mapping file {mapping_path} does not exist")
            sys.exit(1)
        updater.bulk_update_from_mapping(mapping_path)
        
    elif args.old_id and args.new_id:
        if args.validate:
            if updater.validate_id_change(args.old_id, args.new_id, args.type):
                print("✅ ID change validation passed")
            else:
                print("❌ ID change validation failed")
                sys.exit(1)
        else:
            if updater.validate_id_change(args.old_id, args.new_id, args.type):
                updater.update_id_references(args.old_id, args.new_id, args.type)
            else:
                print("❌ Validation failed. Aborting update.")
                sys.exit(1)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
