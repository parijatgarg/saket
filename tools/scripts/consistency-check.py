#!/usr/bin/env python3
"""
Consistency check script for Project Saket.
Validates data consistency and reports potential issues.
"""

import argparse
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict, Counter
from utils import SaketUtils

class ConsistencyChecker:
    """Checks for data consistency issues across the project."""
    
    def __init__(self, root_path: str = None):
        self.utils = SaketUtils(root_path)
        self.issues = []
        self.warnings = []
        self.stats = {}
    
    def run_all_checks(self) -> bool:
        """Run all consistency checks."""
        print("🔍 Running consistency checks for Project Saket...")
        
        # Basic structure checks
        self._check_required_fields()
        
        # Cross-reference consistency
        self._check_backlink_consistency()
        
        # Naming and format consistency
        self._check_naming_consistency()
        
        # Content quality checks
        self._check_content_quality()
        
        # Generate statistics
        self._generate_statistics()
        
        # Report results
        return self._report_results()
    
    def _check_required_fields(self):
        """Check that required fields are present in all files."""
        print("📋 Checking required fields...")
        
        required_story_fields = ['id', 'title']
        required_character_fields = ['id', 'title']
        required_place_fields = ['id', 'title']
        
        # Check story files
        for file_path in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            for field in required_story_fields:
                if field not in metadata:
                    self.issues.append(f"Missing required field '{field}' in story: {file_path}")
            
            # Check for empty content
            if not content.strip():
                self.warnings.append(f"Empty content in story: {file_path}")
            
            # Check ID format
            if 'id' in metadata:
                if not self._is_valid_id_format(metadata['id']):
                    self.issues.append(f"Invalid ID format '{metadata['id']}' in: {file_path}")
        
        # Check character files
        for file_path in self.utils.get_character_files():
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            for field in required_character_fields:
                if field not in metadata:
                    self.issues.append(f"Missing required field '{field}' in character: {file_path}")
            
            if 'id' in metadata:
                if not self._is_valid_id_format(metadata['id']):
                    self.issues.append(f"Invalid ID format '{metadata['id']}' in: {file_path}")
        
        # Check place files
        for file_path in self.utils.get_place_files():
            metadata, content = self.utils.extract_frontmatter(file_path)
            
            for field in required_place_fields:
                if field not in metadata:
                    self.issues.append(f"Missing required field '{field}' in place: {file_path}")
            
            if 'id' in metadata:
                if not self._is_valid_id_format(metadata['id']):
                    self.issues.append(f"Invalid ID format '{metadata['id']}' in: {file_path}")
    
    def _check_backlink_consistency(self):
        """Check that backlinks are consistent with forward references."""
        print("🔗 Checking backlink consistency...")
        
        # Collect forward references from stories
        story_to_characters = defaultdict(set)
        story_to_places = defaultdict(set)
        
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            story_id = metadata.get('id')
            
            if not story_id:
                continue
            
            # Collect character references
            if 'characters' in metadata:
                for char_ref in metadata['characters']:
                    char_id = char_ref.get('id') if isinstance(char_ref, dict) else char_ref
                    if char_id:
                        story_to_characters[story_id].add(char_id)
            
            # Collect place references
            if 'places' in metadata:
                for place_ref in metadata['places']:
                    place_id = place_ref.get('id') if isinstance(place_ref, dict) else place_ref
                    if place_id:
                        story_to_places[story_id].add(place_id)
        
        # Check character backlinks
        for char_file in self.utils.get_character_files():
            metadata, content = self.utils.extract_frontmatter(char_file)
            char_id = metadata.get('id')
            
            if not char_id:
                continue
            
            # Get stories that should reference this character
            expected_stories = set()
            for story_id, chars in story_to_characters.items():
                if char_id in chars:
                    expected_stories.add(story_id)
            
            # Get stories listed in backlinks
            actual_stories = set()
            if 'appears_in_stories' in metadata:
                for appearance in metadata['appears_in_stories']:
                    if isinstance(appearance, dict):
                        story_id = appearance.get('id')
                        if story_id:
                            actual_stories.add(story_id)
            
            # Compare
            missing_backlinks = expected_stories - actual_stories
            extra_backlinks = actual_stories - expected_stories
            
            if missing_backlinks:
                self.warnings.append(f"Character {char_id} missing backlinks to stories: {missing_backlinks}")
            
            if extra_backlinks:
                self.warnings.append(f"Character {char_id} has extra backlinks to stories: {extra_backlinks}")
        
        # Check place backlinks (similar logic)
        for place_file in self.utils.get_place_files():
            metadata, content = self.utils.extract_frontmatter(place_file)
            place_id = metadata.get('id')
            
            if not place_id:
                continue
            
            expected_stories = set()
            for story_id, places in story_to_places.items():
                if place_id in places:
                    expected_stories.add(story_id)
            
            actual_stories = set()
            if 'featured_in_stories' in metadata:
                for feature in metadata['featured_in_stories']:
                    if isinstance(feature, dict):
                        story_id = feature.get('id')
                        if story_id:
                            actual_stories.add(story_id)
            
            missing_backlinks = expected_stories - actual_stories
            extra_backlinks = actual_stories - expected_stories
            
            if missing_backlinks:
                self.warnings.append(f"Place {place_id} missing backlinks to stories: {missing_backlinks}")
            
            if extra_backlinks:
                self.warnings.append(f"Place {place_id} has extra backlinks to stories: {extra_backlinks}")
    
    def _check_naming_consistency(self):
        """Check for naming and format consistency."""
        print("📝 Checking naming consistency...")
        
        # Check for similar character names that might be duplicates
        character_names = []
        for char_file in self.utils.get_character_files():
            metadata, content = self.utils.extract_frontmatter(char_file)
            if 'title' in metadata:
                character_names.append((metadata['title'], metadata.get('id'), char_file))
        
        # Look for very similar names
        for i, (name1, id1, file1) in enumerate(character_names):
            for name2, id2, file2 in character_names[i+1:]:
                if self._names_similar(name1, name2):
                    self.warnings.append(f"Similar character names: '{name1}' ({id1}) and '{name2}' ({id2})")
        
        # Check filename vs ID consistency
        all_files = (self.utils.get_story_files() + self.utils.get_character_files() + 
                    self.utils.get_place_files())
        
        for file_path in all_files:
            metadata, content = self.utils.extract_frontmatter(file_path)
            if 'id' in metadata:
                file_id = metadata['id']
                filename = file_path.stem  # filename without extension
                
                # Check if filename roughly matches ID
                if not self._filename_matches_id(filename, file_id):
                    self.warnings.append(f"Filename '{filename}' doesn't match ID '{file_id}' in {file_path}")
    
    def _check_content_quality(self):
        """Check content quality issues."""
        print("📖 Checking content quality...")
        
        # Check for very short content
        for story_file in self.utils.get_story_files():
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if content and len(content.strip()) < 100:
                self.warnings.append(f"Very short content in story: {story_file}")
            
            # Check for missing source information
            if 'source' not in metadata or not metadata['source']:
                self.warnings.append(f"Missing source information in story: {story_file}")
            
            # Check for stories without character references
            if 'characters' not in metadata or not metadata['characters']:
                self.warnings.append(f"Story has no character references: {story_file}")
        
        # Check for characters without any story appearances
        for char_file in self.utils.get_character_files():
            metadata, content = self.utils.extract_frontmatter(char_file)
            
            if 'appears_in_stories' not in metadata or not metadata['appears_in_stories']:
                char_id = metadata.get('id', 'unknown')
                self.warnings.append(f"Character '{char_id}' doesn't appear in any stories: {char_file}")
    
    def _generate_statistics(self):
        """Generate project statistics."""
        print("📊 Generating statistics...")
        
        story_files = self.utils.get_story_files()
        char_files = self.utils.get_character_files()
        place_files = self.utils.get_place_files()
        
        self.stats = {
            'total_stories': len(story_files),
            'total_characters': len(char_files),
            'total_places': len(place_files),
            'concepts': set(),
            'sources': Counter(),
            'regions': Counter(),
            'character_types': Counter()
        }
        
        # Analyze stories
        for story_file in story_files:
            metadata, content = self.utils.extract_frontmatter(story_file)
            
            if 'concepts' in metadata:
                self.stats['concepts'].update(metadata['concepts'])
            
            if 'source' in metadata and metadata['source']:
                self.stats['sources'][metadata['source']] += 1
            
            if 'region' in metadata and metadata['region']:
                self.stats['regions'][metadata['region']] += 1
        
        # Analyze characters
        for char_file in char_files:
            metadata, content = self.utils.extract_frontmatter(char_file)
            
            if 'type' in metadata and metadata['type']:
                self.stats['character_types'][metadata['type']] += 1
        
        self.stats['total_concepts'] = len(self.stats['concepts'])
    
    def _is_valid_id_format(self, id_str: str) -> bool:
        """Check if an ID follows the expected format."""
        import re
        # IDs should be lowercase, hyphen-separated, no spaces or special characters
        pattern = r'^[a-z0-9]+(-[a-z0-9]+)*$'
        return bool(re.match(pattern, id_str))
    
    def _names_similar(self, name1: str, name2: str) -> bool:
        """Check if two names are suspiciously similar."""
        # Simple similarity check - could be improved with fuzzy matching
        name1_clean = name1.lower().replace(' ', '').replace('-', '')
        name2_clean = name2.lower().replace(' ', '').replace('-', '')
        
        # Check if one is contained in the other
        if name1_clean in name2_clean or name2_clean in name1_clean:
            return True
        
        # Check edit distance for short names
        if len(name1_clean) <= 6 and len(name2_clean) <= 6:
            return self._edit_distance(name1_clean, name2_clean) <= 1
        
        return False
    
    def _edit_distance(self, s1: str, s2: str) -> int:
        """Calculate edit distance between two strings."""
        if len(s1) < len(s2):
            return self._edit_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def _filename_matches_id(self, filename: str, file_id: str) -> bool:
        """Check if filename roughly matches the ID."""
        # Remove common prefixes/suffixes and normalize
        filename_clean = filename.lower().replace('_', '-')
        id_clean = file_id.lower()
        
        # They should be the same or filename should contain the ID
        return filename_clean == id_clean or id_clean in filename_clean
    
    def _report_results(self) -> bool:
        """Report consistency check results."""
        print("\n" + "="*60)
        print("CONSISTENCY CHECK RESULTS")
        print("="*60)
        
        # Statistics
        print(f"\n📊 PROJECT STATISTICS:")
        print(f"  • Stories: {self.stats['total_stories']}")
        print(f"  • Characters: {self.stats['total_characters']}")
        print(f"  • Places: {self.stats['total_places']}")
        print(f"  • Concepts: {self.stats['total_concepts']}")
        
        if self.stats['sources']:
            print(f"\n📚 TOP SOURCES:")
            for source, count in self.stats['sources'].most_common(5):
                print(f"  • {source}: {count} stories")
        
        if self.stats['regions']:
            print(f"\n🌍 REGIONS:")
            for region, count in self.stats['regions'].most_common():
                print(f"  • {region}: {count} stories")
        
        # Issues
        if self.issues:
            print(f"\n❌ CRITICAL ISSUES ({len(self.issues)}):")
            for issue in self.issues:
                print(f"  • {issue}")
        
        if self.warnings:
            print(f"\n⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  • {warning}")
        
        if not self.issues and not self.warnings:
            print("\n✅ All consistency checks passed! No issues found.")
        elif not self.issues:
            print(f"\n✅ No critical issues found. {len(self.warnings)} warnings to review.")
        else:
            print(f"\n❌ Consistency check failed with {len(self.issues)} critical issues and {len(self.warnings)} warnings.")
        
        return len(self.issues) == 0

def main():
    parser = argparse.ArgumentParser(description="Check consistency in Project Saket")
    parser.add_argument("--root", "-r", help="Root directory of the project", default=".")
    parser.add_argument("--stats-only", "-s", help="Show only statistics", action="store_true")
    
    args = parser.parse_args()
    
    checker = ConsistencyChecker(args.root)
    
    if args.stats_only:
        checker._generate_statistics()
        checker._report_results()
    else:
        success = checker.run_all_checks()
        if not success:
            exit(1)

if __name__ == "__main__":
    main()
