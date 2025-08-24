#!/usr/bin/env python3
"""
Master script for Project Saket maintenance tasks.
Runs validation, backlink generation, and concept indexing.
"""

import argparse
import sys
import subprocess
from pathlib import Path

def run_script(script_name: str, args: list = None) -> bool:
    """Run a script and return success status."""
    script_path = Path(__file__).parent / f"{script_name}.py"
    if not script_path.exists():
        print(f"❌ Script {script_name}.py not found")
        return False
    
    cmd = [sys.executable, str(script_path)]
    if args:
        cmd.extend(args)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {script_name} completed successfully")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print(f"❌ {script_name} failed")
            if result.stderr:
                print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Error running {script_name}: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Project Saket maintenance tool")
    parser.add_argument("--root", "-r", help="Root directory of the project", default=".")
    parser.add_argument("--validate-only", "-v", help="Only run validation", action="store_true")
    parser.add_argument("--generate-only", "-g", help="Only run generation tasks", action="store_true")
    parser.add_argument("--check-only", "-c", help="Only run consistency check", action="store_true")
    parser.add_argument("--quiet", "-q", help="Quiet mode", action="store_true")
    
    args = parser.parse_args()
    
    print("🚀 Starting Project Saket maintenance...")
    
    success = True
    
    # Validation
    if not args.generate_only and not args.check_only:
        print("\n📋 Step 1: Validating links...")
        if not run_script("validate-links", ["--root", args.root]):
            success = False
            if not args.quiet:
                print("⚠️ Link validation failed, but continuing...")
    
    # Generation tasks
    if not args.validate_only and not args.check_only:
        print("\n🔗 Step 2: Generating backlinks...")
        if not run_script("generate-backlinks", ["--root", args.root]):
            success = False
            if not args.quiet:
                print("⚠️ Backlink generation failed, but continuing...")
        
        print("\n🏷️ Step 3: Generating concept indices...")
        if not run_script("generate-concept-index", ["--root", args.root]):
            success = False
            if not args.quiet:
                print("⚠️ Concept index generation failed, but continuing...")
    
    # Consistency check
    if not args.validate_only and not args.generate_only:
        print("\n🔍 Step 4: Running consistency check...")
        if not run_script("consistency-check", ["--root", args.root]):
            success = False
            if not args.quiet:
                print("⚠️ Consistency check found issues...")
    
    if success:
        print("\n✨ All maintenance tasks completed successfully!")
    else:
        print("\n⚠️ Some tasks encountered issues. Check the output above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
