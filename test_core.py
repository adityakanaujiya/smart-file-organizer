"""Quick test script to verify core functionality without GUI."""

from pathlib import Path
import sys

# Add the project root to the path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from core.file_scanner import FileScanner
from core.category_manager import CategoryManager
from core.statistics import StatisticsManager
from core.duplicate_finder import DuplicateFinder
from utils.constants import SKIP_DIRECTORIES


def test_file_scanner():
    """Test the file scanner module."""
    print("\n🔍 Testing File Scanner...")
    
    test_dir = project_root / "_smoke_test_workspace"
    if not test_dir.exists():
        print(f"⚠️  Test directory {test_dir} not found. Skipping scanner test.")
        return False
    
    scanner = FileScanner()
    
    # Test file iteration
    files = scanner.iter_files(test_dir)
    print(f"   ✓ Found {len(files)} files in test directory")
    
    # Test search
    results = scanner.search_items(test_dir, query="")
    print(f"   ✓ Search returned {len(results)} total items")
    
    # Test overview collection
    overview = scanner.collect_overview(test_dir)
    print(f"   ✓ Overview: {overview['total_files']} files, {overview['total_folders']} folders")
    print(f"   ✓ Categories: {overview['category_counts']}")
    
    return True


def test_category_manager():
    """Test the category manager."""
    print("\n📁 Testing Category Manager...")
    
    manager = CategoryManager()
    
    # Test category detection
    test_files = [
        Path("test.txt"),
        Path("image.jpg"),
        Path("video.mp4"),
        Path("document.pdf"),
    ]
    
    for file_path in test_files:
        category = manager.get_category(file_path)
        print(f"   ✓ {file_path.name} → {category}")
    
    return True


def test_statistics():
    """Test the statistics manager."""
    print("\n📊 Testing Statistics Manager...")
    
    test_dir = project_root / "_smoke_test_workspace"
    if not test_dir.exists():
        print(f"⚠️  Test directory {test_dir} not found. Skipping statistics test.")
        return False
    
    stats_manager = StatisticsManager()
    
    try:
        stats = stats_manager.build_dashboard_stats(test_dir)
        print(f"   ✓ Total files: {stats['total_files']}")
        print(f"   ✓ Categories: {stats['categories']}")
        print(f"   ✓ Duplicates: {stats['duplicates']}")
        print(f"   ✓ Storage organized: {stats['storage_organized'] / (1024*1024):.2f} MB")
        return True
    except Exception as e:
        print(f"   ✗ Statistics build failed: {e}")
        return False


def test_duplicate_finder():
    """Test the duplicate finder."""
    print("\n🔎 Testing Duplicate Finder...")
    
    test_dir = project_root / "_smoke_test_workspace"
    if not test_dir.exists():
        print(f"⚠️  Test directory {test_dir} not found. Skipping duplicate finder test.")
        return False
    
    finder = DuplicateFinder()
    
    try:
        duplicates = finder.find_duplicates(test_dir)
        print(f"   ✓ Found {len(duplicates)} duplicate groups")
        for group_hash, files in list(duplicates.items())[:3]:
            print(f"   ✓ Group with {len(files)} files")
        return True
    except Exception as e:
        print(f"   ✗ Duplicate scan failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Smart File Organizer - Core Functionality Test")
    print("=" * 60)
    
    results = {
        "File Scanner": test_file_scanner(),
        "Category Manager": test_category_manager(),
        "Statistics": test_statistics(),
        "Duplicate Finder": test_duplicate_finder(),
    }
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✓ PASS" if passed_test else "✗ SKIP/FAIL"
        print(f"{status:10} {test_name}")
    
    print("=" * 60)
    print(f"Result: {passed}/{total} tests passed\n")
    
    if passed == total:
        print("✅ All core functionality working correctly!")
        print("   The application should run without issues.")
        return 0
    else:
        print("⚠️  Some tests were skipped or failed.")
        print("   Check the test directory and permissions.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
