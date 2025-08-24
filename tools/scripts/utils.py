#!/usr/bin/env python3
"""
Utility functions for the Saket cross-referencing system.
"""

import os
import yaml
import frontmatter
from pathlib import Path
from typing import Dict, List, Set, Optional, Tuple
import json
from datetime import datetime

class SaketUtils:
    """Utility class for Project Saket cross-referencing operations."""
    
    def __init__(self, root_path: str = None):
        """Initialize with project root path."""
        self.root_path = Path(root_path) if root_path else Path.cwd()
        self.stories_path = self.root_path / "stories"
        self.characters_path = self.root_path / "characters"
        self.places_path = self.root_path / "places"
        self.concepts_path = self.root_path / "concepts"
        
    def get_all_markdown_files(self, directory: Path = None) -> List[Path]:
        """Get all markdown files in a directory recursively."""
        if directory is None:
            directory = self.root_path
        return list(directory.rglob("*.md"))
    
    def get_story_files(self) -> List[Path]:
        """Get all story markdown files."""
        if not self.stories_path.exists():
            return []
        return self.get_all_markdown_files(self.stories_path)
    
    def get_character_files(self) -> List[Path]:
        """Get all character markdown files."""
        if not self.characters_path.exists():
            return []
        return self.get_all_markdown_files(self.characters_path)
    
    def get_place_files(self) -> List[Path]:
        """Get all place markdown files."""
        if not self.places_path.exists():
            return []
        return self.get_all_markdown_files(self.places_path)
    
    def extract_frontmatter(self, file_path: Path) -> Tuple[Dict, str]:
        """Extract YAML frontmatter and content from a markdown file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                post = frontmatter.load(f)
                return post.metadata, post.content
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return {}, ""
    
    def write_file_with_frontmatter(self, file_path: Path, metadata: Dict, content: str):
        """Write a markdown file with YAML frontmatter."""
        try:
            post = frontmatter.Post(content, **metadata)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(frontmatter.dumps(post))
        except Exception as e:
            print(f"Error writing {file_path}: {e}")
    
    def collect_all_ids(self) -> Dict[str, Set[str]]:
        """Collect all valid IDs from all files."""
        ids = {
            'stories': set(),
            'characters': set(),
            'places': set(),
            'concepts': set()
        }
        
        # Collect story IDs
        for file_path in self.get_story_files():
            metadata, _ = self.extract_frontmatter(file_path)
            if 'id' in metadata:
                ids['stories'].add(metadata['id'])
        
        # Collect character IDs
        for file_path in self.get_character_files():
            metadata, _ = self.extract_frontmatter(file_path)
            if 'id' in metadata:
                ids['characters'].add(metadata['id'])
        
        # Collect place IDs
        for file_path in self.get_place_files():
            metadata, _ = self.extract_frontmatter(file_path)
            if 'id' in metadata:
                ids['places'].add(metadata['id'])
        
        # Collect concept IDs from all files
        all_files = (self.get_story_files() + self.get_character_files() + 
                    self.get_place_files())
        for file_path in all_files:
            metadata, _ = self.extract_frontmatter(file_path)
            if 'concepts' in metadata:
                for concept in metadata['concepts']:
                    ids['concepts'].add(concept)
            if 'associated_concepts' in metadata:
                for concept in metadata['associated_concepts']:
                    ids['concepts'].add(concept)
        
        return ids
    
    def find_file_by_id(self, target_id: str, file_type: str = None) -> Optional[Path]:
        """Find a file by its ID."""
        search_paths = []
        
        if file_type == 'story' or file_type is None:
            search_paths.extend(self.get_story_files())
        if file_type == 'character' or file_type is None:
            search_paths.extend(self.get_character_files())
        if file_type == 'place' or file_type is None:
            search_paths.extend(self.get_place_files())
        
        for file_path in search_paths:
            metadata, _ = self.extract_frontmatter(file_path)
            if metadata.get('id') == target_id:
                return file_path
        
        return None
    
    def get_relative_path(self, from_file: Path, to_file: Path) -> str:
        """Get relative path from one file to another."""
        try:
            return os.path.relpath(to_file, from_file.parent)
        except ValueError:
            # If files are on different drives, return absolute path
            return str(to_file)
    
    def ensure_directory_exists(self, directory: Path):
        """Ensure a directory exists, create if it doesn't."""
        directory.mkdir(parents=True, exist_ok=True)
    
    def backup_file(self, file_path: Path):
        """Create a backup of a file before modifying it."""
        backup_path = file_path.with_suffix(f".backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
        try:
            import shutil
            shutil.copy2(file_path, backup_path)
            return backup_path
        except Exception as e:
            print(f"Warning: Could not create backup of {file_path}: {e}")
            return None
    
    def load_config(self, config_name: str) -> Dict:
        """Load configuration from config directory."""
        config_path = self.root_path / "tools" / "config" / f"{config_name}.yaml"
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f) or {}
            except Exception as e:
                print(f"Error loading config {config_name}: {e}")
                return {}
        return {}
    
    def save_config(self, config_name: str, config_data: Dict):
        """Save configuration to config directory."""
        config_path = self.root_path / "tools" / "config" / f"{config_name}.yaml"
        self.ensure_directory_exists(config_path.parent)
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, default_flow_style=False, allow_unicode=True)
        except Exception as e:
            print(f"Error saving config {config_name}: {e}")
    
    def normalize_id(self, text: str) -> str:
        """Convert text to a normalized ID format."""
        import re
        # Convert to lowercase and replace spaces/special chars with hyphens
        normalized = re.sub(r'[^\w\s-]', '', text.lower())
        normalized = re.sub(r'[\s_]+', '-', normalized)
        normalized = re.sub(r'-+', '-', normalized)
        return normalized.strip('-')
    
    def get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        return datetime.now().isoformat()

def get_utils(root_path: str = None) -> SaketUtils:
    """Factory function to get SaketUtils instance."""
    return SaketUtils(root_path)

if __name__ == "__main__":
    # Test the utility functions
    utils = SaketUtils()
    print(f"Root path: {utils.root_path}")
    print(f"Stories found: {len(utils.get_story_files())}")
    print(f"Characters found: {len(utils.get_character_files())}")
    ids = utils.collect_all_ids()
    print(f"Total IDs collected: {sum(len(id_set) for id_set in ids.values())}")
