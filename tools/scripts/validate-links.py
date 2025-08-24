#!/usr/bin/env python3
"""
Link validation script for Project Saket.
Validates all internal references and reports broken links.
"""

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Set
from utils import SaketUtils

class LinkValidator:
    """Validates all internal links in the project."""
    
    def __init__(self, root_path: str = None):
        self.utils = SaketUtils(root_path)
        self.errors = []
        self.warnings = []
    
    def validate_all_links(self) -> bool:
        """Validate all links in the project. Returns True if all links are valid."""
        print("🔍 Validating all links in Project Saket...")
        
        # Collect all valid IDs
        valid_ids = self.utils.collect_all_ids()
        print(f"Found {len(valid_ids['stories'])} stories, {len(valid_ids['characters'])} characters, "
              f"{len(valid_ids['places'])} places, {len(valid_ids['concepts'])} concepts")
        
        # Validate story files
        self._validate_story_links(valid_ids)
        
        # Validate character files
        self._validate_character_links(valid_ids)
        
        # Validate place files
        self._validate_place_links(valid_ids)
        
        # Check for duplicate IDs
        self._check_duplicate_ids()
        
        # Report results
        return self._report_results()
    
    def _validate_story_links(self, valid_ids: Dict[str, Set[str]]):
        """Validate links in story files."""
        print("📚 Validating story files...")
        
        for file_path in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            # Check required fields
            if 'id' not in metadata:
                self.errors.append(f"Missing ID in {file_path}")
                continue
            
            if 'title' not in metadata:
                self.warnings.append(f"Missing title in {file_path}")
            
            # Validate character references
            if 'characters' in metadata:
                for char_ref in metadata['characters']:
                    if isinstance(char_ref, dict):
                        char_id = char_ref.get('id')
                        if char_id and char_id not in valid_ids['characters']:
                            self.errors.append(f"Broken character reference '{char_id}' in {file_path}")
                    elif isinstance(char_ref, str):
                        if char_ref not in valid_ids['characters']:
                            self.errors.append(f"Broken character reference '{char_ref}' in {file_path}")
            
            # Validate place references
            if 'places' in metadata:
                for place_ref in metadata['places']:
                    if isinstance(place_ref, dict):
                        place_id = place_ref.get('id')
                        if place_id and place_id not in valid_ids['places']:
                            self.errors.append(f"Broken place reference '{place_id}' in {file_path}")
                    elif isinstance(place_ref, str):
                        if place_ref not in valid_ids['places']:
                            self.errors.append(f"Broken place reference '{place_ref}' in {file_path}")
            
            # Validate story references
            if 'related_stories' in metadata:
                for story_ref in metadata['related_stories']:
                    if isinstance(story_ref, dict):
                        story_id = story_ref.get('id')
                        if story_id and story_id not in valid_ids['stories']:
                            self.errors.append(f"Broken story reference '{story_id}' in {file_path}")
                    elif isinstance(story_ref, str):
                        if story_ref not in valid_ids['stories']:
                            self.errors.append(f"Broken story reference '{story_ref}' in {file_path}")
            
            # Check for inline links in content
            self._validate_inline_links(content, file_path, valid_ids)
    
    def _validate_character_links(self, valid_ids: Dict[str, Set[str]]):
        """Validate links in character files."""
        print("👥 Validating character files...")
        
        for file_path in self.utils.get_character_files():
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            if 'id' not in metadata:
                self.errors.append(f"Missing ID in {file_path}")
                continue
            
            # Validate family references
            if 'family' in metadata:
                family = metadata['family']
                for relation, person in family.items():
                    if isinstance(person, str):
                        if person not in valid_ids['characters']:
                            self.errors.append(f"Broken family reference '{person}' ({relation}) in {file_path}")
                    elif isinstance(person, list):
                        for p in person:
                            if p not in valid_ids['characters']:
                                self.errors.append(f"Broken family reference '{p}' ({relation}) in {file_path}")
            
            # Validate appears_in_stories (usually auto-generated, but check if present)
            if 'appears_in_stories' in metadata:
                for story_ref in metadata['appears_in_stories']:
                    if isinstance(story_ref, dict):
                        story_id = story_ref.get('id')
                        if story_id and story_id not in valid_ids['stories']:
                            self.warnings.append(f"Orphaned story reference '{story_id}' in {file_path}")
            
            self._validate_inline_links(content, file_path, valid_ids)
    
    def _validate_place_links(self, valid_ids: Dict[str, Set[str]]):
        """Validate links in place files."""
        print("🏛️ Validating place files...")
        
        for file_path in self.utils.get_place_files():
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            if 'id' not in metadata:
                self.errors.append(f"Missing ID in {file_path}")
                continue
            
            self._validate_inline_links(content, file_path, valid_ids)
    
    def _validate_inline_links(self, content: str, file_path: Path, valid_ids: Dict[str, Set[str]]):
        """Validate inline links in content."""
        import re
        
        # Find [[link]] patterns
        link_pattern = r'\[\[([^\]]+)\]\]'
        matches = re.findall(link_pattern, content)
        
        for match in matches:
            # Clean up the link
            link_id = match.strip()
            
            # Check if it's a valid reference
            found = False
            for category in valid_ids:
                if link_id in valid_ids[category]:
                    found = True
                    break
            
            if not found:
                self.errors.append(f"Broken inline link '[[{link_id}]]' in {file_path}")
    
    def _check_duplicate_ids(self):
        """Check for duplicate IDs across all files."""
        print("🔄 Checking for duplicate IDs...")
        
        all_files = (self.utils.get_story_files() + self.utils.get_character_files() + 
                    self.utils.get_place_files())
        
        id_to_files = {}
        
        for file_path in all_files:
            metadata, _ = self.utils.extract_frontmatter(file_path)
            if 'id' in metadata:
                file_id = metadata['id']
                if file_id in id_to_files:
                    id_to_files[file_id].append(file_path)
                else:
                    id_to_files[file_id] = [file_path]
        
        for file_id, files in id_to_files.items():
            if len(files) > 1:
                self.errors.append(f"Duplicate ID '{file_id}' found in: {', '.join(str(f) for f in files)}")
    
    def _report_results(self) -> bool:
        """Report validation results."""
        print("\n" + "="*60)
        print("VALIDATION RESULTS")
        print("="*60)
        
        if self.errors:
            print(f"\n❌ ERRORS ({len(self.errors)}):")
            for error in self.errors:
                print(f"  • {error}")
        
        if self.warnings:
            print(f"\n⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  • {warning}")
        
        if not self.errors and not self.warnings:
            print("\n✅ All links are valid! No issues found.")
        elif not self.errors:
            print(f"\n✅ No critical errors found. {len(self.warnings)} warnings to review.")
        else:
            print(f"\n❌ Validation failed with {len(self.errors)} errors and {len(self.warnings)} warnings.")
        
        return len(self.errors) == 0
    
    def validate_single_file(self, file_path: Path) -> bool:
        """Validate links in a single file."""
        valid_ids = self.utils.collect_all_ids()
        
        if not file_path.exists():
            self.errors.append(f"File does not exist: {file_path}")
            return False
        
        metadata, content = self.utils.extract_frontmatter(file_path)
        
        # Determine file type and validate accordingly
        if self.utils.stories_path in file_path.parents:
            self._validate_story_links_single(file_path, metadata, content, valid_ids)
        elif self.utils.characters_path in file_path.parents:
            self._validate_character_links_single(file_path, metadata, content, valid_ids)
        elif self.utils.places_path in file_path.parents:
            self._validate_place_links_single(file_path, metadata, content, valid_ids)
        
        return len(self.errors) == 0
    
    def _validate_story_links_single(self, file_path: Path, metadata: dict, content: str, valid_ids: dict):
        """Validate a single story file."""
        # Same validation logic as _validate_story_links but for single file
        if 'characters' in metadata:
            for char_ref in metadata['characters']:
                if isinstance(char_ref, dict):
                    char_id = char_ref.get('id')
                    if char_id and char_id not in valid_ids['characters']:
                        self.errors.append(f"Broken character reference '{char_id}' in {file_path}")
        
        self._validate_inline_links(content, file_path, valid_ids)
    
    def _validate_character_links_single(self, file_path: Path, metadata: dict, content: str, valid_ids: dict):
        """Validate a single character file."""
        if 'family' in metadata:
            family = metadata['family']
            for relation, person in family.items():
                if isinstance(person, str):
                    if person not in valid_ids['characters']:
                        self.errors.append(f"Broken family reference '{person}' ({relation}) in {file_path}")
        
        self._validate_inline_links(content, file_path, valid_ids)
    
    def _validate_place_links_single(self, file_path: Path, metadata: dict, content: str, valid_ids: dict):
        """Validate a single place file."""
        self._validate_inline_links(content, file_path, valid_ids)

def main():
    parser = argparse.ArgumentParser(description="Validate links in Project Saket")
    parser.add_argument("--root", "-r", help="Root directory of the project", default=".")
    parser.add_argument("--file", "-f", help="Validate a single file", type=str)
    parser.add_argument("--quiet", "-q", help="Quiet mode (only show errors)", action="store_true")
    
    args = parser.parse_args()
    
    validator = LinkValidator(args.root)
    
    if args.file:
        file_path = Path(args.file)
        success = validator.validate_single_file(file_path)
    else:
        success = validator.validate_all_links()
    
    if not success:
        sys.exit(1)
    
    print("\n✨ Link validation completed successfully!")

if __name__ == "__main__":
    main()
